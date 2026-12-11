from rest_framework import serializers

from fitness.models import AppUser, Equipment, Injury

from .exercise_serializers import ExerciseSerializer
from .split_templates import SLOT_PATTERNS, SLOT_ROLES


# Registration and the profile accept no equipment; only plans need some.
EQUIPMENT_REQUIRED = 'Wybierz co najmniej jeden element sprzętu.'

GENERATOR_LEVEL_VALUES = (
    AppUser.ExperienceLevel.BEGINNER,
    AppUser.ExperienceLevel.INTERMEDIATE,
)
GENERATOR_LEVEL_CHOICES = tuple(
    (level, level) for level in GENERATOR_LEVEL_VALUES
)


def known_values(profile_values, choices):
    """Profile lists are unvalidated JSON, so keep only the known choices."""
    if not isinstance(profile_values, list):
        return []
    return [value for value in profile_values if value in choices.values]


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
        allow_empty=False,
        error_messages={'empty': EQUIPMENT_REQUIRED},
        help_text='Defaults to the profile; at least one item is required.',
    )
    injuries = serializers.ListField(
        child=serializers.ChoiceField(choices=Injury.choices),
        required=False,
        help_text='Defaults to the profile.',
    )
    injured_joints = serializers.ListField(
        child=serializers.ChoiceField(choices=Injury.choices),
        required=False,
        help_text='Alias of `injuries` sent by the mobile app.',
    )

    def validate(self, attrs):
        user = self.context['request'].user
        alias = attrs.pop('injured_joints', None)
        if alias is not None:
            attrs.setdefault('injuries', alias)
        attrs.setdefault('injuries', known_values(user.injuries, Injury))
        attrs.setdefault(
            'available_equipment', known_values(user.available_equipment, Equipment),
        )
        if not attrs['available_equipment']:  # empty profile, nothing in the request
            raise serializers.ValidationError({'available_equipment': EQUIPMENT_REQUIRED})
        if 'experience_level' not in attrs:
            profile_level = user.experience_level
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
