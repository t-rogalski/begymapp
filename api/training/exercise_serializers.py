from django.db.models import Max
from rest_framework import serializers

from fitness.models import (
    AppUser,
    Exercise,
    WorkoutExercise,
)

from .rep_range import rep_field, validate_rep_range


class ExerciseSerializer(serializers.ModelSerializer):
    """Exercise with its muscle weight map.

    `primary_muscles` / `secondary_muscles` are derived from the weights
    (compatibility for older clients); prefetch `muscle_weights__muscle`.
    """

    muscle_weights = serializers.SerializerMethodField()
    primary_muscles = serializers.ListField(
        child=serializers.CharField(),
        read_only=True,
    )
    secondary_muscles = serializers.ListField(
        child=serializers.CharField(),
        read_only=True,
    )

    class Meta:
        model = Exercise
        fields = [
            'id',
            'name',
            'movement_pattern',
            'exercise_role',
            'equipment',
            'rir_only',
            'laterality',
            'sfr',
            'skill_requirement',
            'stability',
            'recovery_cost',
            'axial_load',
            'length_bias',
            'loading_scheme',
            'joint_shoulder',
            'joint_elbow',
            'joint_knee',
            'joint_lower_back',
            'muscle_weights',
            'primary_muscles',
            'secondary_muscles',
        ]

    def get_muscle_weights(self, obj) -> dict[str, float]:
        return {
            link.muscle.name: float(link.weight)
            for link in obj.muscle_weights.all()
        }


class WorkoutExerciseSerializer(serializers.ModelSerializer):
    exercise_id = serializers.PrimaryKeyRelatedField(
        source='exercise',
        queryset=Exercise.objects.all(),
    )
    loading_scheme = serializers.CharField(
        source='exercise.loading_scheme',
        read_only=True,
    )
    rir_only = serializers.BooleanField(
        source='exercise.rir_only',
        read_only=True,
    )
    target_sets = serializers.IntegerField(min_value=1, max_value=32767)
    rep_min = rep_field()
    rep_max = rep_field()
    position = serializers.IntegerField(
        min_value=1,
        max_value=32767,
        required=False,
    )
    target_rir = serializers.IntegerField(
        min_value=0,
        max_value=4,
        allow_null=True,
        required=False,
    )
    rest_seconds = serializers.IntegerField(min_value=0, max_value=32767)

    class Meta:
        model = WorkoutExercise
        fields = [
            'id',
            'exercise_id',
            'loading_scheme',
            'rir_only',
            'position',
            'target_sets',
            'rep_min',
            'rep_max',
            'target_rir',
            'rest_seconds',
        ]
        read_only_fields = ['id']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        week_number = self.context.get('week_number')
        if week_number is not None and instance.workout.plan.is_generated:
            prescription = next(
                (
                    item
                    for item in instance.weekly_prescriptions.all()
                    if item.week_number == week_number
                ),
                None,
            )
            if prescription is not None:
                data.update({
                    'target_sets': prescription.target_sets,
                    'rep_min': prescription.rep_min,
                    'rep_max': prescription.rep_max,
                    'target_rir': prescription.target_rir,
                    'rest_seconds': prescription.rest_seconds,
                })
        if (
            instance.workout.plan.experience_level
            == AppUser.ExperienceLevel.BEGINNER
        ):
            data['target_rir'] = None
        return data

    def validate_exercise_id(self, value):
        workout_exercises = WorkoutExercise.objects.filter(
            workout=self.context['workout'],
            exercise=value,
        )
        if self.instance:
            workout_exercises = workout_exercises.exclude(
                pk=self.instance.pk,
            )
        if workout_exercises.exists():
            raise serializers.ValidationError(
                'This exercise is already in the workout.',
            )
        return value

    def validate(self, attrs):
        exercise = attrs.get(
            'exercise',
            self.instance.exercise if self.instance else None,
        )
        validate_rep_range(
            attrs,
            rir_only=bool(exercise and exercise.rir_only),
            instance=self.instance,
        )
        if (
            self.context['workout'].plan.experience_level
            == AppUser.ExperienceLevel.BEGINNER
        ):
            attrs['target_rir'] = None
        return attrs

    def validate_position(self, value):
        workout_exercises = WorkoutExercise.objects.filter(
            workout=self.context['workout'],
            position=value,
        )
        if self.instance:
            workout_exercises = workout_exercises.exclude(pk=self.instance.pk)
        if workout_exercises.exists():
            raise serializers.ValidationError(
                'This position is already used in the workout.',
            )
        return value

    def create(self, validated_data):
        if 'position' not in validated_data:
            last_position = WorkoutExercise.objects.filter(
                workout=self.context['workout'],
            ).aggregate(max_position=Max('position'))['max_position'] or 0
            if last_position >= 32767:
                raise serializers.ValidationError({
                    'position': 'This workout cannot contain more exercises.',
                })
            validated_data['position'] = last_position + 1
        return super().create(validated_data)
