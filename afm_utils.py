# afm_utils.py
import pySPM
import tempfile
import os
from pathlib import Path
import numpy as np
import re

def _to_float(v, name):
    """
    Extract first float number from Bruker metadata
    """
    if v is None:
        raise RuntimeError(f"{name} not found")

    # list / tuple → first element
    if isinstance(v, (list, tuple)):
        if len(v) == 0:
            raise RuntimeError(f"{name} is empty")
        v = v[0]

    # bytes → str
    if isinstance(v, bytes):
        v = v.decode(errors="ignore")

    # already numeric
    if isinstance(v, (int, float)):
        return float(v)

    # string → extract number
    s = str(v)

    # match float / scientific notation
    matches = re.findall(
        r"[-+]?\d*\.\d+(?:[eE][-+]?\d+)?|[-+]?\d+(?:[eE][-+]?\d+)?",
        s
    )

    if not matches:
        raise RuntimeError(f"Cannot extract numeric value from {name}={s!r}")

    return float(matches[0])



def read_spm(uploaded_file, layer_index=0):

    suffix = Path(uploaded_file.name).suffix

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.getbuffer())
        tmp_path = tmp.name

    try:
        spm = pySPM.Bruker(tmp_path)
        layers = spm.layers

        if not layers:
            raise RuntimeError("No layers found in this SPM file.")

        n_layers = len(layers)

        if layer_index < 0 or layer_index >= n_layers:
            raise IndexError("Invalid layer index")

        layer = layers[layer_index]

        # -------- image size --------
        def _to_int(v, name):
            if isinstance(v, (list, tuple)):
                if len(v) == 0:
                    raise RuntimeError(f"{name} is empty")
                return int(v[0])
            return int(v)

        nx = _to_int(layer.get(b"Samps/line"), "Samps/line")
        ny = _to_int(layer.get(b"Number of lines"), "Number of lines")

        if None in (nx, ny):
            raise RuntimeError("Missing image size metadata")

        # -------- raw data --------
        raw = spm._get_raw_layer(layer_index)

        # CASE 1: already ndarray (pySPM 已解码)
        if isinstance(raw, np.ndarray):
            data = raw

        # CASE 2: list of bytes (line by line)
        elif isinstance(raw, list):
            raw = b"".join(raw)
            bpp = layer.get(b"Bytes/pixel")
            dtype = np.int16 if bpp == 2 else np.int32
            data = np.frombuffer(raw, dtype=dtype)

        # CASE 3: raw bytes
        elif isinstance(raw, (bytes, bytearray)):
            bpp = layer.get(b"Bytes/pixel")
            dtype = np.int16 if bpp == 2 else np.int32
            data = np.frombuffer(raw, dtype=dtype)

        else:
            raise RuntimeError(f"Unsupported raw type: {type(raw)}")

        if data.size != nx * ny:
            raise RuntimeError(
                f"Size mismatch: data={data.size}, nx*ny={nx*ny}"
            )

        # -------- reshape --------
        data = data.reshape(ny, nx)

        # -------- Z calibration --------
        z_scale = layer.get(b"@2:Z scale", 1.0)
        z_offset = layer.get(b"@2:Z offset", 0.0)
        z_scale = _to_float(layer.get(b"@2:Z scale"), "Z scale")
        z_offset = _to_float(layer.get(b"@2:Z offset"), "Z offset")

        data = data.astype(float) * z_scale + z_offset


        # -------- scan size --------
        scan_size = layer.get(b"Scan Size")
        if scan_size and len(scan_size) == 2:
            sx, sy = scan_size
        else:
            sx = sy = 1.0

    finally:
        os.remove(tmp_path)

    return data, sx, sy, n_layers
