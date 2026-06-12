# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

from io_utils import read_data
from config import set_plot_style
from axis_control import axis_control_ui, apply_axis
from save_figure import save_figure_ui
from plot_raman_stack import plot_raman_stack

# =================================================
# Page config
# =================================================
st.set_page_config(
    page_title="Research Plotter: Raman",
    layout="wide",
)
st.title("Research Plotter: Raman")

# =================================================
# Sidebar: Plot style
# =================================================
st.sidebar.header("🎨 Plot Style")

font_size = st.sidebar.slider("Font size", 8, 20, 12)
font_family = st.sidebar.selectbox(
    "Font family",
    ["Times New Roman", "Arial", "Helvetica"],
)
dpi = st.sidebar.selectbox("Figure DPI", [150, 300, 600], index=1)
linewidth = st.sidebar.slider("Axis linewidth", 0.5, 3.0, 1.2)

set_plot_style(
    font_size=font_size,
    font_family=font_family,
    dpi=dpi,
    linewidth=linewidth,
)

# =================================================
# Sidebar: Plot type
# =================================================
st.sidebar.header("📊 Plot Type")

plot_type = st.sidebar.selectbox(
    "Choose plot",
    ["Single Raman", "Raman Stack"],
)

# =================================================
# Sidebar: Data input
# =================================================
st.sidebar.header("📁 Data Input")

uploaded_files = st.sidebar.file_uploader(
    "Upload data files",
    type=["csv", "xlsx", "txt"],
    accept_multiple_files=True,
)

# =================================================
# Read data
# =================================================
dfs = []
filenames = []

if uploaded_files:
    for f in uploaded_files:
        df = read_data(f)
        dfs.append(df)
        filenames.append(f.name)

if not dfs:
    st.info("👈 Please upload data files to start.")
    st.stop()

# =================================================
# Column mapping
# =================================================
st.sidebar.header("📑 Column Mapping")

df0 = dfs[0]

# 自动处理两列 txt
if df0.shape[1] == 2:
    for df in dfs:
        df.columns = ["X", "Y"]

x_col = st.sidebar.selectbox("X column", df0.columns, index=0)
y_col = st.sidebar.selectbox("Y column", df0.columns, index=1)

# =================================================
# =============== Single Raman ====================
# =================================================
if plot_type == "Single Raman":
    df = dfs[0]

    fig, ax = plt.subplots()
    ax.plot(df[x_col], df[y_col])

    axis_params = axis_control_ui(
        x_data=df[x_col],
        y_data=df[y_col],
        x_label="Raman shift (cm$^{-1}$)",
        y_label="Intensity (a.u.)",
        container=st,
    )
    apply_axis(ax, axis_params)

    ax.set_xlabel("Raman shift (cm$^{-1}$)")
    ax.set_ylabel("Intensity (a.u.)")

    st.pyplot(fig)
    save_figure_ui(fig, default_name="raman_single",container=st)

# =================================================
# =============== Raman Stack =====================
# =================================================
elif plot_type == "Raman Stack":
    st.sidebar.header("📈 Stack Control")

    offset = st.sidebar.slider(
        "Stack offset",
        min_value=0.1,
        max_value=5.0,
        value=1.0,
    )
    normalize = st.sidebar.checkbox("Normalize intensity", True)

    fig, ax = plot_raman_stack(
        dfs=dfs,
        filenames=filenames,
        x_col=x_col,
        y_col=y_col,
        offset=offset,
        normalize=normalize
    )

    axis_params = axis_control_ui(
        x_data=dfs[0][x_col],
        enable_y=False,
        x_label="Raman shift (cm$^{-1}$)",
        container=st,
    )
    apply_axis(ax, axis_params)

    ax.set_xlabel("Raman shift (cm$^{-1}$)")
    ax.set_yticks([])

    st.pyplot(fig)

    col1, col2 = st.columns(2)
    with col1:
        save_figure_ui(fig, default_name="raman_stack", container=st)
    with col2:
        if st.button("Just for fun"):
            if "legend_params" in st.session_state:
                del st.session_state.legend_params
            #st.experimental_rerun()
