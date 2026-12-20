"""Building blocks of the templates: patterns, slot roles, P / S / A helpers."""
from typing import NamedTuple

from fitness.models import AppUser

HYPERTROPHY = AppUser.Goal.HYPERTROPHY
STRENGTH = AppUser.Goal.STRENGTH

REST = 'Rest'
DEFAULT_TRAINING_DAYS = 3

SQUAT = 'squat'
HINGE = 'hinge'
H_PUSH = 'horizontal_push'
H_PULL = 'horizontal_pull'
V_PUSH = 'vertical_push'
V_PULL = 'vertical_pull'
QUADS = 'isolation_quads'
HAMS = 'isolation_hamstrings'
CHEST = 'isolation_chest'
BACK = 'isolation_back'
LATERAL = 'isolation_lateral_delt'
REAR_DELT = 'isolation_rear_delt'
BICEPS = 'isolation_biceps'
TRICEPS = 'isolation_triceps'
CALVES = 'calves'
CORE = 'core'

# Template slot patterns that are not 1:1 with Exercise.movement_pattern.
SLOT_PATTERN_SOURCES = {
    CALVES: ('isolation_calves',),
    BACK: ('isolation_lats', 'isolation_rear_delt'),
}

PRIMARY = 'primary'      # heavy multi-joint lift that leads the session
SECONDARY = 'secondary'  # supporting multi-joint lift (or a lighter day)
ACCESSORY = 'accessory'  # isolation or core work
SLOT_ROLES = (PRIMARY, SECONDARY, ACCESSORY)


class Scheme(NamedTuple):
    sets: int
    reps_min: int
    reps_max: int
    rir: int
    rest_sec: int


# Core slots switch to this when a timed exercise (e.g. plank) is picked;
# reps_min / reps_max are seconds.
CORE_TIMED = {
    HYPERTROPHY: Scheme(3, 30, 45, 1, 60),
    STRENGTH: Scheme(2, 30, 45, 1, 60),
}


def _slot(role, pattern, h, s, prefer=None):
    """`prefer`: muscle whose strongest exercises the slot picks first.

    `s=None`: the slot is left out of strength plans (see slots_for_goal).
    """
    slot = {
        'pattern': pattern,
        'role': role,
        'schemes': {HYPERTROPHY: Scheme(*h), STRENGTH: Scheme(*s) if s else None},
    }
    if prefer:
        slot['prefer'] = prefer
    return slot


def P(pattern, *, h, s, prefer=None):  # noqa: N802 - short names keep templates readable
    return _slot(PRIMARY, pattern, h, s, prefer)


def S(pattern, *, h, s, prefer=None):  # noqa: N802
    return _slot(SECONDARY, pattern, h, s, prefer)


def A(pattern, *, h, s, prefer=None):  # noqa: N802
    return _slot(ACCESSORY, pattern, h, s, prefer)


def slots_for_goal(workout, goal):
    """The workout's slots used by `goal` (slots without a scheme are skipped)."""
    return [slot for slot in workout['slots'] if slot['schemes'][goal]]


def _workout(day_name, *slots):
    return {
        'day_name': day_name,
        'slots': [{'order': order, **slot} for order, slot in enumerate(slots, start=1)],
    }
