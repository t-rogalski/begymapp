from django.utils import timezone

from .exercise_pools import find_pools, load_candidates, protect_injured_joints
from .exercise_scoring import rank_exercises
from .injuries import injured_joints
from .scoring_context import ScoringContext
from .slot_preferences import favour_muscle
from .slot_prescription import slot_prescriptions
from .split_templates import (
    HYPERTROPHY,
    REST,
    STRENGTH,
    get_split_template,
    resolve_training_days,
    slots_for_goal,
)

MIN_POOL = 3


def generate_plan(*, training_days, experience_level, user_form_data):
    """Build a plan from `user_form_data`: goals, available_equipment, injuries.

    Without the `available_equipment` key every exercise may be used. The API
    requires at least one item; bodyweight and band exercises are always added.
    """
    days_per_week = resolve_training_days(training_days)
    template = get_split_template(days_per_week)
    candidates = load_candidates(
        template['workouts'], user_form_data.get('available_equipment'),
    )
    week_days = _week_day_by_workout(template['recommended_schedule'])
    goal = resolve_goal(user_form_data.get('goals'))
    context = ScoringContext(
        injured_joints=injured_joints(user_form_data.get('injuries') or ()),
    )

    days = [
        {
            'day_number': day_number,
            'week_day': week_days.get(workout['day_name']),
            'name': workout['day_name'],
            'slots': _generate_slots(
                slots_for_goal(workout, goal), candidates, context,
                goal=goal, experience_level=experience_level,
                training_days=days_per_week,
            ),
        }
        for day_number, workout in enumerate(template['workouts'], start=1)
    ]

    return {
        'name': f'Plan generatora {timezone.localtime():%d.%m.%Y %H:%M:%S}',
        'days_per_week': days_per_week,
        'experience_level': experience_level,
        'goal': goal,
        'split_name': template['split_name'],
        'recommended_schedule': build_schedule(template['recommended_schedule']),
        'days': days,
    }


def resolve_goal(goals):
    """Strength only when chosen without hypertrophy; hypertrophy otherwise."""
    goals = set(goals or ())
    if STRENGTH in goals and HYPERTROPHY not in goals:
        return STRENGTH
    return HYPERTROPHY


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


def _generate_slots(slots, candidates, context, *, goal, experience_level,
                    training_days):
    """Generate a workout's slots without repeating an exercise in the plan.

    Selected exercises are added to `context`, shared by all workouts.
    """
    context.start_session()
    generated = []
    for order, slot in enumerate(slots, start=1):
        generated.append(_generate_slot(
            slot, order, candidates, context, goal=goal,
            experience_level=experience_level, training_days=training_days,
        ))
        if generated[-1]['selected_exercise']:
            context.add(generated[-1]['selected_exercise']['exercise'])
    return generated


def _rank_for_slot(slot, candidates, goal, context):
    """Pick from exercises of the slot's role; other roles only fill gaps.

    A slot with `prefer` picks among exercises loading that muscle the most.
    """
    role, prefer = slot['role'], slot.get('prefer')
    preferred, fallback, protective = protect_injured_joints(
        slot, *find_pools(slot, candidates, context), context.injured_joints,
    )
    if prefer:
        preferred, fallback = favour_muscle(preferred, fallback, prefer)
    scoring = {
        'goal': goal, 'role': role, 'prefer': prefer, 'context': context,
        'protective': protective,
    }
    ranked = rank_exercises(preferred, **scoring, limit=MIN_POOL)
    if len(ranked) < MIN_POOL:
        ranked += rank_exercises(fallback, **scoring, limit=MIN_POOL - len(ranked))
    return ranked


def _generate_slot(slot, order, candidates, context, *, goal, experience_level,
                   training_days):
    pattern = slot['pattern']
    recommendations = _rank_for_slot(slot, candidates, goal, context)
    selected = recommendations[0] if recommendations else None
    prescription, rep_prescription, time_prescription = slot_prescriptions(
        slot, goal, selected, experience_level, training_days,
    )
    return {
        'order': order,
        'movement_pattern': pattern,
        'role': slot['role'],
        'selected_exercise': selected,
        'alternatives': recommendations[1:],
        'prescription': prescription,
        'rep_prescription': rep_prescription,
        'time_prescription': time_prescription,
    }
