from django.contrib import admin

from .models import ImageryYear, Study


@admin.register(ImageryYear)
class ImageryYearAdmin(admin.ModelAdmin):
    list_display = ['year', 'available']
    list_editable = ['available']
admin.site.register(Study)