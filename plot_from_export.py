import pandas as pd
import matplotlib.pyplot as plt


def plot_stack_from_exported_files(
    file_list,
    labels,
    y_offset=1.0,
):
    """
    file_list : list[str]
        导出的 csv / xlsx 文件路径
    labels : list[str]
        每个文件（材料）的名字
    y_offset : float
        相邻材料之间的 y 位移
    """

    fig, ax = plt.subplots()

    for i, (file, mat_label) in enumerate(zip(file_list, labels)):
        offset = i * y_offset

        # -------------------------
        # 读取数据
        # -------------------------
        if file.endswith(".csv") or file.endswith(".txt"):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        # -------------------------
        # 对“同一个文件”里的曲线分组
        # -------------------------
        for curve_name, subdf in df.groupby("curve"):
            x = subdf["x"].values
            y = subdf["y"].values + offset

            ax.plot(
                x,
                y,
                label=f"{mat_label} | {curve_name}",
            )

        # 可选：在左侧标注材料名
        y_mean = df["y"].mean() + offset
        ax.text(
            x.min(),
            y_mean,
            mat_label,
            va="center",
            ha="right",
            fontsize=10,
        )

    ax.set_xlabel("Binding Energy (eV)")
    ax.set_ylabel("Intensity (offset)")
    ax.legend(fontsize=8)
    ax.invert_xaxis()  # UPS 常用

    return fig, ax
