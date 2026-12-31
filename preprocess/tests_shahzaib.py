"""Tests of IP-10, IP-11 and IP-14."""
import shutil
import tempfile

import numpy as np
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase, override_settings
from rasterio.transform import from_bounds, from_origin

from studies.models import Study

from .align import align
from .clip import clip, study_polygon
from .raster import UTM, Raster, StepError
from .storage import place, read, write

FOLDER = tempfile.mkdtemp()


def utm_image(size=40, pixel=1500, value=None):
    """An image over Lahore: 60 km x 60 km."""
    band = np.arange(size * size, dtype='float32').reshape(size, size) if value is None else np.full((size, size), value, 'float32')
    return Raster({'red': band}, from_origin(405000, 3510000, pixel, pixel), UTM)


class AlignTests(SimpleTestCase):
    def test_ip10_different_grids_become_equal(self):
        second = Raster({'red': np.full((50, 50), 7, 'float32')}, from_bounds(73.9, 31.1, 74.8, 31.8, 50, 50), 'EPSG:4326')
        first, second = align(utm_image(), second)
        self.assertEqual((first.crs, first.shape, first.transform), (second.crs, second.shape, second.transform))
        self.assertAlmostEqual(float(np.nanmean(second.bands['red'])), 7, places=3)

    def test_ip10_equal_grids_stay_the_same(self):
        a, b = utm_image(), utm_image()
        first, second = align(a, b)
        np.testing.assert_array_equal(first.bands['red'], a.bands['red'])
        self.assertIs(second, b)

    def test_ip10_same_place_in_both(self):
        """A bright spot must be at the same pixel after the move to a finer grid."""
        coarse, fine = utm_image(40, 1500, 0), utm_image(80, 750, 0)
        fine.bands['red'][40:44, 20:24] = 9
        first, second = align(coarse, fine)
        row, column = np.unravel_index(np.nanargmax(second.bands['red']), second.shape)
        self.assertIn(row, (20, 21))
        self.assertIn(column, (10, 11))


class ClipTests(SimpleTestCase):
    def test_ip11_only_the_polygon_is_left(self):
        square = {'type': 'Polygon', 'coordinates': [[[74.2, 31.4], [74.4, 31.4], [74.4, 31.5], [74.2, 31.5], [74.2, 31.4]]]}
        small = clip(utm_image(), square)
        self.assertLess(small.shape[0], 12)
        self.assertLess(small.shape[1], 16)
        self.assertTrue(np.isfinite(small.bands['red']).any())

    def test_ip11_image_outside_the_area(self):
        karachi = {'type': 'Polygon', 'coordinates': [[[67, 24.8], [67.2, 24.8], [67.2, 25], [67, 24.8]]]}
        with self.assertRaises(StepError):
            clip(utm_image(), karachi)

    def test_ip11_zones(self):
        north = study_polygon(Study(area='north'))['coordinates'][0]
        self.assertTrue(all(lat >= 31.4999 for lng, lat in north))
        self.assertEqual(north[0], north[-1])


@override_settings(MEDIA_ROOT=FOLDER)
class DatasetTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(FOLDER, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user('me')
        self.client.force_login(self.user)
        self.study = Study.objects.create(owner=self.user, name='A', area='full', first_year=2015, second_year=2025)
        self.url = f'/api/studies/{self.study.id}/dataset/save/'

    def prepare(self):
        for year in (2015, 2025):
            write(utm_image(), place('prepared', self.study, year))

    def test_ip14_save_and_open_again(self):
        self.prepare()
        self.assertEqual(self.client.post(self.url).status_code, 200)
        self.assertEqual([d.year for d in self.study.datasets.all()], [2015, 2025])
        again = read(place('datasets', self.study, 2015))
        np.testing.assert_array_equal(again.bands['red'], utm_image().bands['red'])

    def test_ip14_save_twice_keeps_one_row_for_each_year(self):
        self.prepare()
        self.client.post(self.url)
        self.client.post(self.url)
        self.assertEqual(self.study.datasets.count(), 2)

    def test_ip14_nothing_prepared(self):
        shutil.rmtree(FOLDER, ignore_errors=True)
        self.assertEqual(self.client.post(self.url).status_code, 400)

    def test_ip14_other_user_is_blocked(self):
        self.prepare()
        self.client.force_login(User.objects.create_user('other'))
        self.assertEqual(self.client.post(self.url).status_code, 400)
        self.assertEqual(self.study.datasets.count(), 0)
