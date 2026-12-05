from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from .exercises import Exercise, WorkoutExercise
from .plans import Workout
from .users import AppUser


class WorkoutLog(models.Model):
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE)
    workout = models.ForeignKey(
        Workout,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    date = models.DateField()
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    plan_week = models.PositiveSmallIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'workout_log'
        indexes = [models.Index(fields=['user', 'date'])]

    def __str__(self):
        return f'{self.user} - {self.date}'


class SetLog(models.Model):
    workout_log = models.ForeignKey(WorkoutLog, on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT)
    workout_exercise = models.ForeignKey(
        WorkoutExercise,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    set_number = models.PositiveSmallIntegerField()
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2)
    reps = models.PositiveSmallIntegerField()
    rir = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(4)],
    )

    class Meta:
        db_table = 'set_log'
        indexes = [models.Index(fields=['exercise', 'workout_log'])]
        constraints = [
            models.CheckConstraint(
                condition=Q(rir__isnull=True) | Q(rir__gte=0, rir__lte=4),
                name='set_log_rir_0_4',
            ),
        ]

    def __str__(self):
        return f'{self.workout_log} - {self.exercise} set {self.set_number}'
