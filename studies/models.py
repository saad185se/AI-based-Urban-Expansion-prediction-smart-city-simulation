from django.contrib.auth.models import User
from django.db import models


class ImageryYear(models.Model):
    """A year that has satellite images (IP-03)."""
    year = models.PositiveSmallIntegerField(unique=True)
    available = models.BooleanField(default=True)

    class Meta:
        ordering = ['year']

    def __str__(self):
        return str(self.year)


class Study(models.Model):
    """One saved analysis of a user (AM-08)."""
    AREAS = [('full', 'Lahore district'), ('north', 'North zone'), ('south', 'South zone'), ('east', 'East zone'),
             ('custom', 'Custom boundary')]

    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    area = models.CharField(max_length=20, choices=AREAS)
    first_year = models.PositiveSmallIntegerField()
    second_year = models.PositiveSmallIntegerField()
    boundary = models.JSONField(null=True, blank=True)             # IP-02: GeoJSON
    image = models.FileField(upload_to='satellite/', blank=True)  # IP-04
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.name
