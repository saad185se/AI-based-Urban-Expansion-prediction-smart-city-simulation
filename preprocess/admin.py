from django.contrib import admin

from .models import PreparedDataset

admin.site.register(PreparedDataset, list_display=['study', 'year', 'path', 'saved_at'])
