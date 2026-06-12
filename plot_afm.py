import numpy as np
import matplotlib.pyplot as plt


def plot_afm(
    data,
    size_x,
    size_y,
    cmap="gray",
    vmin=0,
    vmax=None,
    flatten=True,
):
    if flatten:
        data = data - np.mean(data)

    if vmax is None:
        vmax = np.max(data)

    fig, ax = plt.subplots()

    im = ax.imshow(
        data,
        extent=[0, size_x, 0, size_y],
        origin="lower",
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
    )

    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Height (nm)")

    ax.set_xlabel("µm")
    ax.set_ylabel("µm")
    ax.set_aspect("equal")

    return fig, ax
