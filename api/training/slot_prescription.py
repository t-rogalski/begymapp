from fitness.models import AppUser, Exercise

from .prescription_rules import (
    CORE, HIGH_FATIGUE_RIR_BONUS, MIN_SETS, TIMED, frequency_set_adjustment, rule,
)


def is_timed(selected_exercise):
    exercise = selected_exercise['exercise'] if selected_exercise else None
    return bool(exercise and exercise.loading_scheme == Exercise.LoadingScheme.TIME)


def build_prescription(scheme, context, experience_level):
    rir = scheme.rir + (HIGH_FATIGUE_RIR_BONUS if context.high_fatigue else 0)
    return {
        'sets': max(MIN_SETS, scheme.sets + frequency_set_adjustment(context.frequency)),
        'reps_min': scheme.reps_min,
        'reps_max': scheme.reps_max,
        'rir': None if experience_level == AppUser.ExperienceLevel.BEGINNER else rir,
        'rest_sec': scheme.rest_sec,
    }


def slot_prescriptions(context, goal, selected_exercise, experience_level):
    """Prescription for a generated slot plus core variants.

    Returns (prescription, rep_prescription, time_prescription). The two
    variants are only filled for core slots, so the client can switch between
    rep-based and timed exercises without recomputing rules.
    """
    reps = build_prescription(rule(goal, context.role, context.variant),
                              context, experience_level)
    if context.role != CORE:
        return reps, None, None
    timed = build_prescription(rule(goal, CORE, TIMED), context, experience_level)
    return (timed if is_timed(selected_exercise) else reps), reps, timed
