# app.py
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

from config import set_plot_style
from axis_control import axis_control_ui, apply_axis
from save_figure import save_figure_ui

from data_loader import load_all_files
from ui_curve import build_curve_controls
from plot_engine import render_stack_plot


# ==========================================================
# Page
# ==========================================================
st.set_page_config(page_title="UPS Stack Plot", layout="wide")
st.title("📊 UPS Stack Plot from Exported Data")
st.markdown(
    "多文件 / 多曲线 / offset / 范围裁剪 / 线型 / 轴控制 / LaTeX 上下标"
)

# ==========================================================
# Global plot style
# ==========================================================
st.sidebar.header("🎨 Global Plot Style")

with st.sidebar.expander("Plot Style", expanded=False):
    font_size = st.slider("Font size", 8, 20, 12)
    font_family = st.selectbox(
        "Font family", ["Times New Roman", "Arial", "Helvetica"]
    )
    dpi = st.selectbox("Figure DPI", [150, 300, 600], index=1)
    linewidth = st.slider("Line width", 0.5, 3.0, 1.5)

set_plot_style(
    font_size=font_size,
    font_family=font_family,
    dpi=dpi,
    linewidth=linewidth,
)

# ==========================================================
# Upload
# ==========================================================
files = st.file_uploader(
    "上传 export_plot_data.py 导出的 Excel 文件（可多选）",
    type=["xlsx"],
    accept_multiple_files=True,
)

if not files:
    st.stop()

# ==========================================================
# Stack control
# ==========================================================
with st.sidebar.expander("📐 Stack Control", expanded=True):
    offset_step = st.number_input(
        "Offset step (Δy between files)", 1.0, step=0.1
    )
    use_log_y = st.checkbox("Y axis in log scale", False)
    show_y_axis = st.checkbox("Show Y axis", True)

# ==========================================================
# Load data (cached)
# ==========================================================
all_files_data = load_all_files(files)

# ==========================================================
# Curve UI (ONLY UI, NO plot)
# ==========================================================
curve_settings = build_curve_controls(
    all_files_data=all_files_data,
    offset_step=offset_step,
)

# ==========================================================
# Axis control
# ==========================================================
with st.sidebar.expander("🧭 Axis Control", expanded=False):

    x_label = st.text_input(
        "X axis label",
        value="Binding Energy (eV)",
        help="支持 LaTeX，如 $E_F$",
    )
    y_label = st.text_input(
        "Y axis label",
        value="Intensity (a.u.)",
        help="支持 LaTeX，如 $I_0$",
    )

    axis_params = axis_control_ui(
        x_data=np.concatenate(
            [d["df"]["x"].astype(float).values for d in all_files_data]
        ),
        y_data=np.concatenate(
            [
                d["df"]["y"].astype(float).values + i * offset_step
                for i, d in enumerate(all_files_data)
            ]
        ),
        x_label=x_label,
        y_label=y_label,
        enable_y=True,
        container=st,
        key_prefix="stack_axis",
    )

# ==========================================================
# Render button (🔥 核心)
# ==========================================================
plot_button = st.sidebar.button("▶ Render plot", type="primary")

if not plot_button:
    st.info("参数设置完成后，点击 ▶ Render plot")
    st.stop()

# ==========================================================
# Plot
# ==========================================================
with st.spinner("⏳ plotting..."):

    fig, ax = plt.subplots()

    legend_entries = render_stack_plot(
        ax=ax,
        all_files_data=all_files_data,
        curve_settings=curve_settings,
        linewidth=linewidth,
        use_log_y=use_log_y,
    )

    apply_axis(ax, axis_params)
    ax.invert_xaxis()

    if use_log_y:
        ax.set_yscale("log")

    if not show_y_axis:
        ax.set_ylabel("")
        ax.set_yticks([])

    # ---- text-only legend ----
    for i, entry in enumerate(legend_entries):
        ax.text(
            0.02,
            0.95 - i * 0.05,
            entry["text"],
            color=entry["color"],
            transform=ax.transAxes,
            fontsize=font_size,
            va="top",
        )

    st.pyplot(fig)

# ==========================================================
# Save
# ==========================================================
save_figure_ui(
    fig,
    default_name="UPS_stack",
    key_prefix="ups_stack",
    container=st,
)
