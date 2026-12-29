from django.db import models


class SatelliteImage(models.Model):
    """One uploaded image of an analysis (IP-07) with its details (IP-05)."""
    study = models.ForeignKey('studies.Study', on_delete=models.CASCADE, related_name='images')
    name = models.CharField(max_length=200)                 # the name that the user gave the file
    path = models.CharField(max_length=255)                 # the place of the file inside MEDIA_ROOT
    size = models.PositiveBigIntegerField()                 # in bytes
    year = models.PositiveSmallIntegerField(null=True)      # first or second year of the analysis
    taken_on = models.DateField(null=True, blank=True)      # empty when the file name has no date
    source = models.CharField(max_length=40, blank=True)    # for example Landsat 8
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']  # the newest first

    def __str__(self):
        return self.name
