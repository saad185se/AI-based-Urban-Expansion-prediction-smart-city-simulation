"""IP-07: add and delete image records. The upload page of IP-04 uses these two functions."""
from django.core.files.storage import default_storage

from .details import find_date, find_source
from .models import SatelliteImage


def add_record(study, file, year):
    """Remember the image that was just saved in study.image."""
    taken_on = find_date(file.name)
    if year not in (study.first_year, study.second_year):
        year = taken_on.year if taken_on else None
    return SatelliteImage.objects.create(
        study=study, name=file.name[-200:], path=study.image.name, size=file.size,
        year=year, taken_on=taken_on, source=find_source(file.name))


def delete_record(image):
    """Delete the file and its record. The newest image that is left is shown on the map."""
    study = image.study
    default_storage.delete(image.path)
    image.delete()
    newest = study.images.first()
    study.image = newest.path if newest else ''
    study.save()
