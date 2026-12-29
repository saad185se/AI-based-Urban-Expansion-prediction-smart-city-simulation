import re

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase


class AdminTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user('admin', 'admin@example.com', 'Lahore@2026', is_staff=True)
        self.user = User.objects.create_user('user', 'user@example.com', 'Lahore@2026')

    def post(self, path, data=None):
        return self.client.post(path, data or {}, content_type='application/json')

    def test_am04_reset_link_works_once(self):
        self.post('/api/password-reset/', {'email': 'user@example.com'})
        uid, token = re.search(r'uid=(.+)&token=(.+)#reset', mail.outbox[0].body).groups()
        data = {'uid': uid, 'token': token, 'password': 'Newpass@2026'}
        self.assertEqual(self.post('/api/password-reset/confirm/', data).status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('Newpass@2026'))
        self.assertEqual(self.post('/api/password-reset/confirm/', data).status_code, 400)

    def test_am04_wrong_token_and_unknown_email(self):
        self.post('/api/password-reset/', {'email': 'nobody@example.com'})
        self.assertEqual(len(mail.outbox), 0)
        data = {'uid': 'MQ', 'token': 'wrong', 'password': 'Newpass@2026'}
        self.assertEqual(self.post('/api/password-reset/confirm/', data).status_code, 400)

    def test_am05_only_admin_can_open_users(self):
        self.assertEqual(self.client.get('/api/users/').status_code, 401)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get('/api/users/').status_code, 403)
        self.assertEqual(self.post(f'/api/users/{self.admin.id}/toggle/').status_code, 403)

    def test_am06_admin_turns_account_off_and_on(self):
        self.client.force_login(self.admin)
        self.assertEqual(len(self.client.get('/api/users/').json()['users']), 2)
        self.assertEqual(self.post(f'/api/users/{self.user.id}/toggle/').status_code, 200)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertEqual(self.post(f'/api/users/{self.admin.id}/toggle/').status_code, 400)
