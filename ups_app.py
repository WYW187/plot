# ups_streamlit_app.py

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress
from save_figure import save_figure_ui
from axis_control import axis_control_ui, apply_axis
from config import set_plot_style
from export_plot_data import export_plot_data_ui


st.set_page_config(page_title="UPS Analyzer", layout="wide")

st.title("UPS 数据自动分析工具")
st.markdown("支持功函数、价带顶（VBM）和 d 带中心计算")
st.sidebar.header("🎨 Plot Style")

with st.sidebar.expander("🎨 Plot Style", expanded=False):

    font_size = st.slider("Font size", 8, 20, 12)
    font_family = st.selectbox(
        "Font family",
        ["Times New Roman", "Arial", "Helvetica"],
    )
    dpi = st.selectbox("Figure DPI", [150, 300, 600], index=1)
    linewidth = st.slider("Axis linewidth", 0.5, 3.0, 1.2)

    set_plot_style(
        font_size=font_size,
        font_family=font_family,
        dpi=dpi,
        linewidth=linewidth,
    )

HV = 21.22  # He I

def load_excel(file):
    df = pd.read_excel(file)
    df.columns = ["BE", "CPS"]
    return df.dropna()

wide_file = st.file_uploader("上传 UPS 宽谱 Excel", type=["xlsx"])
narrow_file = st.file_uploader("上传 UPS 窄谱 Excel", type=["xlsx"])

if wide_file and narrow_file:
    df_wide = load_excel(wide_file)
    df_narrow = load_excel(narrow_file)

    # =============================
    # 1️⃣ Cutoff → 功函数
    # =============================
    st.header("1️⃣ 功函数（Secondary Electron Cutoff）")

    be = df_wide["BE"].values
    cps = df_wide["CPS"].values

    order = np.argsort(be)
    be_s = be[order]
    cps_s = cps[order]
    cps_n = cps_s / cps_s.max()

    # ---------- 最大负斜率 ----------
    high_be = be_s > 0.7 * be_s.max()
    dI = np.gradient(cps_n, be_s)
    idx0 = np.argmin(dI[high_be])
    idx0 = np.where(high_be)[0][idx0]
    E0 = be_s[idx0]

    with st.sidebar.expander("✂️ Cutoff Linear Fit", expanded=True):
        cutoff_half_width = st.slider("Half width (eV)", 0.1, 2.0, 0.5, 0.05)

    mask = (be_s >= E0 - cutoff_half_width) & (be_s <= E0 + cutoff_half_width)
    slope, intercept, r, _, _ = linregress(be_s[mask], cps_s[mask])

    E_cutoff = -intercept / slope
    phi = HV - E_cutoff

    with st.sidebar.expander("✂️ Cutoff Axis Control", expanded=False):
        axis_params = axis_control_ui(
            x_data=be_s,
            y_data=cps_s,
            x_label="Binding Energy (eV)",
            y_label="CPS",
            enable_y=True,
            default_x_tick=1.0,
            default_y_tick=(cps_s.max() - cps_s.min()) / 5,
            container=st,
            key_prefix="cutoff_axis"
        )

    fig2, ax2 = plt.subplots()
    ax2.plot(be_s, cps_s)
    ax2.scatter(be_s[mask], cps_s[mask], s=20)
    be_ext = np.linspace(E0 - 2, E0 + 2, 300)
    ax2.plot(be_ext, slope * be_ext + intercept, "r--", lw=2)
    ax2.axvline(E_cutoff, ls=":", c="k")
    ax2.set_xlim(20, 0)
    ax2.set_title(f"Φ = {phi:.2f} eV")

    apply_axis(ax2, axis_params)
    ax2.invert_xaxis()
    st.pyplot(fig2)
    export_plot_data_ui(fig2, st, key_prefix="cutoff_e")
    save_figure_ui(fig2, "UPS_cutoff", key_prefix="cutoff")

    # =============================
    # 2️⃣ VBM
    # =============================
    st.header("2️⃣ 价带顶（VBM）")

    be_n = df_narrow["BE"].values
    cps_n = df_narrow["CPS"].values

    with st.sidebar.expander("📈 VBM Linear Fit", expanded=True):
        vbm_min, vbm_max = st.slider(
            "VB 前沿区间 (eV)",
            0.0, 20.0, (0.5, 5.0), 0.05
        )
        bg_width = st.slider(
            "Background width near EF (eV)",
            0.1, 2.0, 0.5, 0.05
        )

    # ---------- 前沿 ----------
    mask_vb = (be_n >= vbm_min) & (be_n <= vbm_max)
    slope_v, intercept_v, _, _, _ = linregress(be_n[mask_vb], cps_n[mask_vb])

    # ⭐ 正确 background：EF 附近 ⭐
    bg_mask = (be_n >= 0) & (be_n <= bg_width)
    baseline = np.mean(cps_n[bg_mask])

    VBM = (baseline - intercept_v) / slope_v

    with st.sidebar.expander(" VB Axis Control", expanded=False):
        axis_params2 = axis_control_ui(
            x_data=be_n,
            y_data=cps_n,
            x_label="Binding Energy (eV)",
            y_label="CPS",
            enable_y=True,
            default_x_tick=1.0,
            default_y_tick=(cps_n.max() - cps_n.min()) / 5,
            container=st,
            key_prefix="vb_axis"
        )

    fig4, ax4 = plt.subplots()
    ax4.plot(be_n, cps_n)
    be_ext = np.linspace(0, vbm_max + 1, 300)
    ax4.plot(be_ext, slope_v * be_ext + intercept_v, "r--", lw=2)
    ax4.axhline(baseline, ls="--", c="gray")
    ax4.axvline(VBM, ls=":", c="k")
    ax4.set_xlim(5, 0)
    ax4.set_title(f"VBM = {VBM:.2f} eV")

    apply_axis(ax4, axis_params2)
    ax4.invert_xaxis()

    st.pyplot(fig4)
    export_plot_data_ui(fig4, st, key_prefix="vb_e")
    save_figure_ui(fig4, "UPS_VB", key_prefix="vb")

    # =============================
    # 3️⃣ d-band center
    # =============================
    st.header("3️⃣ d 带中心")

    d_mask = (be_n >= 0) & (be_n <= 10)
    E = be_n[d_mask]
    I = cps_n[d_mask]
    dE = np.gradient(E)
    d_center = np.sum(E * I * dE) / np.sum(I * dE)

    fig5, ax5 = plt.subplots()
    ax5.plot(E, I)
    ax5.axvline(d_center, c="r", ls="--")
    ax5.set_xlim(10, 0)
    ax5.set_title(f"d-band center = {d_center:.2f} eV")
    st.pyplot(fig5)

    # =============================
    # 汇总
    # =============================
    st.header("📌 结果汇总")
    st.markdown(
        f"""
- **功函数 Φ** = {phi:.2f} eV  
- **价带顶 VBM** = {VBM:.2f} eV  
- **d 带中心** = {d_center:.2f} eV  
"""
    )
