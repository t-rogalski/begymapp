from rest_framework import serializers


class ActivePlanProgressSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField()
    plan_name = serializers.CharField()
    current_week = serializers.IntegerField()
    mesocycle_weeks = serializers.IntegerField(allow_null=True)
    is_complete = serializers.BooleanField()
    next_workout_id = serializers.IntegerField(allow_null=True)
    next_workout_name = serializers.CharField(allow_null=True)


class WorkoutSessionSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    week_number = serializers.IntegerField()


