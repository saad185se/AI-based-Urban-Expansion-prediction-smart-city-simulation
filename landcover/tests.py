from django.test import TestCase

from .models import LandCoverClass


class ClassListTests(TestCase):
    def names(self):
        return [c['name'] for c in self.client.get('/api/classes/').json()['classes']]

    def test_four_classes_are_ready(self):
        self.assertEqual(self.names(), ['Built-up', 'Vegetation', 'Roads', 'Other'])

    def test_every_class_has_colour_and_description(self):
        for c in self.client.get('/api/classes/').json()['classes']:
            self.assertRegex(c['colour'], r'^#[0-9A-F]{6}$')
            self.assertTrue(c['description'])

    def test_inactive_class_is_hidden(self):
        LandCoverClass.objects.filter(name='Other').update(is_active=False)
        self.assertEqual(self.names(), ['Built-up', 'Vegetation', 'Roads'])
