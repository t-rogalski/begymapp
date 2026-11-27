from drf_spectacular.utils import extend_schema
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from fitness.models import (
    Exercise,
    TrainingPlan,
    Workout,
    WorkoutExercise,
)

from .serializers import (
    ExerciseSerializer,
    TrainingPlanSerializer,
    WorkoutExerciseSerializer,
    WorkoutSerializer,
)


@extend_schema(
    request=TrainingPlanSerializer,
    responses={201: TrainingPlanSerializer},
)
@extend_schema(
    methods=['GET'],
    responses={200: TrainingPlanSerializer(many=True)},
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def create_training_plan(request):
    if request.method == 'GET':
        plans = TrainingPlan.objects.filter(
            user=request.user,
        ).order_by('-created_at')
        return Response(TrainingPlanSerializer(plans, many=True).data)

    serializer = TrainingPlanSerializer(
        data=request.data,
        context={'request': request},
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    request=TrainingPlanSerializer,
    responses={200: TrainingPlanSerializer, 204: None},
)
@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def training_plan_detail(request, plan_id):
    plan = get_object_or_404(
        TrainingPlan,
        id=plan_id,
        user=request.user,
    )

    if request.method == 'GET':
        return Response(TrainingPlanSerializer(plan).data)

    if request.method == 'DELETE':
        plan.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = TrainingPlanSerializer(
        plan,
        data=request.data,
        partial=True,
        context={'request': request},
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_200_OK)


@extend_schema(
    methods=['GET'],
    operation_id='plan_workouts_list',
    responses={200: WorkoutSerializer(many=True)},
)
@extend_schema(
    methods=['POST'],
    operation_id='plan_workouts_create',
    request=WorkoutSerializer,
    responses={201: WorkoutSerializer},
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def plan_workouts(request, plan_id):
    plan = get_object_or_404(
        TrainingPlan,
        id=plan_id,
        user=request.user,
    )

    if request.method == 'GET':
        workouts = Workout.objects.filter(plan=plan).order_by('day_order')
        return Response(WorkoutSerializer(workouts, many=True).data)

    serializer = WorkoutSerializer(
        data=request.data,
        context={'plan': plan},
    )
    serializer.is_valid(raise_exception=True)
    serializer.save(plan=plan)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    methods=['GET'],
    operation_id='plan_workout_retrieve',
    responses={200: WorkoutSerializer},
)
@extend_schema(
    methods=['PATCH'],
    operation_id='plan_workout_update',
    request=WorkoutSerializer,
    responses={200: WorkoutSerializer},
)
@extend_schema(
    methods=['DELETE'],
    operation_id='plan_workout_delete',
    responses={204: None},
)
@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def plan_workout_detail(request, plan_id, workout_id):
    plan = get_object_or_404(
        TrainingPlan,
        id=plan_id,
        user=request.user,
    )
    workout = get_object_or_404(
        Workout,
        id=workout_id,
        plan=plan,
    )

    if request.method == 'GET':
        return Response(WorkoutSerializer(workout).data)

    if request.method == 'DELETE':
        workout.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = WorkoutSerializer(
        workout,
        data=request.data,
        partial=True,
        context={'plan': plan},
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_200_OK)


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
    workout = get_object_or_404(
        Workout,
        id=workout_id,
        plan=plan,
    )

    if request.method == 'GET':
        exercise_entries = WorkoutExercise.objects.filter(
            workout=workout,
        ).select_related('exercise').order_by('position')
        return Response(
            WorkoutExerciseSerializer(exercise_entries, many=True).data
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
    workout = get_object_or_404(
        Workout,
        id=workout_id,
        plan=plan,
    )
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
