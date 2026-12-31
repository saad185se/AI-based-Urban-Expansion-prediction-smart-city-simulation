"""IP-06: check an uploaded image before it is saved."""
import rasterio
from rasterio.errors import RasterioError
from rasterio.io import MemoryFile
from rasterio.warp import transform_bounds

from imagery.details import find_source
from studies.views_save import EAST, NORTH, SOUTH, WEST

from .bands import missing_bands


def check(file, source):
    """file is an open image. Return an error message, or None when the image can be used."""
    if file.crs is None or file.transform.is_identity:
        return 'The image has no map location, so it cannot be placed on Lahore.'
    west, south, east, north = transform_bounds(file.crs, 'EPSG:4326', *file.bounds)
    if west > EAST or east < WEST or south > NORTH or north < SOUTH:
        return 'The image does not cover Lahore.'
    missing = missing_bands(file.descriptions, file.count, source)
    if missing:
        return 'The image has no ' + ', '.join(missing) + ' band. Needed: blue, green, red, nir and swir.'
    return None


def check_upload(upload):
    """Check a file that Django received. A large one is on the disk, a small one is in the memory."""
    source = find_source(upload.name)
    try:
        if hasattr(upload, 'temporary_file_path'):
            with rasterio.open(upload.temporary_file_path(), driver='GTiff') as file:
                return check(file, source)
        upload.seek(0)
        with MemoryFile(upload.read()) as memory, memory.open(driver='GTiff') as file:
            return check(file, source)
    except RasterioError:
        return 'The file cannot be opened as an image. It may be damaged.'
    finally:
        upload.seek(0)
