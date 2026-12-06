"""ORM -> calculator input. All queries are batched (no N+1)."""
from django.db.models import Prefetch

from fitness.models import Exercise, Muscle, Workout, WorkoutExercise

from .results import SessionInput, SlotInput

MUSCLE_GROUP_ORDER = [group for group, _ in Muscle.MuscleGroup.choices]


def load_muscle_groups():
    """Ordered {muscle: group}, grouped by MuscleGroup order."""
    muscles = Muscle.objects.order_by('id').values_list('name', 'muscle_group')
    order = {group: index for index, group in enumerate(MUSCLE_GROUP_ORDER)}
    return dict(sorted(muscles, key=lambda item: order.get(item[1], len(order))))


def load_plan_sessions(plan):
    """One session per workout (each workout is done once a week)."""
    workouts = Workout.objects.filter(plan=plan).order_by('day_order', 'id').prefetch_related(
        Prefetch(
            'workoutexercise_set',
            queryset=WorkoutExercise.objects.select_related('exercise')
            .prefetch_related('exercise__muscle_weights__muscle')
            .order_by('position'),
        ),
    )
    return [
        SessionInput(
            id=workout.id,
            name=workout.name,
            slots=tuple(
                _slot(item.exercise, item.target_sets, item.rep_min, item.rep_max)
                for item in workout.workoutexercise_set.all()
            ),
        )
        for workout in workouts
    ]


def build_preview_sessions(sessions_data):
    """Unsaved plan (validated preview payload) -> SessionInput list."""
    exercise_ids = {
        item['exercise_id']
        for session in sessions_data
        for item in session['exercises']
    }
    exercises = Exercise.objects.prefetch_related('muscle_weights__muscle').in_bulk(exercise_ids)
    return [
        SessionInput(
            id=session.get('id') or index,
            name=session['name'],
            slots=tuple(
                _slot(exercises[item['exercise_id']], item['sets'], item['reps_min'], item['reps_max'])
                for item in session['exercises']
                if item['exercise_id'] in exercises
            ),
        )
        for index, session in enumerate(sessions_data, start=1)
    ]


def _slot(exercise, sets, reps_min, reps_max):
    return SlotInput(
        exercise_id=exercise.id,
        exercise_name=exercise.name,
        sets=sets,
        reps_min=reps_min,
        reps_max=reps_max,
        loading_scheme=exercise.loading_scheme,
        muscle_weights={
            link.muscle.name: float(link.weight)
            for link in exercise.muscle_weights.all()
        },
    )
