from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from fitness.models import (
    TrainingPlan,
    WorkoutExercise,
    WorkoutExerciseWeekPrescription,
)

from .exercise_prescription_serializers import (
    WorkoutExerciseWeekPrescriptionSerializer,
)


@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def workout_exercise_week_prescriptions(
    request,
    plan_id,
    workout_id,
    workout_exercise_id,
):
    plan = get_object_or_404(
        TrainingPlan,
        pk=plan_id,
        user=request.user,
    )
    if not plan.is_generated:
        raise PermissionDenied(
            'Tygodniowa progresja jest dostępna tylko dla planów z generatora.',
        )
    workout_exercise = get_object_or_404(
        WorkoutExercise,
        pk=workout_exercise_id,
        workout_id=workout_id,
        workout__plan=plan,
    )
    prescriptions = WorkoutExerciseWeekPrescription.objects.filter(
        workout_exercise=workout_exercise,
    ).order_by('week_number')
    if request.method == 'GET':
        return Response(
            WorkoutExerciseWeekPrescriptionSerializer(
                prescriptions,
                many=True,
            ).data
        )

    if plan.mesocycle_weeks is None:
        raise serializers.ValidationError(
            'Plan musi mieć określoną długość mezocyklu.',
        )
    serializer = WorkoutExerciseWeekPrescriptionSerializer(
        data=request.data,
        many=True,
        context={
            'experience_level': plan.experience_level,
            'rir_only': workout_exercise.exercise.rir_only,
        },
    )
    serializer.is_valid(raise_exception=True)
    weeks = [item['week_number'] for item in serializer.validated_data]
    if len(weeks) != len(set(weeks)):
        raise serializers.ValidationError(
            'Nie można dodać kilku przepisów dla tego samego tygodnia.',
        )
    if any(week > plan.mesocycle_weeks for week in weeks):
        raise serializers.ValidationError(
            'Tydzień przepisu przekracza długość mezocyklu.',
        )

    with transaction.atomic():
        prescriptions.delete()
        WorkoutExerciseWeekPrescription.objects.bulk_create([
            WorkoutExerciseWeekPrescription(
                workout_exercise=workout_exercise,
                **item,
            )
            for item in serializer.validated_data
        ])
    return Response(
        WorkoutExerciseWeekPrescriptionSerializer(
            workout_exercise.weekly_prescriptions.order_by('week_number'),
            many=True,
        ).data
    )
