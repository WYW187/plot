import numpy as np
import streamlit as st


def axis_control_ui(
    x_data,
    y_data=None,
    x_label="X",
    y_label="Y",
    enable_y=True,
    default_x_tick=100.0,
    default_y_tick=0.5,
    container = st,
    key_prefix="axis"
):
    """
    Streamlit 坐标轴控制（输入型 + 可隐藏 Y 刻度）
    """

    container.subheader("📐 Axis Control")

    # ----------------------------
    # X axis
    # ----------------------------
    x_min_data = float(np.min(x_data))
    x_max_data = float(np.max(x_data))

    col1, col2 = container.columns(2)
    with col1:
        x_min = container.number_input(
            f"{x_label} min",
            value=x_min_data,
            format="%.1f",
            key=f"{key_prefix}_x_min"
        )
    with col2:
        x_max = container.number_input(
            f"{x_label} max",
            value=x_max_data,
            format="%.1f",
            key=f"{key_prefix}_x_max"
        )

    x_tick = container.number_input(
        f"{x_label} tick interval",
        min_value=0.0001,
        value=default_x_tick,
        format="%.1f",
        key=f"{key_prefix}_x_tick"
    )

    

    axis_params = {
        "xlim": (x_min, x_max),
        "xticks": np.arange(x_min, x_max + x_tick, x_tick),
    }

    # ----------------------------
    # Y axis
    # ----------------------------
    if enable_y and y_data is not None:
        y_min_data = float(np.min(y_data))
        y_max_data = float(np.max(y_data))

        col3, col4 = container.columns(2)
        with col3:
            y_min = container.number_input(
                f"{y_label} min",
                value=y_min_data,
                format="%.1f",
                key=f"{key_prefix}_y_min"
            )
        with col4:
            y_max = container.number_input(
                f"{y_label} max",
                value=y_max_data,
                format="%.1f",
                key=f"{key_prefix}_y_max"
            )

        y_tick = container.number_input(
            f"{y_label} tick interval",
            min_value=0.0001,
            value=default_y_tick,
            format="%.1f",
            key=f"{key_prefix}_y_tick"
        )

        

        show_y_ticks = container.checkbox(
            "Show Y-axis ticks",
            value=True,
            key=f"{key_prefix}_show_y_ticks"
        )

        logy = container.checkbox("Log scale (Y)", False, key=f"{key_prefix}_logy")

        axis_params.update({
            "ylim": (y_min, y_max),
            "yticks": np.arange(y_min, y_max + y_tick, y_tick),
            "logy": logy,
            "show_y_ticks": show_y_ticks,
        })

    else:
        axis_params["show_y_ticks"] = False

    return axis_params


def apply_axis(ax, axis_params):
    """
    应用坐标轴参数到 Matplotlib Axes
    """

    # X axis
    ax.set_xlim(*axis_params["xlim"])
    ax.set_xticks(axis_params["xticks"])

    # Y axis
    if axis_params.get("logy", False):
        ax.set_yscale("log")
    else:
        if "ylim" in axis_params:
            ax.set_ylim(*axis_params["ylim"])

    if axis_params.get("show_y_ticks", True):
        if "yticks" in axis_params:
            ax.set_yticks(axis_params["yticks"])
    else:
        ax.set_yticks([])
