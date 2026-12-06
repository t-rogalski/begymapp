"""Per-goal prescription table for generated slots (Helms-style intensity split).

Hypertrophy: ~3/4 of a muscle's weekly reps in 6–12RM, ~1/4 in 1–6RM (the
"anchor" lift) or 12+RM (the last isolation of the week).
Strength: ~3/4 in 1–6RM on compounds, ~1/4 in 6+RM (accessories and the
last secondary compound of the week).

Values are for an intermediate lifter; beginners get the same table without
RIR. Volume is not forced to 40–70 reps/session: sets follow weekly frequency
of the slot's primary muscle (see FREQUENCY_SET_ADJUSTMENT).
"""
from typing import NamedTuple

from fitness.models import AppUser

HYPERTROPHY = AppUser.Goal.HYPERTROPHY
STRENGTH = AppUser.Goal.STRENGTH

# Slot roles.
MAIN = 'main'            # compound, slot order 1–2
SECONDARY = 'secondary'  # compound, slot order >= 3
ISOLATION = 'isolation'  # isolation_* and calves
CORE = 'core'

# Variants inside a role (decided by the weekly context).
ANCHOR = 'anchor'  # first weekly occurrence of a compound pattern (main first)
LIGHT = 'light'    # last occurrence of a repeated compound / isolation-only muscle
BASE = 'base'
TIMED = 'timed'    # core exercise prescribed in seconds


class Scheme(NamedTuple):
    sets: int
    reps_min: int
    reps_max: int
    rir: int
    rest_sec: int


RULES = {
    HYPERTROPHY: {
        (MAIN, ANCHOR): Scheme(3, 4, 6, 2, 180),
        (MAIN, BASE): Scheme(3, 6, 8, 2, 150),
        (SECONDARY, ANCHOR): Scheme(3, 4, 6, 2, 180),
        (SECONDARY, BASE): Scheme(3, 8, 10, 2, 120),
        (SECONDARY, LIGHT): Scheme(3, 8, 10, 2, 120),
        (ISOLATION, BASE): Scheme(3, 10, 12, 1, 90),
        (ISOLATION, LIGHT): Scheme(3, 12, 15, 1, 75),
        (CORE, BASE): Scheme(3, 10, 15, 1, 60),
        (CORE, TIMED): Scheme(3, 30, 45, 1, 60),
    },
    STRENGTH: {
        (MAIN, ANCHOR): Scheme(4, 3, 5, 2, 210),
        (MAIN, BASE): Scheme(4, 4, 6, 2, 180),
        (SECONDARY, ANCHOR): Scheme(3, 4, 6, 2, 180),
        (SECONDARY, BASE): Scheme(3, 4, 6, 2, 180),
        (SECONDARY, LIGHT): Scheme(3, 6, 8, 2, 150),
        # Accessories stay low-volume so compounds keep ~3/4 of the reps.
        (ISOLATION, BASE): Scheme(2, 6, 8, 1, 90),
        (ISOLATION, LIGHT): Scheme(2, 6, 8, 1, 90),
        (CORE, BASE): Scheme(3, 8, 12, 1, 60),
        (CORE, TIMED): Scheme(3, 30, 45, 1, 60),
    },
}

# Weekly frequency of the slot's primary muscle -> set delta.
MIN_SETS = 2


def frequency_set_adjustment(frequency):
    if frequency <= 1:
        return 1
    if frequency >= 3:
        return -1
    return 0


# Squat / hinge patterns carry a high systemic cost: leave one more rep.
HIGH_FATIGUE_RIR_BONUS = 1


def resolve_goal(goals):
    """Strength only when chosen without hypertrophy; hypertrophy otherwise."""
    goals = set(goals or ())
    if STRENGTH in goals and HYPERTROPHY not in goals:
        return STRENGTH
    return HYPERTROPHY


def rule(goal, role, variant):
    return RULES[goal][(role, variant)]
