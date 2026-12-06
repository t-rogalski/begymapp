from django.utils import timezone

from fitness.models import Exercise

from .exercise_scoring import rank_exercises
from .prescription_rules import STRENGTH, resolve_goal
from .set_balancer import balance_weekly_sets
from .slot_candidates import MIN_POOL, role_pools
from .slot_prescription import slot_prescriptions
from .split_templates import (
    REST,
    get_split_template,
    resolve_training_days,
    source_patterns,
)
from .week_context import build_week_context


def generate_plan(*, training_days, experience_level, user_form_data):
    days_per_week = resolve_training_days(training_days)
    template = get_split_template(days_per_week)
    candidates = _load_candidates(template['workouts'])
    week_days = _week_day_by_workout(template['recommended_schedule'])
    week_context = build_week_context(template)
    goal = resolve_goal(user_form_data.get('goals'))

    days = [
        {
            'day_number': day_number,
            'week_day': week_days.get(workout['day_name']),
            'name': workout['day_name'],
            'slots': _generate_slots(
                workout['slots'], candidates, user_form_data,
                contexts={
                    slot['order']: week_context[(day_number - 1, slot['order'])]
                    for slot in workout['slots']
                },
                goal=goal, experience_level=experience_level,
            ),
        }
        for day_number, workout in enumerate(template['workouts'], start=1)
    ]
    balance_weekly_sets(days, grow_accessories=goal != STRENGTH)

    return {
        'name': f'Plan generatora {timezone.localtime():%d.%m.%Y %H:%M:%S}',
        'days_per_week': days_per_week,
        'experience_level': experience_level,
        'goal': goal,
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
    ).prefetch_related('muscle_weights__muscle').order_by('name')
    for exercise in exercises:
        by_db_pattern[exercise.movement_pattern].append(exercise)

    return {
        pattern: [exercise for db_pattern in group for exercise in by_db_pattern[db_pattern]]
        for pattern, group in sources.items()
    }


def _generate_slots(slots, candidates, user_form_data, *, contexts, goal, experience_level):
    """Generate a workout's slots without repeating an exercise in it."""
    used = set()
    generated = []
    for slot in slots:
        generated.append(_generate_slot(
            slot, candidates, user_form_data, used,
            context=contexts[slot['order']], goal=goal,
            experience_level=experience_level,
        ))
        if generated[-1]['selected_exercise']:
            used.add(generated[-1]['selected_exercise']['exercise'].id)
    return generated


def _rank_for_slot(slot, candidates, user_form_data, used):
    """Pick from exercises of the slot's role; adjacent roles only fill gaps."""
    preferred, fallback = role_pools(candidates.get(slot['pattern'], []), slot['role'], used)
    ranked = rank_exercises(preferred, slot['order'], user_form_data)
    if len(ranked) < MIN_POOL:
        ranked += rank_exercises(
            fallback, slot['order'], user_form_data, limit=MIN_POOL - len(ranked),
        )
    return ranked


def _generate_slot(slot, candidates, user_form_data, used, *, context, goal, experience_level):
    pattern = slot['pattern']
    recommendations = _rank_for_slot(slot, candidates, user_form_data, used)
    selected = recommendations[0] if recommendations else None
    prescription, rep_prescription, time_prescription = slot_prescriptions(
        context, goal, selected, experience_level,
    )
    return {
        'order': slot['order'],
        'movement_pattern': pattern,
        'role': slot['role'],
        'selected_exercise': selected,
        'alternatives': recommendations[1:],
        'prescription': prescription,
        'rep_prescription': rep_prescription,
        'time_prescription': time_prescription,
    }
