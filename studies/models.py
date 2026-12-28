from django.db import models


class ImageryYear(models.Model):
    """A year that has satellite images (IP-03)."""
    year = models.PositiveSmallIntegerField(unique=True)
    available = models.BooleanField(default=True)

    class Meta:
        ordering = ['year']

    def __str__(self):
        return str(self.year)
