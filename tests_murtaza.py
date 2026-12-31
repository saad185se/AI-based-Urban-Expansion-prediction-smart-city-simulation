"""Tests of IP-09, IP-12 and IP-15."""
import tempfile
from pathlib import Path

import numpy as np
from django.test import SimpleTestCase

from .bands import NEEDED, find_bands, missing_bands, prepare, read_bands
from .clouds import find_clouds, mask_clouds
from .indices import add_indices
from .raster import UTM, Raster, StepError
from .samples import write_sample


class ImageTests(SimpleTestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'image.tif'


class CloudTests(ImageTests):
    def clouds(self, rows):
        qa = np.full((60, 60), 64)  # bit 6: clear
        qa[:rows] = 8               # bit 3: cloud
        return qa

    def test_ip09_clouds_become_empty(self):
        raster, clouds = read_bands(write_sample(self.path, cloud=self.clouds(6)))
        masked, percent = mask_clouds(raster, clouds)
        self.assertEqual(percent, 10)
        self.assertTrue(np.isnan(masked.bands['red'][:6]).all())
        self.assertTrue(np.isfinite(masked.bands['red'][6:]).all())

    def test_ip09_no_cloud_band(self):
        raster, clouds = read_bands(write_sample(self.path))
        masked, percent = mask_clouds(raster, clouds)
        self.assertIsNone(percent)
        self.assertIs(masked, raster)

    def test_ip09_too_many_clouds(self):
        with self.assertRaises(StepError):
            mask_clouds(*read_bands(write_sample(self.path, cloud=self.clouds(40))))

    def test_ip09_sentinel_classes(self):
        self.assertEqual(find_clouds('scl', np.array([4, 5, 3, 8, 9, 10])).tolist(), [False, False, True, True, True, True])


class BandTests(ImageTests):
    def test_ip12_values_between_0_and_1(self):
        raster, _ = read_bands(write_sample(self.path))
        ready = prepare(raster)
        self.assertEqual(list(ready.bands), NEEDED)
        for band in ready.bands.values():
            self.assertTrue(0 <= band.min() and band.max() <= 1)

    def test_ip12_empty_pixels_stay_empty(self):
        raster, _ = read_bands(write_sample(self.path))
        raster.bands['red'][0, 0] = np.nan
        self.assertTrue(np.isnan(prepare(raster).bands['red'][0, 0]))

    def test_ip12_band_names_of_satellites(self):
        landsat8 = ['SR_B2', 'SR_B3', 'SR_B4', 'SR_B5', 'SR_B6', 'QA_PIXEL']
        self.assertEqual(find_bands(landsat8, 6, 'Landsat 8'), {'blue': 1, 'green': 2, 'red': 3, 'nir': 4, 'swir': 5})
        sentinel = ['B04', 'B03', 'B02', 'B08', 'B11']
        self.assertEqual(find_bands(sentinel, 5, 'Sentinel-2'), {'blue': 3, 'green': 2, 'red': 1, 'nir': 4, 'swir': 5})

    def test_ip12_missing_band(self):
        self.assertEqual(missing_bands([None], 1), ['green', 'red', 'nir', 'swir'])
        with self.assertRaisesMessage(StepError, 'swir'):
            read_bands(write_sample(self.path, names=NEEDED[:4]))

    def test_ip12_landsat_formula(self):
        raster, _ = read_bands(write_sample(self.path, value=10000))
        blue = prepare(raster, 'Landsat 8').bands['blue'][0, 0]  # the stored value is 10500
        self.assertAlmostEqual(float(blue), 10500 * 0.0000275 - 0.2, places=5)

    def test_ip12_sharp_image_is_made_smaller(self):
        raster, _ = read_bands(write_sample(self.path, pixel=10))
        self.assertEqual(raster.shape, (20, 20))
        self.assertAlmostEqual(raster.transform.a, 30)


class IndexTests(SimpleTestCase):
    def indices(self, **values):
        bands = {n: np.array([[values.get(n, .3)]], 'float32') for n in NEEDED}
        return {n: float(b[0, 0]) for n, b in add_indices(Raster(bands, None, UTM)).bands.items()}

    def test_ip15_known_values(self):
        i = self.indices(red=.2, nir=.6, swir=.2, green=.2)
        self.assertAlmostEqual(i['ndvi'], .5, places=5)
        self.assertAlmostEqual(i['ndbi'], -.5, places=5)
        self.assertAlmostEqual(i['ndwi'], -.5, places=5)

    def test_ip15_zero_does_not_stop_it(self):
        i = self.indices(red=0, nir=0)
        self.assertTrue(np.isnan(i['ndvi']))
        self.assertEqual(i['ndwi'], 1)
