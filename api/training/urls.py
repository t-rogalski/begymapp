from django.urls import path

from .views import (
    create_training_plan,
    plan_workout_detail,
    plan_workouts,
    training_plan_detail,
)
from .exercise_views import (
    workout_exercise_detail,
    workout_exercises,
)
from .volume.views import plan_volume
from .exercise_prescription_views import workout_exercise_week_prescriptions
from .progress_views import (
    activate_training_plan,
    active_plan_progress,
    finish_workout_session,
    start_workout_session,
)


urlpatterns = [
    path('active/', active_plan_progress, name='active_plan_progress'),
    path('', create_training_plan, name='create_training_plan'),
    path(
        '<int:plan_id>/activate/',
        activate_training_plan,
        name='activate_training_plan',
    ),
    path('<int:plan_id>/', training_plan_detail, name='training_plan_detail'),
    path('<int:plan_id>/volume/', plan_volume, name='plan_volume'),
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
    path(
        '<int:plan_id>/workouts/<int:workout_id>/exercises/'
        '<int:workout_exercise_id>/prescriptions/',
        workout_exercise_week_prescriptions,
        name='workout_exercise_week_prescriptions',
    ),
    path(
        '<int:plan_id>/workouts/<int:workout_id>/sessions/',
        start_workout_session,
        name='start_workout_session',
    ),
    path(
        '<int:plan_id>/workouts/<int:workout_id>/sessions/<int:session_id>/finish/',
        finish_workout_session,
        name='finish_workout_session',
    ),
]
