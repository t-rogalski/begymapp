from rest_framework import serializers

from fitness.models import AppUser, Equipment, Injury

from .exercise_serializers import ExerciseSerializer
from .split_templates import SLOT_PATTERNS, SLOT_ROLES


GENERATOR_LEVEL_VALUES = (
    AppUser.ExperienceLevel.BEGINNER,
    AppUser.ExperienceLevel.INTERMEDIATE,
)
GENERATOR_LEVEL_CHOICES = tuple(
    (level, level) for level in GENERATOR_LEVEL_VALUES
)


class GeneratePlanRequestSerializer(serializers.Serializer):
    training_days = serializers.IntegerField(min_value=2, max_value=6)
    experience_level = serializers.ChoiceField(
        choices=GENERATOR_LEVEL_CHOICES,
        required=False,
    )
    goals = serializers.ListField(
        child=serializers.ChoiceField(choices=AppUser.Goal.choices),
        required=False,
        default=list,
    )
    available_equipment = serializers.ListField(
        child=serializers.ChoiceField(choices=Equipment.choices),
        required=False,
        default=list,
    )
    injured_joints = serializers.ListField(
        child=serializers.ChoiceField(choices=Injury.choices),
        required=False,
        default=list,
    )

    def validate(self, attrs):
        if 'experience_level' not in attrs:
            profile_level = self.context['request'].user.experience_level
            attrs['experience_level'] = (
                profile_level
                if profile_level in GENERATOR_LEVEL_VALUES
                else AppUser.ExperienceLevel.INTERMEDIATE
            )
        return attrs


class ScoredExerciseSerializer(serializers.Serializer):
    exercise = ExerciseSerializer(read_only=True)
    score = serializers.FloatField(min_value=0, max_value=100)


class ExercisePrescriptionSerializer(serializers.Serializer):
    sets = serializers.IntegerField(min_value=1)
    reps_min = serializers.IntegerField(min_value=1)
    reps_max = serializers.IntegerField(min_value=1)
    rir = serializers.IntegerField(min_value=0, max_value=4, allow_null=True)
    rest_sec = serializers.IntegerField(min_value=0)


class GeneratedExerciseSlotSerializer(serializers.Serializer):
    order = serializers.IntegerField(min_value=1)
    movement_pattern = serializers.ChoiceField(choices=SLOT_PATTERNS)
    role = serializers.ChoiceField(choices=SLOT_ROLES)
    selected_exercise = ScoredExerciseSerializer(allow_null=True)
    alternatives = ScoredExerciseSerializer(many=True)
    prescription = ExercisePrescriptionSerializer()
    rep_prescription = ExercisePrescriptionSerializer(allow_null=True, required=False)
    time_prescription = ExercisePrescriptionSerializer(allow_null=True, required=False)


class GeneratedTrainingDaySerializer(serializers.Serializer):
    day_number = serializers.IntegerField(min_value=1)
    week_day = serializers.IntegerField(min_value=1, max_value=7)
    name = serializers.CharField()
    slots = GeneratedExerciseSlotSerializer(many=True)


class ScheduleDaySerializer(serializers.Serializer):
    day_of_week = serializers.IntegerField(min_value=1, max_value=7)
    workout_name = serializers.CharField(allow_null=True)
    is_rest = serializers.BooleanField()


class GeneratedPlanSerializer(serializers.Serializer):
    name = serializers.CharField()
    days_per_week = serializers.IntegerField(min_value=2, max_value=6)
    experience_level = serializers.ChoiceField(
        choices=GENERATOR_LEVEL_CHOICES,
    )
    goal = serializers.ChoiceField(choices=AppUser.Goal.choices)
    split_name = serializers.CharField()
    recommended_schedule = ScheduleDaySerializer(many=True)
    days = GeneratedTrainingDaySerializer(many=True)
