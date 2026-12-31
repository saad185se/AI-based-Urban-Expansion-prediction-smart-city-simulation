"""IP-08: run all steps that make the two images ready for the AI model, one after the other."""
from pathlib import Path

from django.conf import settings

from .align import align
from .bands import prepare, read_bands
from .clip import clip, study_polygon
from .clouds import mask_clouds
from .indices import add_indices
from .raster import StepError
from .storage import place, write, years


def find_images(study):
    """The newest image of each of the two years."""
    images = []
    for year in years(study):
        image = study.images.filter(year=year).first()
        if image is None:
            raise StepError(f'There is no image of {year}. Add it on the satellite image page.')
        images.append(image)
    return images


def run(study):
    """Return the steps with a note, and the error of the step that failed or None."""
    steps = []

    def done(name, note=''):
        steps.append({'name': name, 'done': True, 'note': note})

    name = 'Find the images'
    try:
        images = find_images(study)
        done(name, ' and '.join(i.name for i in images))

        name = 'Mask clouds'
        rasters, notes = [], []
        for image in images:
            raster, percent = mask_clouds(*read_bands(Path(settings.MEDIA_ROOT) / image.path, image.source))
            rasters.append(raster)
            notes.append(f'{image.year}: no cloud band, clouds were not checked' if percent is None
                         else f'{image.year}: {percent}% clouds')
        done(name, '; '.join(notes))

        name = 'Align the two years'
        rasters = list(align(*rasters))
        done(name)

        name = 'Clip to the study area'
        rasters = [clip(r, study_polygon(study)) for r in rasters]
        done(name, f'{rasters[0].shape[1]} x {rasters[0].shape[0]} pixels')

        name = 'Prepare the bands'
        rasters = [prepare(r, i.source) for r, i in zip(rasters, images)]
        done(name, 'Values between 0 and 1')

        name = 'Calculate NDVI, NDBI and NDWI'
        rasters = [add_indices(r) for r in rasters]
        done(name)

        name = 'Store the result'
        for raster, year in zip(rasters, years(study)):
            write(raster, place('prepared', study, year))
        done(name)
    except StepError as e:
        error = str(e)
    except OSError:  # also the errors of rasterio when a file cannot be read or written
        error = 'A file could not be read or written.'
    else:
        return steps, None
    steps.append({'name': name, 'done': False, 'note': error})
    return steps, error
