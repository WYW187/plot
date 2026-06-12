# io_utils.py
import os
import pandas as pd
from pathlib import Path


def read_data(file):
    """
    Read data from:
    - file path (str / Path)
    - Streamlit UploadedFile
    """

    # ==============================
    # Case 1: Streamlit UploadedFile
    # ==============================
    if hasattr(file, "name"):
        filename = file.name.lower()

        if filename.endswith(".csv"):
            return pd.read_csv(file)

        elif filename.endswith(".xlsx"):
            return pd.read_excel(file)

        elif filename.endswith(".txt"):
            return pd.read_csv(
                file,
                sep=None,
                engine="python",
                comment="#",
                header=None,
            )

        else:
            raise ValueError(f"Unsupported file type: {filename}")

    # ==============================
    # Case 2: file path (str / Path)
    # ==============================
    filepath = Path(file)
    ext = filepath.suffix.lower()

    if ext == ".csv":
        return pd.read_csv(filepath)

    elif ext == ".xlsx":
        return pd.read_excel(filepath)

    elif ext == ".txt":
        return pd.read_csv(
            filepath,
            sep=None,
            engine="python",
            comment="#",
            header=None,
        )

    else:
        raise ValueError(f"Unsupported file type: {ext}")
