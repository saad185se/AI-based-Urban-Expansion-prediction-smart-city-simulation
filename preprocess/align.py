"""IP-10: put the images of two years on the same grid, so that a pixel is the same place in both."""
import numpy as np
from rasterio.transform import array_bounds
from rasterio.warp import Resampling, calculate_default_transform, reproject

from .raster import UTM, Raster


def same_grid(a, b):
    return a.crs == b.crs and a.shape == b.shape and a.transform.almost_equals(b.transform)


def move(raster, crs, transform, shape):
    """Draw the image again on another grid."""
    bands = {}
    for name, band in raster.bands.items():
        new = np.full(shape, np.nan, dtype='float32')
        reproject(band, new, src_transform=raster.transform, src_crs=raster.crs, src_nodata=np.nan,
                  dst_transform=transform, dst_crs=crs, dst_nodata=np.nan, resampling=Resampling.bilinear)
        bands[name] = new
    return Raster(bands, transform, crs)


def to_utm(raster):
    """The clipping and the area need metres, so the first image must be in UTM."""
    if raster.crs == UTM:
        return raster
    height, width = raster.shape
    bounds = array_bounds(height, width, raster.transform)
    transform, width, height = calculate_default_transform(raster.crs, UTM, width, height, *bounds)
    return move(raster, UTM, transform, (height, width))


def align(first, second):
    """Return both images on the grid of the first one."""
    first = to_utm(first)
    if not same_grid(first, second):
        second = move(second, first.crs, first.transform, first.shape)
    return first, second
