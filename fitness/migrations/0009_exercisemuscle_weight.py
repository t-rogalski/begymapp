from decimal import Decimal

import django.db.models.deletion
from django.db import migrations, models

import fitness.models.exercise_muscles

PRIMARY_WEIGHT = Decimal('1.00')
SECONDARY_WEIGHT = Decimal('0.50')


def primary_flag_to_weight(apps, schema_editor):
    ExerciseMuscle = apps.get_model('fitness', 'ExerciseMuscle')
    ExerciseMuscle.objects.filter(is_primary=True).update(weight=PRIMARY_WEIGHT)
    ExerciseMuscle.objects.filter(is_primary=False).update(weight=SECONDARY_WEIGHT)


def weight_to_primary_flag(apps, schema_editor):
    ExerciseMuscle = apps.get_model('fitness', 'ExerciseMuscle')
    ExerciseMuscle.objects.filter(weight__gte=Decimal('0.75')).update(is_primary=True)
    ExerciseMuscle.objects.filter(weight__lt=Decimal('0.75')).update(is_primary=False)


class Migration(migrations.Migration):

    dependencies = [
        ('fitness', '0008_trainingplan_recommended_schedule'),
    ]

    operations = [
        migrations.AlterModelOptions(name='muscle', options={'ordering': ['id']}),
        migrations.AlterField(
            model_name='muscle',
            name='muscle_group',
            field=models.CharField(
                choices=[
                    ('chest', 'Chest'), ('shoulders', 'Shoulders'), ('arms', 'Arms'),
                    ('back', 'Back'), ('legs', 'Legs'), ('core', 'Core'),
                ],
                max_length=50,
            ),
        ),
        migrations.AddField(
            model_name='exercisemuscle',
            name='weight',
            field=models.DecimalField(decimal_places=2, max_digits=3, null=True),
        ),
        migrations.AlterField(
            model_name='exercisemuscle',
            name='is_primary',
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(primary_flag_to_weight, weight_to_primary_flag),
        migrations.RemoveField(model_name='exercisemuscle', name='is_primary'),
        migrations.AlterField(
            model_name='exercisemuscle',
            name='weight',
            field=models.DecimalField(
                decimal_places=2,
                max_digits=3,
                validators=[fitness.models.exercise_muscles.validate_muscle_weight],
            ),
        ),
        migrations.AlterField(
            model_name='exercisemuscle',
            name='exercise',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='muscle_weights',
                to='fitness.exercise',
            ),
        ),
        migrations.AlterField(
            model_name='exercisemuscle',
            name='muscle',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='exercise_weights',
                to='fitness.muscle',
            ),
        ),
        migrations.AddConstraint(
            model_name='exercisemuscle',
            constraint=models.CheckConstraint(
                condition=models.Q(('weight__gt', 0), ('weight__lte', 1)),
                name='exercise_muscle_weight_0_1',
            ),
        ),
    ]
