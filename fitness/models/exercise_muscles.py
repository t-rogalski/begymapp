from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from .exercises import Exercise
from .plans import Muscle


# An exercise trains a muscle directly (prime mover, a set counts fully)
# or indirectly (synergist, a set counts as half). No other weights exist.
DIRECT_WEIGHT = Decimal('1.00')
INDIRECT_WEIGHT = Decimal('0.50')
MUSCLE_WEIGHTS = (DIRECT_WEIGHT, INDIRECT_WEIGHT)


def validate_muscle_weight(value):
    """Muscle share of a set: 1.0 direct or 0.5 indirect."""
    if Decimal(str(value)) not in MUSCLE_WEIGHTS:
        raise ValidationError('Muscle weight must be 1.0 (direct) or 0.5 (indirect).')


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
                condition=Q(weight__in=MUSCLE_WEIGHTS),
                name='exercise_muscle_weight_direct_or_indirect',
            ),
        ]

    @property
    def is_direct(self):
        return self.weight == DIRECT_WEIGHT

    def __str__(self):
        return f'{self.exercise} - {self.muscle} ({self.weight})'
