# save_figure.py
import io
import streamlit as st

mime_map = {
    "png": "image/png",
    "pdf": "application/pdf",
    "tiff": "image/tiff"
}

def save_figure_ui(fig, default_name="figure", key_prefix="fig", container = st):
    """
    Streamlit 图片保存 / 下载 UI
    """

    container.subheader("💾 Save Figure")

    fmt = container.selectbox(
        "Format",
        ["tiff", "png", "pdf"],
        key=f"{key_prefix}_format",
    )

    dpi = container.selectbox(
        "DPI",
        [300, 600],
        index=1,
        key=f"{key_prefix}_dpi",
    )

    buf = io.BytesIO()
    fig.savefig(
        buf,
        format=fmt,
        dpi=dpi,
        bbox_inches="tight",
        pil_kwargs = {"compression": "tiff_lzw"} if fmt == "tiff" else None
    )
    buf.seek(0)

    mime=mime_map[fmt]

    st.download_button(
        label=f"Download {fmt.upper()}",
        data=buf,
        file_name=f"{default_name}.{fmt}",
        mime=f"image/{fmt}",
        key=f"{key_prefix}_download",
    )
