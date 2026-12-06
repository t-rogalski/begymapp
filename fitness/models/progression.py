from django.db import models
from django.db.models import Q

from .exercises import WorkoutExercise


class WorkoutExerciseWeekPrescription(models.Model):
    workout_exercise = models.ForeignKey(
        WorkoutExercise,
        on_delete=models.CASCADE,
        related_name='weekly_prescriptions',
    )
    week_number = models.PositiveSmallIntegerField()
    target_sets = models.PositiveSmallIntegerField()
    rep_min = models.PositiveSmallIntegerField(blank=True, null=True)
    rep_max = models.PositiveSmallIntegerField(blank=True, null=True)
    target_rir = models.PositiveSmallIntegerField(blank=True, null=True)
    rest_seconds = models.PositiveSmallIntegerField()

    class Meta:
        db_table = 'workout_exercise_week_prescription'
        constraints = [
            models.UniqueConstraint(
                fields=['workout_exercise', 'week_number'],
                name='unique_workout_exercise_prescription_week',
            ),
            models.CheckConstraint(
                condition=Q(target_rir__gte=0, target_rir__lte=4),
                name='week_prescription_rir_0_4',
            ),
            models.CheckConstraint(
                condition=(
                    Q(rep_min__isnull=True)
                    | Q(rep_max__isnull=True)
                    | Q(rep_max__gte=models.F('rep_min'))
                ),
                name='week_prescription_rep_range_valid',
            ),
        ]
