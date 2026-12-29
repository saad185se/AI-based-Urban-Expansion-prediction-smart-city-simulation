from django.db import models


class LandCoverClass(models.Model):
    """One type of land on the map, for example vegetation (LC-01)."""
    name = models.CharField(max_length=40, unique=True)
    colour = models.CharField(max_length=7)  # for example #2E7D32
    description = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.name
