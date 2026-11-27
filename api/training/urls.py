from django.urls import path

from .views import (
    create_training_plan,
    plan_workout_detail,
    plan_workouts,
    training_plan_detail,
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
]
