from django.contrib import admin

from .models import SatelliteImage


@admin.register(SatelliteImage)
class SatelliteImageAdmin(admin.ModelAdmin):
    """Only for looking. Images are removed on the website, so that the file is deleted too."""
    list_display = ['name', 'study', 'year', 'taken_on', 'source', 'uploaded_at']

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
