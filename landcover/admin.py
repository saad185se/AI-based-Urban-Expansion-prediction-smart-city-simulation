from django.contrib import admin

from .models import LandCoverClass


@admin.register(LandCoverClass)
class LandCoverClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'colour', 'description', 'is_active']
    list_editable = ['is_active']
