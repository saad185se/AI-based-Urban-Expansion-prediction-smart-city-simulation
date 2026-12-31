"""The image that all steps share: named bands with their place on the map."""
from dataclasses import dataclass

import numpy as np

UTM = 'EPSG:32643'  # WGS 84 / UTM zone 43N, the map system for Lahore, in metres


class StepError(Exception):
    """A step cannot go on. The text is shown to the user."""


@dataclass
class Raster:
    bands: dict        # for example {'red': 2D array}; an empty pixel is NaN
    transform: object  # the place and size of the pixels
    crs: object        # the map system

    @property
    def shape(self):
        return next(iter(self.bands.values())).shape

    def empty(self):
        """True for every pixel that has no value in at least one band."""
        return np.any([np.isnan(b) for b in self.bands.values()], axis=0)
