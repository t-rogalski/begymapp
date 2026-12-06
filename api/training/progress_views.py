from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from fitness.models import TrainingPlan, Workout, WorkoutLog

from .progress_serializers import (
    ActivePlanProgressSerializer,
    WorkoutSessionSerializer,
)
from .progress_services import (
    activate_plan,
    completed_session_count,
    current_plan_week,
    finish_workout,
    is_plan_complete,
    next_workout,
    start_workout,
)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def active_plan_progress(request):
    plan = TrainingPlan.objects.filter(
        user=request.user,
        is_active=True,
    ).first()
    if plan is None:
        # Explicit "no active plan"; an empty Response(None) has no
        # Content-Type, which clients could not decode reliably.
        return Response(status=status.HTTP_204_NO_CONTENT)

    completed_count = completed_session_count(plan)
    upcoming_workout = next_workout(plan, completed_count)
    data = {
        'plan_id': plan.id,
        'plan_name': plan.name,
        'current_week': current_plan_week(plan, completed_count),
        'mesocycle_weeks': plan.mesocycle_weeks if plan.is_generated else None,
        'is_complete': is_plan_complete(plan, completed_count),
        'next_workout_id': upcoming_workout.id if upcoming_workout else None,
        'next_workout_name': upcoming_workout.name if upcoming_workout else None,
    }
    return Response(ActivePlanProgressSerializer(data).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def activate_training_plan(request, plan_id):
    plan = get_object_or_404(
        TrainingPlan,
        pk=plan_id,
        user=request.user,
    )
    activate_plan(plan)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_workout_session(request, plan_id, workout_id):
    plan = get_object_or_404(
        TrainingPlan,
        pk=plan_id,
        user=request.user,
    )
    workout = get_object_or_404(Workout, pk=workout_id, plan=plan)
    workout_log = start_workout(plan, workout)
    return Response(
        WorkoutSessionSerializer({
            'session_id': workout_log.id,
            'week_number': workout_log.plan_week,
        }).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def finish_workout_session(request, plan_id, workout_id, session_id):
    workout_log = get_object_or_404(
        WorkoutLog.objects.select_related('workout__plan'),
        pk=session_id,
        user=request.user,
        workout_id=workout_id,
        workout__plan_id=plan_id,
        workout__plan__user=request.user,
    )
    workout_log = finish_workout(workout_log)
    plan = workout_log.workout.plan
    completed_count = completed_session_count(plan)
    return Response({
        'current_week': current_plan_week(plan, completed_count),
        'is_complete': is_plan_complete(plan, completed_count),
    })
