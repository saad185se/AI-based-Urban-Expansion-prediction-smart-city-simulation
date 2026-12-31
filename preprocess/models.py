from django.db import models


class PreparedDataset(models.Model):
    """The prepared image of one year, saved for the AI model (IP-14)."""
    study = models.ForeignKey('studies.Study', on_delete=models.CASCADE, related_name='datasets')
    year = models.PositiveSmallIntegerField()
    path = models.CharField(max_length=255)  # the place of the file inside MEDIA_ROOT
    saved_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['year']
        constraints = [models.UniqueConstraint(fields=['study', 'year'], name='one_dataset_for_each_year')]

    def __str__(self):
        return f'{self.study} {self.year}'
