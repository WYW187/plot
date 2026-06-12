# plot_raman_stack.py
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st


def plot_raman_stack(
    *,
    dfs,
    filenames,
    x_col,
    y_col,
    offset=1.0,
    normalize=True
):
    """
    Plot stacked Raman spectra from DataFrames
    """

    fig, ax = plt.subplots()
    n = len(dfs)

    # ---------- 默认 legend ----------
    default_labels = [f.split(".")[0] for f in filenames]
    default_x = 0.02
    default_y_start = 0.95
    default_dy = 0.07
    line_len = 0.05 

    # ---------- ensure legend_params length ----------
    if "legend_params" not in st.session_state:
        st.session_state.legend_params = []

    legend_params = st.session_state.legend_params

    # 不够就补
    if len(legend_params) < n:
        for i in range(len(legend_params), n):
            legend_params.append(
                {
                    "label": default_labels[i],
                    "x": default_x,
                    "y": default_y_start - i * default_dy,
                }
            )

    # 多了可以选择截断（可选）
    elif len(legend_params) > n:
        st.session_state.legend_params = legend_params[:n]
        legend_params = st.session_state.legend_params


    # ---------- UI ----------
    st.sidebar.subheader("🧾 Raman Stack Legends")

    for i in range(n):
        with st.sidebar.expander(f"Curve {i+1} legend"):
            legend_params[i]["label"] = st.text_input(
                "Label",
                legend_params[i]["label"],
                key=f"label_{i}",
            )

            c1, c2 = st.columns(2)
            with c1:
                legend_params[i]["x"] = st.number_input(
                    "X (0-1)",
                    0.0, 1.0,
                    legend_params[i]["x"],
                    key=f"x_{i}",
                )
            with c2:
                legend_params[i]["y"] = st.number_input(
                    "Y (0-1)",
                    0.0, 1.0,
                    legend_params[i]["y"],
                    key=f"y_{i}",
                )

    # ---------- Plot ----------
    for i, df in enumerate(dfs):
        y = df[y_col].values
        if normalize:
            y = y / np.max(y)

        line, = ax.plot(df[x_col], y + i * offset)

        color = line.get_color()

        # ===== legend 彩色线段（Axes 坐标） =====
        x0 = legend_params[i]["x"]
        y0 = legend_params[i]["y"]

        ax.plot(
            [x0, x0 + line_len], 
            [y0, y0], 
            transform = ax.transAxes, 
            color = color, 
            linewidth = 2, 
            solid_capstyle = "round", 
        )

        ax.text(
            x0 + line_len + 0.01,
            y0,
            legend_params[i]["label"],
            transform=ax.transAxes,
            fontsize=plt.rcParams["font.size"],
            verticalalignment="center",
        )

    return fig, ax
