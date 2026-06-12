# config.py
import matplotlib as mpl

def set_plot_style(
    font_size=12,
    font_family="Times New Roman",
    dpi=300,
    linewidth=4,
):
    mpl.rcParams.update({
        "figure.dpi": dpi,
        "savefig.dpi": 600,
        "font.family": font_family,
        "font.size": font_size,
        "axes.linewidth": linewidth,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.width": linewidth,
        "ytick.major.width": linewidth,
    })
