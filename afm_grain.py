import numpy as np
from scipy import ndimage


def grain_analysis(data, threshold):
    """
    Simple grain analysis based on height threshold
    """
    binary = data > threshold
    labeled, num = ndimage.label(binary)

    areas = ndimage.sum(binary, labeled, range(1, num + 1))

    # 等效圆直径
    diameters = 2 * np.sqrt(areas / np.pi)

    return diameters
