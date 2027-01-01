"""IP-15: three numbers for every pixel that help the AI model.

NDVI is high for plants, NDBI for buildings and NDWI for water. All are between -1 and 1.
"""
import numpy as np

from .raster import Raster


def difference(a, b):
    """(a - b) / (a + b). A pixel where a + b is zero stays empty."""
    total = a + b
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.where(total > 0, (a - b) / total, np.nan).astype('float32')


def add_indices(raster):
    b = raster.bands
    return Raster({
        **b,
        'ndvi': difference(b['nir'], b['red']),
        'ndbi': difference(b['swir'], b['nir']),
        'ndwi': difference(b['green'], b['nir']),
    }, raster.transform, raster.crs)
