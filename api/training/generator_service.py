from django.utils import timezone

from fitness.models import Exercise

from .exercise_scoring import rank_exercises
from .slot_prescription import slot_prescription
from .split_templates import (
    REST,
    get_split_template,
    resolve_training_days,
    source_patterns,
)


def generate_plan(*, training_days, experience_level, user_form_data):
    days_per_week = resolve_training_days(training_days)
    template = get_split_template(days_per_week)
    candidates = _load_candidates(template['workouts'])
    week_days = _week_day_by_workout(template['recommended_schedule'])

    days = [
        {
            'day_number': day_number,
            'week_day': week_days.get(workout['day_name']),
            'name': workout['day_name'],
            'slots': [
                _generate_slot(slot, candidates, experience_level, user_form_data)
                for slot in workout['slots']
            ],
        }
        for day_number, workout in enumerate(template['workouts'], start=1)
    ]

    return {
        'name': f'Plan generatora {timezone.localtime():%d.%m.%Y %H:%M:%S}',
        'days_per_week': days_per_week,
        'experience_level': experience_level,
        'split_name': template['split_name'],
        'recommended_schedule': build_schedule(template['recommended_schedule']),
        'days': days,
    }


def build_schedule(recommended_schedule):
    return [
        {
            'day_of_week': day_of_week,
            'workout_name': None if entry == REST else entry,
            'is_rest': entry == REST,
        }
        for day_of_week, entry in enumerate(recommended_schedule, start=1)
    ]


def _week_day_by_workout(recommended_schedule):
    return {
        entry: day_of_week
        for day_of_week, entry in enumerate(recommended_schedule, start=1)
        if entry != REST
    }


def _load_candidates(workouts):
    """Group exercises by template slot pattern (one DB query)."""
    slot_patterns = {slot['pattern'] for workout in workouts for slot in workout['slots']}
    sources = {pattern: source_patterns(pattern) for pattern in slot_patterns}
    db_patterns = {db_pattern for group in sources.values() for db_pattern in group}

    by_db_pattern = {pattern: [] for pattern in db_patterns}
    exercises = Exercise.objects.filter(
        movement_pattern__in=db_patterns,
    ).prefetch_related('exercisemuscle_set__muscle').order_by('name')
    for exercise in exercises:
        by_db_pattern[exercise.movement_pattern].append(exercise)

    return {
        pattern: [exercise for db_pattern in group for exercise in by_db_pattern[db_pattern]]
        for pattern, group in sources.items()
    }


def _generate_slot(slot, candidates, experience_level, user_form_data):
    pattern = slot['pattern']
    recommendations = rank_exercises(
        candidates.get(pattern, []),
        slot['order'],
        user_form_data,
    )
    selected = recommendations[0] if recommendations else None
    return {
        'order': slot['order'],
        'movement_pattern': pattern,
        'selected_exercise': selected,
        'alternatives': recommendations[1:],
        'prescription': slot_prescription(
            slot['order'],
            pattern,
            selected,
            experience_level,
        ),
    }
