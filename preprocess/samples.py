"""Small made-up images for the tests. They are not satellite data."""
import tempfile
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin

NAMES = ('blue', 'green', 'red', 'nir', 'swir')


def write_sample(path, names=NAMES, size=60, pixel=1000, value=2000, cloud=None, left=405000, top=3510000):
    """Write a GeoTIFF over Lahore (60 km x 60 km). cloud is an array for one more band called qa_pixel."""
    count = len(names) + (cloud is not None)
    with rasterio.open(path, 'w', driver='GTiff', width=size, height=size, count=count, dtype='uint16',
                       crs='EPSG:32643', transform=from_origin(left, top, pixel, pixel)) as file:
        for i, name in enumerate(names, 1):
            file.write(np.full((size, size), value + 500 * i, 'uint16'), i)
            if name:
                file.set_band_description(i, name)
        if cloud is not None:
            file.write(cloud.astype('uint16'), count)
            file.set_band_description(count, 'qa_pixel')
    return path


def sample_bytes(**options):
    """The same image as bytes, for upload tests."""
    with tempfile.TemporaryDirectory() as folder:
        return write_sample(Path(folder) / 'image.tif', **options).read_bytes()
