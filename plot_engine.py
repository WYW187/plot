# plot_engine.py
import numpy as np


def render_stack_plot(
    ax,
    all_files_data,
    curve_settings,
    linewidth,
    use_log_y,
):
    """
    Render stacked curves onto ax.
    Returns legend entries for text-only legend.
    """
    legend_entries = []

    for cfg in curve_settings:
        x = cfg["x_raw"]
        y = cfg["y_raw"]

        mask = (x >= cfg["x_min"]) & (x <= cfg["x_max"])
        if use_log_y:
            mask = mask & (y > 0)

        x_plot = x[mask]
        y_plot = y[mask]

        if len(x_plot) == 0:
            continue

        ax.plot(
            x_plot,
            y_plot,
            color=cfg["color"],
            linestyle=cfg["linestyle"],
            linewidth=linewidth,
        )

        legend_entries.append(
            {
                "text": cfg["legend"],
                "color": cfg["color"],
            }
        )

    return legend_entries
