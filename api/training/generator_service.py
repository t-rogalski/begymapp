from django.utils import timezone

from fitness.models import Exercise

from .exercise_scoring import rank_exercises
from .slot_preferences import favour_muscle
from .slot_prescription import slot_prescriptions
from .split_templates import (
    ACCESSORY,
    HYPERTROPHY,
    PRIMARY,
    REST,
    SECONDARY,
    STRENGTH,
    get_split_template,
    resolve_training_days,
    source_patterns,
)

# Where to look when the slot's own role has too few exercises.
FALLBACK_ROLES = {
    PRIMARY: (SECONDARY,),
    SECONDARY: (PRIMARY,),
    ACCESSORY: (),
}
MIN_POOL = 3


def generate_plan(*, training_days, experience_level, user_form_data):
    days_per_week = resolve_training_days(training_days)
    template = get_split_template(days_per_week)
    candidates = _load_candidates(template['workouts'])
    week_days = _week_day_by_workout(template['recommended_schedule'])
    goal = resolve_goal(user_form_data.get('goals'))
    used_in_plan = set()

    days = [
        {
            'day_number': day_number,
            'week_day': week_days.get(workout['day_name']),
            'name': workout['day_name'],
            'slots': _generate_slots(
                workout['slots'], candidates, used_in_plan,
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


def _generate_slots(slots, candidates, used_in_plan, *, goal, experience_level,
                    training_days):
    """Generate a workout's slots without repeating an exercise in the plan.

    Selected exercises are added to `used_in_plan`, shared by all workouts.
    """
    used_today = set()
    generated = []
    for slot in slots:
        generated.append(_generate_slot(
            slot, candidates, used_today, used_in_plan, goal=goal,
            experience_level=experience_level, training_days=training_days,
        ))
        if generated[-1]['selected_exercise']:
            exercise_id = generated[-1]['selected_exercise']['exercise'].id
            used_today.add(exercise_id)
            used_in_plan.add(exercise_id)
    return generated


def _rank_for_slot(slot, candidates, exclude, goal):
    """Pick from exercises of the slot's role; adjacent roles only fill gaps.

    A slot with `prefer` picks among exercises loading that muscle the most.
    """
    role, prefer = slot['role'], slot.get('prefer')
    preferred, fallback = role_pools(candidates.get(slot['pattern'], []), role, exclude)
    if prefer:
        preferred, fallback = favour_muscle(preferred, fallback, prefer)
    ranked = rank_exercises(preferred, goal=goal, role=role, prefer=prefer, limit=MIN_POOL)
    if len(ranked) < MIN_POOL:
        ranked += rank_exercises(
            fallback, goal=goal, role=role, prefer=prefer, limit=MIN_POOL - len(ranked),
        )
    return ranked


def _generate_slot(slot, candidates, used_today, used_in_plan, *, goal, experience_level,
                   training_days):
    pattern = slot['pattern']
    # Repeat an exercise from another day only when the pattern has no unused one.
    recommendations = (
        _rank_for_slot(slot, candidates, used_in_plan, goal)
        or _rank_for_slot(slot, candidates, used_today, goal)
    )
    selected = recommendations[0] if recommendations else None
    prescription, rep_prescription, time_prescription = slot_prescriptions(
        slot, goal, selected, experience_level, training_days,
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


def role_pools(exercises, role, exclude=()):
    """Return (preferred, fallback) exercise lists for a slot.

    `preferred` holds exercises whose role matches the slot. `fallback`
    holds the adjacent role (primary <-> secondary), used only to fill
    the alternatives (or the pick, when `preferred` is empty). If both
    are empty, any remaining exercise of the pattern is used.
    """
    available = [exercise for exercise in exercises if exercise.id not in exclude]
    preferred = [exercise for exercise in available if exercise.exercise_role == role]
    fallback_roles = FALLBACK_ROLES.get(role, ())
    fallback = [
        exercise for exercise in available if exercise.exercise_role in fallback_roles
    ]
    if not preferred and not fallback:
        fallback = available
    return preferred, fallback
