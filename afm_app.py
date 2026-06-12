import streamlit as st
import tempfile
import numpy as np

from afm_utils import read_spm
from plot_afm import plot_afm
from afm_profile import extract_line_profile, plot_profile
from afm_grain import grain_analysis
import matplotlib.pyplot as plt

st.set_page_config(layout="wide")
st.title("AFM Analysis")

# =====================
# Upload
# =====================
uploaded = st.file_uploader("Upload Bruker .spm file", type=["spm"])

if not uploaded:
    st.stop()

elif uploaded:
    # 先读一次，只为了知道有多少 layer
    _, _, _, n_layers = read_spm(uploaded, layer_index=0)

    layer_idx = st.sidebar.selectbox(
        "Select AFM layer",
        options=list(range(n_layers)),
        format_func=lambda i: f"Layer {i}",
    )

    data, sx, sy, _ = read_spm(uploaded, layer_idx)

    fig, ax = plt.subplots()
    im = ax.imshow(
        data,
        cmap="gray",
        origin="lower",
        extent=[0, sx, 0, sy],
    )
    plt.colorbar(im, ax=ax, label="Height")

    st.pyplot(fig)

# =====================
# Sidebar: Image
# =====================
st.sidebar.header("🖼 AFM Image")

cmap = st.sidebar.selectbox(
    "Colormap",
    ["gray", "viridis", "plasma", "inferno", "magma"],
)

vmax = st.sidebar.number_input(
    "Colorbar max (nm)",
    value=float(np.max(data)),
)

fig, ax = plot_afm(
    data,
    sx,
    sy,
    cmap=cmap,
    vmin=0,
    vmax=vmax,
)

st.pyplot(fig)

# =====================
# Save image
# =====================
if st.sidebar.button("💾 Save AFM image"):
    fig.savefig("afm_image.png", dpi=300, bbox_inches="tight")
    st.success("Saved as afm_image.png")

# =====================
# Line profile
# =====================
st.subheader("📏 Line Profile")

p1 = st.text_input("Point 1 (x,y µm)", "0,0")
p2 = st.text_input("Point 2 (x,y µm)", f"{sx},{sy}")

if st.button("Extract profile"):
    x1, y1 = map(float, p1.split(","))
    x2, y2 = map(float, p2.split(","))

    dist, prof = extract_line_profile(data, (x1, y1), (x2, y2), sx, sy)
    fig_p, _ = plot_profile(dist, prof)
    st.pyplot(fig_p)

# =====================
# Grain analysis
# =====================
st.subheader("🔵 Grain Size Estimation")

th = st.number_input("Height threshold (nm)", value=float(np.mean(data)))

if st.button("Analyze grains"):
    diam = grain_analysis(data, th)
    st.write(f"Detected grains: {len(diam)}")
    st.write(f"Mean diameter: {np.mean(diam):.2f} pixels")
