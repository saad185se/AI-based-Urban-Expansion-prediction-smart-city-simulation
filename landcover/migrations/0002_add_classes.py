"""Fill the table with the four land-cover classes."""
from django.db import migrations

CLASSES = [
    ('Built-up', '#D32F2F', 'Houses, shops, factories and other buildings'),
    ('Vegetation', '#2E7D32', 'Farm land, parks, trees and grass'),
    ('Roads', '#616161', 'Main roads, streets and parking areas'),
    ('Other', '#C2A878', 'Open soil, water and all remaining land'),
]


def add_classes(apps, schema_editor):
    LandCoverClass = apps.get_model('landcover', 'LandCoverClass')
    for name, colour, description in CLASSES:
        LandCoverClass.objects.get_or_create(name=name, defaults={'colour': colour, 'description': description})


class Migration(migrations.Migration):
    dependencies = [('landcover', '0001_initial')]
    operations = [migrations.RunPython(add_classes, migrations.RunPython.noop)]
