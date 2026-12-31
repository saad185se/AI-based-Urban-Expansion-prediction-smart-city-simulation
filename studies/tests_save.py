import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from preprocess.samples import sample_bytes

from .models import Study

FOLDER = tempfile.mkdtemp()
REAL = sample_bytes()  # a small GeoTIFF of Lahore


def polygon(*points):
    return {'type': 'Feature', 'properties': {}, 'geometry': {'type': 'Polygon', 'coordinates': [list(points)]}}


@override_settings(MEDIA_ROOT=FOLDER)
class SaveTests(TestCase):
    good = {'name': 'Test', 'area': 'north', 'first_year': 2015, 'second_year': 2025}
    ring = [[74.2, 31.4], [74.4, 31.4], [74.4, 31.6], [74.2, 31.4]]

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(FOLDER, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user('me')
        self.client.force_login(self.user)

    def save(self, **change):
        return self.client.post('/api/studies/save/', {**self.good, **change}, content_type='application/json')

    def upload(self, study_id, name, content):
        return self.client.post(f'/api/studies/{study_id}/image/', {'image': SimpleUploadedFile(name, content)})

    def test_ip01_saves_zone_and_changes_it(self):
        study_id = self.save().json()['id']
        self.assertEqual(self.save(id=study_id, area='south').status_code, 200)
        self.assertEqual(Study.objects.get().area, 'south')

    def test_ip01_rejects_bad_data(self):
        for change in [{'area': 'karachi'}, {'name': ''}, {'second_year': 2015}]:
            self.assertEqual(self.save(**change).status_code, 400)

    def test_ip02_saves_geojson(self):
        self.assertEqual(self.save(area='custom', boundary=polygon(*self.ring)).status_code, 200)
        self.assertEqual(Study.objects.get().boundary['geometry']['coordinates'][0], self.ring)

    def test_ip02_rejects_bad_boundary(self):
        open_ring = self.ring[:3] + [[74.3, 31.5]]
        karachi = [[67.0, 24.8], [67.2, 24.8], [67.2, 25.0], [67.0, 24.8]]
        for boundary in [None, {}, polygon(*self.ring[:2]), polygon(*open_ring), polygon(*karachi)]:
            self.assertEqual(self.save(area='custom', boundary=boundary).status_code, 400)

    def test_ip04_uploads_only_tiff(self):
        study_id = self.save().json()['id']
        self.assertEqual(self.upload(study_id, 'photo.jpg', b'II*\x00data').status_code, 400)
        self.assertEqual(self.upload(study_id, 'fake.tif', b'hello').status_code, 400)
        self.assertEqual(self.upload(study_id, 'real.tif', REAL).status_code, 200)
        self.assertEqual(b''.join(self.client.get(f'/api/studies/{study_id}/image/open/').streaming_content), REAL)

    def test_other_user_cannot_touch_my_study(self):
        study_id = self.save().json()['id']
        self.upload(study_id, 'real.tif', REAL)
        self.client.force_login(User.objects.create_user('other'))
        self.assertEqual(self.save(id=study_id).status_code, 400)
        self.assertEqual(self.upload(study_id, 'real.tif', REAL).status_code, 400)
        self.assertEqual(self.client.get(f'/api/studies/{study_id}/image/open/').status_code, 404)
