"""Fill the table with the years 2015 to 2025."""
from django.db import migrations


def add_years(apps, schema_editor):
    ImageryYear = apps.get_model('studies', 'ImageryYear')
    for year in range(2015, 2026):
        ImageryYear.objects.get_or_create(year=year)


class Migration(migrations.Migration):
    dependencies = [('studies', '0001_initial')]
    operations = [migrations.RunPython(add_years, migrations.RunPython.noop)]
