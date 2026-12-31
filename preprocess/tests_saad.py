"""Tests of IP-06, IP-08 and IP-13."""
import shutil
import tempfile
from pathlib import Path

import numpy as np
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile, TemporaryUploadedFile
from django.test import TestCase, override_settings

from studies.models import Study

from .samples import sample_bytes
from .storage import place, read

FOLDER = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=FOLDER)
class PrepareTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(FOLDER, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user('me')
        self.client.force_login(self.user)
        self.study = Study.objects.create(owner=self.user, name='A', area='north', first_year=2015, second_year=2025)
        shutil.rmtree(Path(FOLDER) / 'prepared', ignore_errors=True)  # a test database uses the same ids again
        self.url = f'/api/studies/{self.study.id}/'

    def upload(self, year=2015, name='image.tif', **sample):
        file = SimpleUploadedFile(name, sample_bytes(**sample))
        return self.client.post(self.url + 'image/', {'image': file, 'year': year})

    def run_steps(self):
        return self.client.post(self.url + 'prepare/run/').json()

    def test_ip06_good_image(self):
        self.assertEqual(self.upload().status_code, 200)

    def test_ip06_missing_band(self):
        answer = self.upload(names=['blue', 'green', 'red'])
        self.assertEqual(answer.status_code, 400)
        self.assertIn('nir, swir', answer.json()['error'])
        self.assertEqual(self.study.images.count(), 0)

    def test_ip06_other_city(self):
        self.assertIn('Lahore', self.upload(left=0, top=2800000).json()['error'])

    def test_ip06_damaged_file(self):
        file = SimpleUploadedFile('a.tif', b'II*\x00' + b'nothing' * 20)
        self.assertEqual(self.client.post(self.url + 'image/', {'image': file}).status_code, 400)

    def test_ip06_large_file_on_the_disk(self):
        from .validate import check_upload
        file = TemporaryUploadedFile('a.tif', 'image/tiff', 0, None)
        file.write(sample_bytes())
        file.flush()
        self.assertIsNone(check_upload(file))

    def test_ip08_all_steps(self):
        cloud = np.full((60, 60), 64)
        cloud[25:27] = 8
        self.upload(2015, cloud=cloud)
        self.upload(2025, size=30, pixel=2000)  # another grid and no cloud band
        answer = self.run_steps()
        self.assertEqual(answer['status'], 'Completed', answer)
        self.assertEqual(len(answer['steps']), 7)
        self.assertIn('not checked', answer['steps'][1]['note'])
        first, second = (read(place('prepared', self.study, y)) for y in (2015, 2025))
        self.assertEqual(list(first.bands), ['blue', 'green', 'red', 'nir', 'swir', 'ndvi', 'ndbi', 'ndwi'])
        self.assertEqual((first.shape, first.transform), (second.shape, second.transform))
        self.assertTrue(self.client.get(self.url + 'prepare/').json()['prepared'])

    def test_ip08_one_year_only(self):
        self.upload(2015)
        answer = self.run_steps()
        self.assertEqual(answer['status'], 'Failed')
        self.assertIn('no image of 2025', answer['steps'][-1]['note'])

    def test_ip13_picture_of_each_layer(self):
        self.upload(2015)
        self.upload(2025)
        self.run_steps()
        for layer in ('natural', 'ndvi', 'ndbi', 'ndwi'):
            answer = self.client.get(f'{self.url}prepared/2025/{layer}/').json()
            self.assertTrue(answer['picture'].startswith('data:image/png;base64,iVBOR'))
            (south, west), (north, east) = answer['bounds']
            self.assertTrue(31.4 < south < north < 31.8 and 74 < west < east < 74.8)

    def test_ip13_not_prepared(self):
        self.assertEqual(self.client.get(self.url + 'prepared/2015/natural/').status_code, 400)

    def test_other_user_is_blocked(self):
        self.client.force_login(User.objects.create_user('other'))
        self.assertEqual(self.client.get(self.url + 'prepare/').status_code, 400)
        self.assertEqual(self.client.post(self.url + 'prepare/run/').status_code, 400)
        self.assertEqual(self.client.get(self.url + 'prepared/2015/natural/').status_code, 400)
