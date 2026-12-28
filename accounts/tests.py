from django.contrib.auth.models import User
from django.test import Client, TestCase

from .models import Profile


class ProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('ahsan', 'ahsan@example.com', 'Lahore@2026')

    def save(self, data):
        return self.client.post('/api/profile/', data, content_type='application/json')

    def test_am03_logout_ends_session(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.post('/api/logout/').status_code, 200)
        self.assertEqual(self.client.get('/api/profile/').status_code, 401)

    def test_am03_needs_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post('/api/logout/').status_code, 403)

    def test_am07_saves_profile_in_database(self):
        self.client.force_login(self.user)
        self.assertEqual(self.save({'name': 'Muhammad Ahsan', 'affiliation': 'BSSE'}).status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Muhammad Ahsan')
        self.assertEqual(Profile.objects.get(user=self.user).affiliation, 'BSSE')

    def test_am07_rejects_bad_data(self):
        self.client.force_login(self.user)
        self.assertEqual(self.save({'name': '  '}).status_code, 400)
        self.assertEqual(self.save({'name': 'a' * 151}).status_code, 400)
        self.assertEqual(self.save([1]).status_code, 400)

    def test_am07_needs_login(self):
        self.assertEqual(self.client.get('/api/profile/').status_code, 401)


class FrontendTests(TestCase):
    def test_page_and_files_open(self):
        self.assertContains(self.client.get('/'), 'js/app.js')
        self.assertEqual(self.client.get('/js/app.js').status_code, 200)

    def test_private_files_stay_private(self):
        for path in ['/db.sqlite3', '/config/settings.py', '/js/../config/settings.py']:
            self.assertIn(self.client.get(path).status_code, [400, 404])
