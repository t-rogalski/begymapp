from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from .plans import Workout
from .users import Equipment


class Exercise(models.Model):
    class MovementPattern(models.TextChoices):
        HORIZONTAL_PUSH = 'horizontal_push', 'Horizontal push'
        VERTICAL_PUSH = 'vertical_push', 'Vertical push'
        HORIZONTAL_PULL = 'horizontal_pull', 'Horizontal pull'
        VERTICAL_PULL = 'vertical_pull', 'Vertical pull'
        SQUAT = 'squat', 'Squat'
        HINGE = 'hinge', 'Hinge'
        CORE = 'core', 'Core'
        ISOLATION_QUADS = 'isolation_quads', 'Isolation quads'
        ISOLATION_HAMSTRINGS = 'isolation_hamstrings', 'Isolation hamstrings'
        ISOLATION_CALVES = 'isolation_calves', 'Isolation calves'
        ISOLATION_LATERAL_DELT = 'isolation_lateral_delt', 'Isolation lateral delt'
        ISOLATION_REAR_DELT = 'isolation_rear_delt', 'Isolation rear delt'
        ISOLATION_CHEST = 'isolation_chest', 'Isolation chest'
        ISOLATION_ABS = 'isolation_abs', 'Isolation abs'
        ISOLATION_TRAPS = 'isolation_traps', 'Isolation traps'
        ISOLATION_LATS = 'isolation_lats', 'Isolation lats'
        ISOLATION_BICEPS = 'isolation_biceps', 'Isolation biceps'
        ISOLATION_TRICEPS = 'isolation_triceps', 'Isolation triceps'

    class ExerciseRole(models.TextChoices):
        PRIMARY = 'primary', 'Primary'
        SECONDARY = 'secondary', 'Secondary'
        ACCESSORY = 'accessory', 'Accessory'

    class Laterality(models.TextChoices):
        BILATERAL = 'bilateral', 'Bilateral'
        UNILATERAL = 'unilateral', 'Unilateral'
        ALTERNATING = 'alternating', 'Alternating'

    class LengthBias(models.TextChoices):
        STRETCHED = 'stretched', 'Stretched'
        MIDRANGE = 'midrange', 'Midrange'
        SHORTENED = 'shortened', 'Shortened'

    class LoadingScheme(models.TextChoices):
        WEIGHT = 'weight', 'Weight'
        REPS = 'reps', 'Reps'
        TIME = 'time', 'Time'
        BAND_TENSION = 'band_tension', 'Band tension'

    name = models.CharField(max_length=150, unique=True)
    movement_pattern = models.CharField(
        max_length=50,
        choices=MovementPattern.choices,
    )
    exercise_role = models.CharField(
        max_length=20,
        choices=ExerciseRole.choices,
    )
    equipment = models.CharField(max_length=20, choices=Equipment.choices)
    # Bodyweight work prescribed by RIR alone, without a rep range.
    rir_only = models.BooleanField(default=False)
    laterality = models.CharField(max_length=20, choices=Laterality.choices)
    sfr = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    skill_requirement = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    stability = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    recovery_cost = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    axial_load = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3)],
    )
    length_bias = models.CharField(max_length=20, choices=LengthBias.choices)
    loading_scheme = models.CharField(
        max_length=20,
        choices=LoadingScheme.choices,
    )
    joint_shoulder = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(3)],
    )
    joint_elbow = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(3)],
    )
    joint_knee = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(3)],
    )
    joint_lower_back = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(3)],
    )

    class Meta:
        db_table = 'exercise'
        constraints = [
            models.CheckConstraint(
                condition=Q(sfr__gte=1, sfr__lte=5),
                name='exercise_sfr_1_5',
            ),
            models.CheckConstraint(
                condition=Q(skill_requirement__gte=1, skill_requirement__lte=5),
                name='exercise_skill_1_5',
            ),
            models.CheckConstraint(
                condition=Q(stability__gte=1, stability__lte=5),
                name='exercise_stability_1_5',
            ),
            models.CheckConstraint(
                condition=Q(recovery_cost__gte=1, recovery_cost__lte=5),
                name='exercise_recovery_1_5',
            ),
            models.CheckConstraint(
                condition=Q(axial_load__gte=1, axial_load__lte=3),
                name='exercise_axial_load_1_3',
            ),
            models.CheckConstraint(
                condition=Q(joint_shoulder__gte=0, joint_shoulder__lte=3),
                name='exercise_shoulder_0_3',
            ),
            models.CheckConstraint(
                condition=Q(joint_elbow__gte=0, joint_elbow__lte=3),
                name='exercise_elbow_0_3',
            ),
            models.CheckConstraint(
                condition=Q(joint_knee__gte=0, joint_knee__lte=3),
                name='exercise_knee_0_3',
            ),
            models.CheckConstraint(
                condition=Q(joint_lower_back__gte=0, joint_lower_back__lte=3),
                name='exercise_lower_back_0_3',
            ),
        ]

    def __str__(self):
        return self.name

    # Compatibility layer for code that still expects primary/secondary lists.
    # Derived from `muscle_weights` (prefetch `muscle_weights__muscle`).
    PRIMARY_WEIGHT_THRESHOLD = 0.75

    @property
    def primary_muscles(self):
        return [
            link.muscle.name for link in self.muscle_weights.all()
            if link.weight >= self.PRIMARY_WEIGHT_THRESHOLD
        ]

    @property
    def secondary_muscles(self):
        return [
            link.muscle.name for link in self.muscle_weights.all()
            if link.weight < self.PRIMARY_WEIGHT_THRESHOLD
        ]


class WorkoutExercise(models.Model):
    workout = models.ForeignKey(Workout, on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT)
    position = models.PositiveSmallIntegerField()
    target_sets = models.PositiveSmallIntegerField()
    # Null for `Exercise.rir_only` exercises (sets to a RIR, no rep range).
    rep_min = models.PositiveSmallIntegerField(blank=True, null=True)
    rep_max = models.PositiveSmallIntegerField(blank=True, null=True)
    target_rir = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(4)],
    )
    rest_seconds = models.PositiveSmallIntegerField()

    class Meta:
        db_table = 'workout_exercise'
        unique_together = [('workout', 'position')]
        constraints = [
            models.CheckConstraint(
                condition=Q(target_rir__gte=0, target_rir__lte=4),
                name='workout_exercise_rir_0_4',
            ),
        ]

    def __str__(self):
        return f'{self.workout} - {self.exercise}'
