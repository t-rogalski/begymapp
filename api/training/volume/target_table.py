"""Weekly volume targets per goal, in fractional sets.

A set counts 1.0 for the prime mover and 0.5 for a synergist/stabiliser.
Hypertrophy base values: weekly min ~ MEV (status turns OK), max ~ top of
MAV (beyond it status is HIGH).

Scaling (minimum and ideal only; the weekly ceiling never moves):
- strength: x STRENGTH_MIN_RATIO (less volume, more intensity),
- 2 training days: x TWO_DAY_MIN_RATIO (2x FBW cannot fit 10-20 sets
  per muscle without overloading a session); both stack for strength.
Per-session cap: ceil(weekly max x SESSION_CAP_RATIO[goal]).
Full-body splits (2-3 days) have no calf slot, so calves are optional there.
"""
import math
from functools import lru_cache

from fitness.models import AppUser

HYPERTROPHY = AppUser.Goal.HYPERTROPHY
STRENGTH = AppUser.Goal.STRENGTH
DEFAULT_GOAL = HYPERTROPHY
GOALS = (HYPERTROPHY, STRENGTH)

STRENGTH_MIN_RATIO = 0.7
TWO_DAY_MIN_RATIO = 0.65
LOW_FREQUENCY_DAYS = 2
SESSION_CAP_RATIO = {HYPERTROPHY: 0.5, STRENGTH: 0.4}

DIRECT_SESSION = (3, 6)  # session (min, ideal) before scaling
DIRECT_FREQ = (2, 3)
INDIRECT_SESSION = (0, 3)
INDIRECT_FREQ = (0, 3)
BACK_FREQ = (2, 6)  # every lower-body day loads the back too


def _base(weekly, session=DIRECT_SESSION, freq=DIRECT_FREQ):
    return {'weekly': weekly, 'session': session, 'freq': freq}


LARGE = _base((10, 15, 20))
ARMS = _base((8, 12, 16))
INDIRECT = _base((0, 6, 14), INDIRECT_SESSION, INDIRECT_FREQ)

BASE_MUSCLES = {
    'chest': LARGE,
    'quads': LARGE,
    'hamstrings': LARGE,
    'glutes': LARGE,
    # Lats + upper back (retractors) + lower back (erectors) in one muscle:
    # ~15 sets of pulling plus ~5 indirect sets from squats and hinges
    # (RP: back MAV up to ~22, MRV ~25). Trained on nearly every day.
    'back': _base((10, 16, 24), freq=BACK_FREQ),
    'biceps': ARMS,
    'triceps': ARMS,
    'lateral_delt': ARMS,
    # RP: MEV 4, MAV 4-12. Rows (0.5 each) cover most of it, so a single
    # session with enough rear-delt work is enough.
    'rear_delt': _base((4, 8, 12), freq=(1, 3)),
    'calves': _base((6, 10, 16)),
    # RP: MEV 0-4, MAV 4-12. Abs work as stabilisers in heavy compounds,
    # so no direct work is required (never "low").
    'abs': _base((0, 6, 12), (0, 3), (0, 3)),
    # Synergists / stabilisers: never "low", only capped.
    'front_delt': INDIRECT,
    'traps': INDIRECT,
    'forearms': INDIRECT,
    'adductors': INDIRECT,
}

# Muscles with no minimum (never "low") for these weekly training days.
OPTIONAL_BY_DAYS = {'calves': (2, 3)}


def is_low_frequency(training_days):
    return training_days == LOW_FREQUENCY_DAYS


def min_ratio(goal, training_days=None):
    ratio = STRENGTH_MIN_RATIO if goal == STRENGTH else 1.0
    if is_low_frequency(training_days):
        ratio *= TWO_DAY_MIN_RATIO
    return ratio


def _round(value):
    return int(value + 0.5)


def optional_muscles(training_days):
    return frozenset(
        muscle for muscle, days in OPTIONAL_BY_DAYS.items() if training_days in days
    )


def _optional(config):
    _, w_ideal, w_max = config['weekly']
    return {'weekly': (0, w_ideal, w_max), 'session': (0, config['session'][1]),
            'freq': (0, config['freq'][1])}


def scale(config, goal, training_days=None):
    """Base (hypertrophy) config -> {'weekly', 'session', 'freq'} for a goal."""
    ratio = min_ratio(goal, training_days)
    w_min, w_ideal, w_max = config['weekly']
    s_min, s_ideal = config['session']
    cap = math.ceil(w_max * SESSION_CAP_RATIO[goal])
    return {
        'weekly': (_round(w_min * ratio), _round(w_ideal * ratio), w_max),
        'session': (min(_round(s_min * ratio), cap), min(_round(s_ideal * ratio), cap), cap),
        'freq': config['freq'],
    }


def relevant_days(training_days):
    """Only these day counts change targets; anything else -> None (cache key)."""
    special = {LOW_FREQUENCY_DAYS, *(d for days in OPTIONAL_BY_DAYS.values() for d in days)}
    return training_days if training_days in special else None


@lru_cache(maxsize=None)
def targets_for(goal, training_days=None):
    """{muscle: config} for a goal and weekly training days."""
    optional = optional_muscles(training_days)
    return {
        name: scale(_optional(cfg) if name in optional else cfg, goal, training_days)
        for name, cfg in BASE_MUSCLES.items()
    }
