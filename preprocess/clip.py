"""IP-11: keep only the pixels inside the study area."""
import numpy as np
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
from rasterio.windows import Window, transform as window_transform

from .raster import Raster, StepError

# Simple outline of Lahore district, the same as in js/model.js: latitude, longitude
LAHORE = [(31.70, 74.41), (31.66, 74.50), (31.60, 74.56), (31.55, 74.60), (31.47, 74.64), (31.42, 74.58),
          (31.36, 74.54), (31.30, 74.47), (31.25, 74.36), (31.22, 74.22), (31.27, 74.12), (31.34, 74.05),
          (31.40, 74.11), (31.46, 74.19), (31.52, 74.25), (31.59, 74.29), (31.63, 74.33)]
# A zone is the part of the district where this number is above zero
ZONES = {'north': lambda p: p[0] - 31.50, 'south': lambda p: 31.40 - p[0], 'east': lambda p: p[1] - 74.42}


def cut(points, side):
    """The part of a polygon where side(point) is above zero."""
    new = []
    for i, a in enumerate(points):
        b = points[(i + 1) % len(points)]
        fa, fb = side(a), side(b)
        if fa >= 0:
            new.append(a)
        if fa * fb < 0:  # the line a-b crosses the border of the zone
            t = fa / (fa - fb)
            new.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return new


def study_polygon(study):
    """The study area as a GeoJSON polygon (longitude first)."""
    if study.area == 'custom':
        return study.boundary['geometry']
    points = cut(LAHORE, ZONES[study.area]) if study.area in ZONES else LAHORE
    ring = [(lng, lat) for lat, lng in points]
    return {'type': 'Polygon', 'coordinates': [ring + ring[:1]]}


def clip(raster, polygon):
    """Empty the pixels outside the polygon and cut the image to its size."""
    shape = transform_geom('EPSG:4326', raster.crs, polygon)
    outside = geometry_mask([shape], raster.shape, raster.transform)
    filled = ~outside & ~raster.empty()
    if not filled.any():
        raise StepError('The image does not cover the study area. Add another image.')
    rows, columns = np.where(~outside)
    top, bottom, left, right = rows.min(), rows.max() + 1, columns.min(), columns.max() + 1
    bands = {}
    for name, band in raster.bands.items():
        band = np.where(outside, np.nan, band).astype('float32')
        bands[name] = band[top:bottom, left:right]
    window = Window(left, top, right - left, bottom - top)
    return Raster(bands, window_transform(window, raster.transform), raster.crs)
