from fitness.models import AppUser, Exercise

from .split_templates import CORE, CORE_TIMED


def is_timed(selected_exercise):
    exercise = selected_exercise['exercise'] if selected_exercise else None
    return bool(exercise and exercise.loading_scheme == Exercise.LoadingScheme.TIME)


def build_prescription(scheme, experience_level):
    return {
        'sets': scheme.sets,
        'reps_min': scheme.reps_min,
        'reps_max': scheme.reps_max,
        'rir': None if experience_level == AppUser.ExperienceLevel.BEGINNER else scheme.rir,
        'rest_sec': scheme.rest_sec,
    }


def slot_prescriptions(slot, goal, selected_exercise, experience_level):
    """Prescription for a generated slot plus core variants.

    Values come straight from the template slot. Returns (prescription,
    rep_prescription, time_prescription); the two variants are only filled
    for core slots, so the client can switch between rep-based and timed
    exercises.
    """
    reps = build_prescription(slot['schemes'][goal], experience_level)
    if slot['pattern'] != CORE:
        return reps, None, None
    timed = build_prescription(CORE_TIMED[goal], experience_level)
    return (timed if is_timed(selected_exercise) else reps), reps, timed
