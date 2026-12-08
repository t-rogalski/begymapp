"""Merge `lats` into the `back` muscle (higher weight wins), then drop `lats`."""
from django.db import migrations


def merge_lats(apps, schema_editor):
    Muscle = apps.get_model('fitness', 'Muscle')
    ExerciseMuscle = apps.get_model('fitness', 'ExerciseMuscle')

    lats = Muscle.objects.filter(name='lats').first()
    if lats is None:
        return  # fresh database: seed_muscles creates `back` only
    back = Muscle.objects.filter(name='back').first()
    if back is None:
        lats.name = 'back'
        lats.save(update_fields=['name'])
        return

    for link in ExerciseMuscle.objects.filter(muscle=lats):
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
    lats.delete()


class Migration(migrations.Migration):

    dependencies = [
        ('fitness', '0012_merge_back_muscles'),
    ]

    operations = [
        migrations.RunPython(merge_lats, migrations.RunPython.noop),
    ]
