"""Merge the `isolation_abs` movement pattern into `core`.

No split template has an isolation_abs slot, so those exercises were never
picked; the core slot already handles both rep-based and timed exercises.
"""
from django.db import migrations, models


def abs_to_core(apps, schema_editor):
    Exercise = apps.get_model('fitness', 'Exercise')
    Exercise.objects.filter(movement_pattern='isolation_abs').update(movement_pattern='core')


class Migration(migrations.Migration):

    dependencies = [
        ('fitness', '0013_merge_lats_into_back'),
    ]

    operations = [
        migrations.RunPython(abs_to_core, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='exercise',
            name='movement_pattern',
            field=models.CharField(choices=[('horizontal_push', 'Horizontal push'), ('vertical_push', 'Vertical push'), ('horizontal_pull', 'Horizontal pull'), ('vertical_pull', 'Vertical pull'), ('squat', 'Squat'), ('hinge', 'Hinge'), ('core', 'Core'), ('isolation_quads', 'Isolation quads'), ('isolation_hamstrings', 'Isolation hamstrings'), ('isolation_calves', 'Isolation calves'), ('isolation_lateral_delt', 'Isolation lateral delt'), ('isolation_rear_delt', 'Isolation rear delt'), ('isolation_chest', 'Isolation chest'), ('isolation_traps', 'Isolation traps'), ('isolation_lats', 'Isolation lats'), ('isolation_biceps', 'Isolation biceps'), ('isolation_triceps', 'Isolation triceps')], max_length=50),
        ),
    ]
