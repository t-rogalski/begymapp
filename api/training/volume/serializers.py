from rest_framework import serializers

from fitness.models import AppUser


class SessionRefSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class SessionVolumeSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    sets = serializers.FloatField()
    status = serializers.CharField()
    intensity = serializers.FloatField()
    trained = serializers.BooleanField()


class MuscleTargetSerializer(serializers.Serializer):
    weekly_min = serializers.FloatField()
    weekly_ideal = serializers.FloatField()
    weekly_max = serializers.FloatField()
    session_min = serializers.FloatField()
    session_ideal = serializers.FloatField()
    session_max = serializers.FloatField()
    freq_min = serializers.IntegerField()
    freq_max = serializers.IntegerField()


class MuscleContributionSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField()
    name = serializers.CharField()
    sets = serializers.FloatField()
    direct = serializers.BooleanField()


class MuscleVolumeSerializer(serializers.Serializer):
    group = serializers.CharField()
    weekly_sets = serializers.FloatField()
    direct_sets = serializers.FloatField()
    indirect_sets = serializers.FloatField()
    frequency = serializers.IntegerField()
    status = serializers.CharField()
    per_session = SessionVolumeSerializer(many=True)
    target = MuscleTargetSerializer()
    contributions = MuscleContributionSerializer(many=True)


class GroupVolumeSerializer(serializers.Serializer):
    weekly_sets = serializers.FloatField()
    frequency = serializers.IntegerField()
    status = serializers.CharField()
    per_session = SessionVolumeSerializer(many=True)
    target = MuscleTargetSerializer()


class VolumeWarningSerializer(serializers.Serializer):
    code = serializers.CharField()
    muscle = serializers.CharField()
    message = serializers.CharField()


class PlanVolumeSerializer(serializers.Serializer):
    sessions = SessionRefSerializer(many=True)
    muscles = serializers.DictField(child=MuscleVolumeSerializer())
    groups = serializers.DictField(child=GroupVolumeSerializer())
    goal = serializers.CharField()
    warnings = VolumeWarningSerializer(many=True)


class PreviewExerciseSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField(min_value=1)
    sets = serializers.IntegerField(min_value=0, max_value=20)


class PreviewSessionSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False, min_value=1)
    name = serializers.CharField(max_length=100)
    exercises = PreviewExerciseSerializer(many=True)


class VolumePreviewRequestSerializer(serializers.Serializer):
    sessions = PreviewSessionSerializer(many=True, max_length=14)
    # Defaults to the user's goal; the generator preview passes its own.
    goal = serializers.ChoiceField(choices=AppUser.Goal.choices, required=False)
