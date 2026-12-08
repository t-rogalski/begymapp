"""Merge `upper_back` and `lower_back` into one `back` muscle.

`upper_back` is renamed (it keeps its id, so the display order stays).
Each exercise's `lower_back` weight moves to `back`; when the exercise
already has both, the higher weight wins. Then `lower_back` is removed.
"""
from django.db import migrations


def merge_back(apps, schema_editor):
    Muscle = apps.get_model('fitness', 'Muscle')
    ExerciseMuscle = apps.get_model('fitness', 'ExerciseMuscle')

    back = Muscle.objects.filter(name='upper_back').first()
    lower = Muscle.objects.filter(name='lower_back').first()
    if back is None:
        if lower is None:
            return  # fresh database: seed_muscles creates `back`
        lower.name = 'back'
        lower.save(update_fields=['name'])
        return
    back.name = 'back'
    back.save(update_fields=['name'])
    if lower is None:
        return

    for link in ExerciseMuscle.objects.filter(muscle=lower):
        existing = ExerciseMuscle.objects.filter(
            exercise_id=link.exercise_id, muscle=back,
        ).first()
        if existing is None:
            link.muscle = back
            link.save(update_fields=['muscle'])
            continue
        if link.weight > existing.weight:
            existing.weight = link.weight
            existing.save(update_fields=['weight'])
        link.delete()
    lower.delete()


class Migration(migrations.Migration):

    dependencies = [
        ('fitness', '0011_rir_only_exercises'),
    ]

    operations = [
        migrations.RunPython(merge_back, migrations.RunPython.noop),
    ]
