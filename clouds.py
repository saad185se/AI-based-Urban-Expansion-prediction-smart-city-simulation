"""IP-09: find the clouds with the cloud band of the image and empty these pixels."""
import numpy as np

from .raster import Raster, StepError

LIMIT = 40  # percent. With more clouds too little of the city can be seen


def find_clouds(name, values):
    """True for every pixel with a cloud or the shadow of a cloud."""
    values = values.astype('int64')
    if name == 'qa_pixel':  # Landsat: bit 1 edge of a cloud, bit 3 cloud, bit 4 shadow. Bit 0: no picture
        return (values & 0b11010 > 0) & (values & 1 == 0)
    if name == 'scl':       # Sentinel-2: 3 shadow, 8 and 9 cloud, 10 thin cloud
        return np.isin(values, [3, 8, 9, 10])
    return values > 0       # a simple cloud band: 1 means cloud


def mask_clouds(raster, clouds):
    """Return the image without clouds and the cloud percent. The percent is None without a cloud band."""
    if clouds is None:
        return raster, None
    cloudy = find_clouds(*clouds)
    picture = ~raster.empty()
    percent = round(100 * float((cloudy & picture).sum()) / max(1, int(picture.sum())), 1)
    if percent > LIMIT:
        raise StepError(f'Clouds cover {percent}% of the image. Add a clearer image.')
    bands = {n: np.where(cloudy, np.nan, b).astype('float32') for n, b in raster.bands.items()}
    return Raster(bands, raster.transform, raster.crs), percent
