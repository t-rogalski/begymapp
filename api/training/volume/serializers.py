from rest_framework import serializers


class SessionRefSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class SessionVolumeSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    reps = serializers.FloatField()
    status = serializers.CharField()
    intensity = serializers.FloatField()
    trained = serializers.BooleanField()


class MuscleTargetSerializer(serializers.Serializer):
    session_min = serializers.FloatField()
    session_ideal = serializers.FloatField()
    session_max = serializers.FloatField()
    freq_min = serializers.IntegerField()
    freq_max = serializers.IntegerField()


class MuscleContributionSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField()
    name = serializers.CharField()
    reps = serializers.FloatField()


class MuscleVolumeSerializer(serializers.Serializer):
    group = serializers.CharField()
    weekly_reps = serializers.FloatField()
    frequency = serializers.IntegerField()
    status = serializers.CharField()
    per_session = SessionVolumeSerializer(many=True)
    target = MuscleTargetSerializer()
    contributions = MuscleContributionSerializer(many=True)


class VolumeWarningSerializer(serializers.Serializer):
    code = serializers.CharField()
    muscle = serializers.CharField()
    message = serializers.CharField()


class PlanVolumeSerializer(serializers.Serializer):
    sessions = SessionRefSerializer(many=True)
    muscles = serializers.DictField(child=MuscleVolumeSerializer())
    warnings = VolumeWarningSerializer(many=True)


class PreviewExerciseSerializer(serializers.Serializer):
    exercise_id = serializers.IntegerField(min_value=1)
    sets = serializers.IntegerField(min_value=0, max_value=20)
    reps_min = serializers.IntegerField(min_value=0, max_value=300)
    reps_max = serializers.IntegerField(min_value=0, max_value=300)

    def validate(self, attrs):
        if attrs['reps_max'] < attrs['reps_min']:
            raise serializers.ValidationError('reps_max must be >= reps_min.')
        return attrs


class PreviewSessionSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False, min_value=1)
    name = serializers.CharField(max_length=100)
    exercises = PreviewExerciseSerializer(many=True)


class VolumePreviewRequestSerializer(serializers.Serializer):
    sessions = PreviewSessionSerializer(many=True, max_length=14)
