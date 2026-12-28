from django.contrib import admin

from .models import ImageryYear


@admin.register(ImageryYear)
class ImageryYearAdmin(admin.ModelAdmin):
    list_display = ['year', 'available']
    list_editable = ['available']
