"""IP-12: find the needed bands in a GeoTIFF, read them, and bring their values between 0 and 1."""
import math
import re

import numpy as np
import rasterio
from rasterio.enums import Resampling

from .raster import Raster, StepError

NEEDED = ['blue', 'green', 'red', 'nir', 'swir']  # nir: near infrared, swir: short-wave infrared
PIXEL = 30  # metres, the pixel size of Landsat. Sharper images are made smaller to save memory

# Band numbers of each satellite, in the order of NEEDED. The last one tells about clouds
NUMBERS = {
    'Landsat 4': ['1', '2', '3', '4', '5'], 'Landsat 5': ['1', '2', '3', '4', '5'], 'Landsat 7': ['1', '2', '3', '4', '5'],
    'Landsat 8': ['2', '3', '4', '5', '6'], 'Landsat 9': ['2', '3', '4', '5', '6'],
    'Sentinel-2': ['2', '3', '4', '8', '11'],
}
CLOUD_NAMES = ['qa_pixel', 'scl', 'cloud']


def find_bands(names, count, source=''):
    """Return the band number of every needed band, for example {'red': 3}.

    names are the band names inside the file. Many programs write 'red' or 'SR_B4'.
    When the file has no names, the first five bands must be in the order of NEEDED.
    """
    names = [(n or '').strip().lower() for n in names]
    if not any(names):
        return {band: i for i, band in enumerate(NEEDED, 1) if i <= count}
    found = {band: names.index(band) + 1 for band in NEEDED if band in names}
    for band, number in zip(NEEDED, NUMBERS.get(source, [])):
        for i, name in enumerate(names, 1):
            if re.fullmatch(rf'(sr_)?b0?{number}', name):
                found.setdefault(band, i)
    return found


def find_cloud_band(names):
    """Return the name and the number of the cloud band, or (None, None)."""
    for i, name in enumerate(names, 1):
        if (name or '').strip().lower() in CLOUD_NAMES:
            return name.strip().lower(), i
    return None, None


def missing_bands(names, count, source=''):
    found = find_bands(names, count, source)
    return [band for band in NEEDED if band not in found]


def small_shape(file):
    """Rows and columns of the image when a pixel is not smaller than PIXEL."""
    metres = file.crs.linear_units_factor[1] if file.crs.is_projected else 111320  # one degree in metres
    step = max(1, PIXEL / (abs(file.transform.a) * metres))
    return max(1, math.ceil(file.height / step - .01)), max(1, math.ceil(file.width / step - .01))


def read_bands(path, source=''):
    """Read the needed bands. Return the raster and the cloud band as (name, values) or None."""
    with rasterio.open(path) as file:
        missing = missing_bands(file.descriptions, file.count, source)
        if missing:
            raise StepError('Missing bands: ' + ', '.join(missing) + '.')
        numbers = find_bands(file.descriptions, file.count, source)
        shape = small_shape(file)
        bands = {}
        for band in NEEDED:
            values = file.read(numbers[band], out_shape=shape, resampling=Resampling.average, masked=True)
            bands[band] = values.astype('float32').filled(np.nan)
        # In satellite images 0 in all bands means that there is no picture at this place
        nothing = np.all([b == 0 for b in bands.values()], axis=0)
        for band in bands.values():
            band[nothing] = np.nan
        name, number = find_cloud_band(file.descriptions)
        clouds = (name, file.read(number, out_shape=shape, resampling=Resampling.nearest)) if name else None
        transform = file.transform * file.transform.scale(file.width / shape[1], file.height / shape[0])
        return Raster(bands, transform, file.crs), clouds


def prepare(raster, source=''):
    """Bring the values between 0 and 1. All bands are treated the same, so their relation stays correct."""
    highest = max((float(np.nanmax(b)) for b in raster.bands.values() if np.isfinite(b).any()), default=0)
    if highest <= 0:
        raise StepError('The image has no usable pixels.')
    if highest <= 1.5:                       # the values are reflectance already
        scale, shift = 1, 0
    elif source.startswith('Landsat') and highest > 10000:  # Landsat Collection 2, surface reflectance
        scale, shift = 0.0000275, -0.2
    elif source == 'Sentinel-2':             # Sentinel-2 stores reflectance x 10000
        scale, shift = 1 / 10000, 0
    else:                                    # not known: divide by the highest value
        scale, shift = 1 / highest, 0
    bands = {name: np.clip(band * scale + shift, 0, 1).astype('float32') for name, band in raster.bands.items()}
    return Raster(bands, raster.transform, raster.crs)
