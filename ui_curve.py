# ui_curve.py
import streamlit as st
import numpy as np


LINESTYLE_MAP = {
    "Solid": "-",
    "Dashed": "--",
    "Dotted": ":",
    "Dash-dot": "-.",
}


def build_curve_controls(all_files_data, offset_step):
    """
    Build sidebar UI for all curves.
    Returns a list of curve settings dicts.
    """
    curve_settings = []

    for file_idx, file_data in enumerate(all_files_data):
        df = file_data["df"]
        fname = file_data["name"]
        file_offset = file_idx * offset_step

        with st.sidebar.expander(
            f"📁 {fname}", expanded=(file_idx == 0)
        ):
            for axis_name in df["axis"].unique():
                st.markdown(f"**Axis: {axis_name}**")

                df_axis = df[df["axis"] == axis_name]

                for curve_idx, curve in enumerate(df_axis["curve"].unique()):
                    sub = df_axis[df_axis["curve"] == curve]

                    x_raw = sub["x"].astype(float).values
                    y_raw = sub["y"].astype(float).values + file_offset

                    xmin, xmax = float(x_raw.min()), float(x_raw.max())

                    uid = f"{file_idx}_{axis_name}_{curve}"

                    col1, col2 = st.columns(2)
                    with col1:
                        x_min_show = st.number_input(
                            f"{curve} x min",
                            value=xmin,
                            step=0.1,
                            key=f"xmin_{uid}",
                        )
                    with col2:
                        x_max_show = st.number_input(
                            f"{curve} x max",
                            value=xmax,
                            step=0.1,
                            key=f"xmax_{uid}",
                        )

                    color = st.color_picker(
                        f"{curve} color",
                        "#000000",
                        key=f"color_{uid}",
                    )

                    style_label = st.selectbox(
                        f"{curve} line style",
                        options=list(LINESTYLE_MAP.keys()),
                        key=f"linestyle_{uid}",
                    )

                    legend_text = st.text_input(
                        f"{curve} legend",
                        value=f"{fname} - {curve}",
                        help="支持 LaTeX，如 $E_F$, $I_{0}$",
                        key=f"legend_{uid}",
                    )

                    curve_settings.append(
                        dict(
                            file_idx=file_idx,
                            axis=axis_name,
                            curve=curve,
                            x_raw=x_raw,
                            y_raw=y_raw,
                            x_min=x_min_show,
                            x_max=x_max_show,
                            color=color,
                            linestyle=LINESTYLE_MAP[style_label],
                            legend=legend_text,
                        )
                    )

    return curve_settings
