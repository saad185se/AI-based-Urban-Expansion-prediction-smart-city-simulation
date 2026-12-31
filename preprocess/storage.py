"""IP-14: write prepared images to files and keep the finished dataset.

prepared/<study>/<year>.tif   the result of the last run, replaced by the next run
datasets/<study>/<year>.tif   the dataset that the user saved
"""
import shutil
from pathlib import Path

import numpy as np
import rasterio
from django.conf import settings

from .models import PreparedDataset
from .raster import Raster, StepError


def place(folder, study, year):
    return Path(settings.MEDIA_ROOT) / folder / str(study.id) / f'{year}.tif'


def write(raster, path):
    """Save all bands with their names in one GeoTIFF."""
    path.parent.mkdir(parents=True, exist_ok=True)
    height, width = raster.shape
    with rasterio.open(path, 'w', driver='GTiff', width=width, height=height, count=len(raster.bands),
                       dtype='float32', crs=raster.crs, transform=raster.transform, nodata=np.nan,
                       compress='deflate') as file:
        for number, (name, band) in enumerate(raster.bands.items(), 1):
            file.write(band.astype('float32'), number)
            file.set_band_description(number, name)


def read(path):
    with rasterio.open(path) as file:
        bands = {name: file.read(i) for i, name in enumerate(file.descriptions, 1)}
        return Raster(bands, file.transform, file.crs)


def years(study):
    return [study.first_year, study.second_year]


def is_prepared(study):
    return all(place('prepared', study, year).exists() for year in years(study))


def save_dataset(study):
    """Copy the result of the last run and remember it in the database."""
    if not is_prepared(study):
        raise StepError('Prepare the images first.')
    for year in years(study):
        target = place('datasets', study, year)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(place('prepared', study, year), target)
        PreparedDataset.objects.update_or_create(
            study=study, year=year, defaults={'path': target.relative_to(settings.MEDIA_ROOT).as_posix()})
    study.datasets.exclude(year__in=years(study)).delete()  # the user may have changed the years
