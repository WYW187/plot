import io
import pandas as pd
import streamlit as st


def export_plot_data_ui(
    fig,
    container = st,
    key_prefix="plotdata",
):
    """
    从 Matplotlib Figure 中导出所有曲线数据
    支持 csv / txt / excel
    可在同一个 Streamlit app 中多次使用（通过 key_prefix 区分）
    """

    container.subheader("📊 Export Plot Data")

    # -----------------------------
    # 格式选择
    # -----------------------------
    fmt = container.selectbox(
        "Export format",
        ["csv", "txt", "xlsx"],
        key=f"{key_prefix}_format",
    )

    # -----------------------------
    # 读取所有曲线
    # -----------------------------
    all_records = []

    for ax_idx, ax in enumerate(fig.axes):
        for line_idx, line in enumerate(ax.get_lines()):
            label = line.get_label()

            # 跳过 Matplotlib 自动生成的无意义 label
            if label.startswith("_"):
                label = f"curve_{ax_idx}_{line_idx}"

            x = line.get_xdata()
            y = line.get_ydata()

            for xi, yi in zip(x, y):
                all_records.append({
                    "axis": ax_idx,
                    "curve": label,
                    "x": xi,
                    "y": yi,
                })

    if not all_records:
        st.sidebar.warning("No curves detected in figure.")
        return

    df = pd.DataFrame(all_records)

    # -----------------------------
    # 导出
    # -----------------------------
    buffer = io.BytesIO()

    if fmt == "csv":
        df.to_csv(buffer, index=False)
        mime = "text/csv"
        filename = f"{key_prefix}_plot_data.csv"

    elif fmt == "txt":
        df.to_csv(buffer, sep="\t", index=False)
        mime = "text/plain"
        filename = f"{key_prefix}_plot_data.txt"

    else:  # xlsx
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="plot_data")
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = f"{key_prefix}_plot_data.xlsx"

    buffer.seek(0)

    container.download_button(
        label="Download plot data",
        data=buffer,
        file_name=filename,
        mime=mime,
        key=f"{key_prefix}_download",
    )
