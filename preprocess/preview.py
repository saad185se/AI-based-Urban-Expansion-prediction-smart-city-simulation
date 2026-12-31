"""IP-13: turn a prepared image into a picture for the Leaflet map."""
import base64
import warnings

import numpy as np
from rasterio.errors import NotGeoreferencedWarning
from rasterio.io import MemoryFile
from rasterio.transform import array_bounds
from rasterio.warp import Resampling, calculate_default_transform, reproject, transform_bounds

MAP = 'EPSG:3857'  # the map system of Leaflet
LARGEST = 1200     # pixels
# The colour of the lowest and of the highest value of each index
COLOURS = {'ndvi': ((214, 188, 140), (20, 110, 40)), 'ndbi': ((225, 232, 240), (190, 30, 30)), 'ndwi': ((230, 215, 185), (20, 80, 190))}
LAYERS = ['natural', *COLOURS]


def to_map(raster, names):
    """Draw the named bands again in the map system. Return the bands and the corners for Leaflet."""
    height, width = raster.shape
    transform, new_width, new_height = calculate_default_transform(
        raster.crs, MAP, width, height, *array_bounds(height, width, raster.transform))
    shrink = max(1, max(new_width, new_height) / LARGEST)
    transform = transform * transform.scale(shrink, shrink)
    shape = (max(1, round(new_height / shrink)), max(1, round(new_width / shrink)))
    bands = []
    for name in names:
        new = np.full(shape, np.nan, dtype='float32')
        reproject(raster.bands[name], new, src_transform=raster.transform, src_crs=raster.crs, src_nodata=np.nan,
                  dst_transform=transform, dst_crs=MAP, dst_nodata=np.nan, resampling=Resampling.nearest)
        bands.append(new)
    west, south, east, north = transform_bounds(MAP, 'EPSG:4326', *array_bounds(*shape, transform))
    return bands, [[south, west], [north, east]]


def picture(raster, layer):
    """Return a PNG as text for <img> and the corners [[south, west], [north, east]]."""
    if layer == 'natural':
        bands, bounds = to_map(raster, ['red', 'green', 'blue'])
        values = np.concatenate([b[np.isfinite(b)] for b in bands])
        low, high = np.percentile(values, [2, 98]) if values.size else (0, 1)
        colours = [(b - low) / max(high - low, 1e-6) * 255 for b in bands]
    else:
        bands, bounds = to_map(raster, [layer])
        part = np.clip((bands[0] + .5) / 1.2, 0, 1)  # most pixels are between -0.5 and 0.7
        colours = [a + (b - a) * part for a, b in zip(*COLOURS[layer])]
    empty = np.any([np.isnan(b) for b in bands], axis=0)
    pixels = [np.where(empty, 0, np.clip(np.nan_to_num(c), 0, 255)).astype('uint8') for c in colours]
    pixels.append(np.where(empty, 0, 255).astype('uint8'))  # empty pixels can be seen through
    warnings.filterwarnings('ignore', category=NotGeoreferencedWarning)  # a PNG has no map location, the corners are sent apart
    with MemoryFile() as memory:
        with memory.open(driver='PNG', width=empty.shape[1], height=empty.shape[0], count=4, dtype='uint8') as png:
            png.write(np.stack(pixels))
        return 'data:image/png;base64,' + base64.b64encode(memory.read()).decode(), bounds
