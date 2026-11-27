from django.urls import path

from .views import (
    create_training_plan,
    plan_workout_detail,
    plan_workouts,
    training_plan_detail,
    workout_exercise_detail,
    workout_exercises,
)


urlpatterns = [
    path('', create_training_plan, name='create_training_plan'),
    path('<int:plan_id>/', training_plan_detail, name='training_plan_detail'),
    path(
        '<int:plan_id>/workouts/',
        plan_workouts,
        name='plan_workouts',
    ),
    path(
        '<int:plan_id>/workouts/<int:workout_id>/',
        plan_workout_detail,
        name='plan_workout_detail',
    ),
    path(
        '<int:plan_id>/workouts/<int:workout_id>/exercises/',
        workout_exercises,
        name='workout_exercises',
    ),
    path(
        '<int:plan_id>/workouts/<int:workout_id>/exercises/<int:workout_exercise_id>/',
        workout_exercise_detail,
        name='workout_exercise_detail',
    ),
]
