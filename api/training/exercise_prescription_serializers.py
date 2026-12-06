from rest_framework import serializers

from fitness.models import AppUser, WorkoutExerciseWeekPrescription

from .rep_range import rep_field, validate_rep_range


class WorkoutExerciseWeekPrescriptionSerializer(
    serializers.ModelSerializer,
):
    week_number = serializers.IntegerField(min_value=1)
    target_sets = serializers.IntegerField(min_value=1, max_value=32767)
    rep_min = rep_field()
    rep_max = rep_field()
    target_rir = serializers.IntegerField(
        min_value=0,
        max_value=4,
        allow_null=True,
        required=False,
    )
    rest_seconds = serializers.IntegerField(min_value=0, max_value=32767)

    class Meta:
        model = WorkoutExerciseWeekPrescription
        fields = [
            'week_number',
            'target_sets',
            'rep_min',
            'rep_max',
            'target_rir',
            'rest_seconds',
        ]

    def validate(self, attrs):
        validate_rep_range(attrs, rir_only=self.context.get('rir_only', False))
        if (
            self.context.get('experience_level')
            == AppUser.ExperienceLevel.BEGINNER
        ):
            attrs['target_rir'] = None
        return attrs
