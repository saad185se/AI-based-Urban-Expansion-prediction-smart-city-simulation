from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    """Extra details of a user. Name, email and password are in Django's own User table."""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    affiliation = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.user.username
