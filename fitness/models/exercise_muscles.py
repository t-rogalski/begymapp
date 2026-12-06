from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from .exercises import Exercise
from .plans import Muscle


def validate_muscle_weight(value):
    """Muscle share of a set: 1.0 prime mover, 0.5 synergist, 0.25 minor."""
    if not Decimal('0') < Decimal(value) <= Decimal('1'):
        raise ValidationError('Muscle weight must be in the range (0, 1].')


class ExerciseMuscle(models.Model):
    exercise = models.ForeignKey(
        Exercise,
        on_delete=models.CASCADE,
        related_name='muscle_weights',
    )
    muscle = models.ForeignKey(
        Muscle,
        on_delete=models.CASCADE,
        related_name='exercise_weights',
    )
    weight = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        validators=[validate_muscle_weight],
    )

    class Meta:
        db_table = 'exercise_muscle'
        unique_together = [('exercise', 'muscle')]
        constraints = [
            models.CheckConstraint(
                condition=Q(weight__gt=0, weight__lte=1),
                name='exercise_muscle_weight_0_1',
            ),
        ]

    def __str__(self):
        return f'{self.exercise} - {self.muscle} ({self.weight})'
