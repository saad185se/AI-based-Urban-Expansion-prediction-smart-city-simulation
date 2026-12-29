from django.contrib.auth.models import User
from django.test import TestCase


class AuthTests(TestCase):
    good = {'name': 'Saad Khalid', 'email': 'Saad@Example.com', 'password': 'Lahore@2026'}

    def post(self, path, data):
        return self.client.post(path, data, content_type='application/json')

    def test_am01_saves_user_with_hashed_password(self):
        self.assertEqual(self.post('/api/signup/', self.good).status_code, 201)
        user = User.objects.get(email='saad@example.com')
        self.assertNotEqual(user.password, 'Lahore@2026')
        self.assertTrue(user.check_password('Lahore@2026'))

    def test_am01_rejects_bad_forms(self):
        self.post('/api/signup/', self.good)
        self.assertEqual(self.post('/api/signup/', self.good).status_code, 400)
        for change in [{'name': ' '}, {'email': 'abc'}, {'password': '123'}]:
            data = {**self.good, 'email': 'new@example.com', **change}
            self.assertEqual(self.post('/api/signup/', data).status_code, 400)

    def test_am02_login_starts_session(self):
        self.post('/api/signup/', self.good)
        data = {'email': 'saad@example.com', 'password': 'Lahore@2026'}
        self.assertEqual(self.post('/api/login/', data).status_code, 200)
        self.assertEqual(self.client.get('/api/profile/').status_code, 200)

    def test_am02_rejects_wrong_password_and_inactive_user(self):
        self.post('/api/signup/', self.good)
        self.assertEqual(self.post('/api/login/', {'email': 'saad@example.com', 'password': 'x'}).status_code, 400)
        User.objects.update(is_active=False)
        self.assertEqual(self.post('/api/login/', {'email': 'saad@example.com', 'password': 'Lahore@2026'}).status_code, 400)