from django.test import TestCase

from .models import ImageryYear


class YearTests(TestCase):
    def check(self, first, second):
        return self.client.get('/api/years/check/', {'first': first, 'second': second}).status_code

    def test_ip03_lists_2015_to_2025(self):
        self.assertEqual(self.client.get('/api/years/').json()['years'], list(range(2015, 2026)))

    def test_ip03_hides_year_without_images(self):
        ImageryYear.objects.filter(year=2017).update(available=False)
        self.assertNotIn(2017, self.client.get('/api/years/').json()['years'])
        self.assertEqual(self.check(2015, 2017), 400)

    def test_ip03_checks_the_two_years(self):
        self.assertEqual(self.check(2015, 2025), 200)
        self.assertEqual(self.check(2025, 2015), 400)
        self.assertEqual(self.check(2015, 2015), 400)
        self.assertEqual(self.check(2010, 2025), 400)
        self.assertEqual(self.check('x', 2025), 400)
