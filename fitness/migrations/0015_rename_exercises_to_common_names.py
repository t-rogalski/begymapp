"""Rename exercises to the names used in the gym, keeping their ids.

seed_exercises upserts by name, so without this a rename would create a new
row and leave the old one (still referenced by existing plans) behind.
"""
from django.db import migrations

RENAMES = {
    'Spięcia brzucha na wyciągu': 'Allahy (spięcia brzucha na wyciągu klęcząc)',
    'Pullover z hantlem na ławce': 'Przenoszenie hantla za głowę na ławce (pullover)',
}


def rename(apps, mapping):
    Exercise = apps.get_model('fitness', 'Exercise')
    for old, new in mapping.items():
        if not Exercise.objects.filter(name=new).exists():
            Exercise.objects.filter(name=old).update(name=new)


def forwards(apps, schema_editor):
    rename(apps, RENAMES)


def backwards(apps, schema_editor):
    rename(apps, {new: old for old, new in RENAMES.items()})


class Migration(migrations.Migration):

    dependencies = [
        ('fitness', '0014_merge_isolation_abs_into_core'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
