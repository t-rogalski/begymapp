from fitness.models import AppUser, Exercise

from .split_templates import CALVES

# (reps_min, reps_max, rest_sec)
HEAVY_COMPOUND = (6, 8, 240)
COMPOUND = (8, 10, 180)
ISOLATION = (10, 15, 90)
CORE_REPS = (8, 10, 120)
CORE_TIMED = (30, 30, 120)


def is_isolation_pattern(pattern):
    return pattern == CALVES or pattern.startswith('isolation_')


def _rep_scheme(position, pattern, selected_exercise):
    if pattern == Exercise.MovementPattern.CORE:
        exercise = selected_exercise['exercise'] if selected_exercise else None
        if exercise and exercise.loading_scheme == Exercise.LoadingScheme.TIME:
            return CORE_TIMED
        return CORE_REPS
    if is_isolation_pattern(pattern):
        return ISOLATION
    return HEAVY_COMPOUND if position <= 2 else COMPOUND


def slot_prescription(position, pattern, selected_exercise, experience_level):
    """Sets / reps / rest for a generated slot.

    Compound lifts in slots 1–2 go heavy, later compounds moderate;
    isolation and calf work uses higher reps with short rest; core depends
    on whether the selected exercise is timed.
    """
    reps_min, reps_max, rest_sec = _rep_scheme(position, pattern, selected_exercise)
    return {
        'sets': 3,
        'reps_min': reps_min,
        'reps_max': reps_max,
        'rir': (
            None
            if experience_level == AppUser.ExperienceLevel.BEGINNER
            else 2
        ),
        'rest_sec': rest_sec,
    }
