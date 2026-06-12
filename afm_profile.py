import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import map_coordinates


def extract_line_profile(data, p1, p2, size_x, size_y):
    """
    p1, p2 : (x, y) in µm
    """
    ny, nx = data.shape

    x1 = p1[0] / size_x * nx
    y1 = p1[1] / size_y * ny
    x2 = p2[0] / size_x * nx
    y2 = p2[1] / size_y * ny

    length = int(np.hypot(x2 - x1, y2 - y1))
    x = np.linspace(x1, x2, length)
    y = np.linspace(y1, y2, length)

    profile = map_coordinates(data, [y, x])

    distance = np.linspace(0, np.hypot(p2[0]-p1[0], p2[1]-p1[1]), length)

    return distance, profile


def plot_profile(distance, profile):
    fig, ax = plt.subplots()
    ax.plot(distance, profile)
    ax.set_xlabel("Distance (µm)")
    ax.set_ylabel("Height (nm)")
    return fig, ax
