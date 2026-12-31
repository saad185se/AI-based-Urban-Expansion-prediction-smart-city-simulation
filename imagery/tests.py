import shutil
import tempfile
from datetime import date
from pathlib import Path

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from preprocess.samples import sample_bytes
from studies.models import Study

from .details import find_date, find_source

FOLDER = tempfile.mkdtemp()
REAL = sample_bytes()  # a small GeoTIFF of Lahore
LANDSAT = 'LC08_L2SP_149038_20150412_20200909_02_T1.TIF'


@override_settings(MEDIA_ROOT=FOLDER)
class ImageTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(FOLDER, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user('me')
        self.client.force_login(self.user)
        self.study = Study.objects.create(owner=self.user, name='A', area='full', first_year=2015, second_year=2025)

    def upload(self, name, year=''):
        file = SimpleUploadedFile(name, REAL)
        return self.client.post(f'/api/studies/{self.study.id}/image/', {'image': file, 'year': year})

    def images(self):
        return self.client.get(f'/api/studies/{self.study.id}/images/').json()['images']

    def files(self):
        return [p for p in Path(FOLDER).rglob('*') if p.is_file()]

    def test_ip05_details_from_file_name(self):
        self.upload(LANDSAT, 2015)
        image = self.images()[0]
        self.assertEqual((image['year'], image['taken_on'], image['source']), (2015, '2015-04-12', 'Landsat 8'))

    def test_ip05_name_without_details(self):
        self.upload('my_photo.tif')
        image = self.images()[0]
        self.assertEqual((image['year'], image['taken_on'], image['source']), (None, None, ''))

    def test_ip05_reads_names(self):
        self.assertEqual(find_source('S2A_MSIL2A_20250315T054641_N0511.tif'), 'Sentinel-2')
        self.assertEqual(find_date('S2A_MSIL2A_20250315T054641_N0511.tif'), date(2025, 3, 15))
        self.assertIsNone(find_date('scene_20251399.tif'))  # there is no month 13

    def test_ip07_lists_and_removes(self):
        self.upload('first.tif', 2015)
        self.upload('second.tif', 2025)
        before = len(self.files())
        images = self.images()
        self.assertEqual([i['name'] for i in images], ['second.tif', 'first.tif'])
        self.assertEqual(self.client.post(f"/api/images/{images[0]['id']}/remove/").status_code, 200)
        self.assertEqual([i['name'] for i in self.images()], ['first.tif'])
        self.assertEqual(len(self.files()), before - 1)
        self.study.refresh_from_db()
        self.assertIn('first', self.study.image.name)  # the image that is left is shown

    def test_ip07_remove_last_image(self):
        self.upload('only.tif')
        self.client.post(f'/api/studies/{self.study.id}/image/remove/')
        self.study.refresh_from_db()
        self.assertEqual((self.images(), self.study.image.name), ([], ''))

    def test_ip07_other_user_is_blocked(self):
        self.upload('mine.tif')
        image_id = self.images()[0]['id']
        self.client.force_login(User.objects.create_user('other'))
        self.assertEqual(self.client.get(f'/api/studies/{self.study.id}/images/').status_code, 400)
        self.assertEqual(self.client.post(f'/api/images/{image_id}/remove/').status_code, 400)
        self.client.force_login(self.user)
        self.assertEqual(len(self.images()), 1)
