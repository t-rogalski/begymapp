from drf_spectacular.utils import extend_schema
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from fitness.models import Exercise, TrainingPlan, Workout, WorkoutExercise

from .exercise_serializers import ExerciseSerializer, WorkoutExerciseSerializer


@extend_schema(
    methods=['GET'],
    operation_id='exercise_list',
    responses={200: ExerciseSerializer(many=True)},
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def exercise_list(request):
    exercises = Exercise.objects.prefetch_related(
        'exercisemuscle_set__muscle',
    ).order_by('name')
    return Response(ExerciseSerializer(exercises, many=True).data)


@extend_schema(
    methods=['GET'],
    operation_id='exercise_retrieve',
    responses={200: ExerciseSerializer},
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def exercise_detail(request, exercise_id):
    exercise = get_object_or_404(
        Exercise.objects.prefetch_related('exercisemuscle_set__muscle'),
        id=exercise_id,
    )
    return Response(ExerciseSerializer(exercise).data)


@extend_schema(
    methods=['GET'],
    operation_id='workout_exercise_list',
    responses={200: WorkoutExerciseSerializer(many=True)},
)
@extend_schema(
    methods=['POST'],
    operation_id='workout_exercise_create',
    request=WorkoutExerciseSerializer,
    responses={201: WorkoutExerciseSerializer},
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def workout_exercises(request, plan_id, workout_id):
    plan = get_object_or_404(
        TrainingPlan,
        id=plan_id,
        user=request.user,
    )
    workout = get_object_or_404(Workout, id=workout_id, plan=plan)

    if request.method == 'GET':
        week_number = request.query_params.get('week')
        if week_number is not None:
            week_number = serializers.IntegerField(min_value=1).run_validation(
                week_number,
            )
            if (
                plan.mesocycle_weeks is not None
                and week_number > plan.mesocycle_weeks
            ):
                raise serializers.ValidationError(
                    'Tydzień przekracza długość mezocyklu.',
                )
        exercise_entries = (
            WorkoutExercise.objects.filter(workout=workout)
            .select_related('exercise', 'workout__plan')
            .prefetch_related('weekly_prescriptions')
            .order_by('position')
        )
        return Response(
            WorkoutExerciseSerializer(
                exercise_entries,
                many=True,
                context={'week_number': week_number},
            ).data
        )

    serializer = WorkoutExerciseSerializer(
        data=request.data,
        context={'workout': workout},
    )
    serializer.is_valid(raise_exception=True)
    serializer.save(workout=workout)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    methods=['PATCH'],
    operation_id='workout_exercise_update',
    request=WorkoutExerciseSerializer,
    responses={200: WorkoutExerciseSerializer},
)
@extend_schema(
    methods=['DELETE'],
    operation_id='workout_exercise_delete',
    responses={204: None},
)
@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def workout_exercise_detail(
    request,
    plan_id,
    workout_id,
    workout_exercise_id,
):
    plan = get_object_or_404(
        TrainingPlan,
        id=plan_id,
        user=request.user,
    )
    workout = get_object_or_404(Workout, id=workout_id, plan=plan)
    workout_exercise = get_object_or_404(
        WorkoutExercise,
        id=workout_exercise_id,
        workout=workout,
    )

    if request.method == 'DELETE':
        workout_exercise.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = WorkoutExerciseSerializer(
        workout_exercise,
        data=request.data,
        partial=True,
        context={'workout': workout},
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_200_OK)


