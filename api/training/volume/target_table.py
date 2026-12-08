"""Weekly volume targets per goal, in fractional sets.

A set counts 1.0 for the prime mover and 0.5 for a synergist/stabiliser.
Hypertrophy base values: weekly min ~ MEV (status turns OK), max ~ top of
MAV (beyond it status is HIGH).

Scaling (minimum and ideal only; the weekly ceiling never moves):
- strength: x STRENGTH_MIN_RATIO (less volume, more intensity),
- 2 training days: x TWO_DAY_MIN_RATIO (2x FBW cannot fit 10-20 sets
  per muscle without overloading a session); both stack for strength,
- intermediate (and advanced) lifters: x LEVEL_MIN_RATIO, rounded up -
  they need more than MEV to keep progressing. Beginners use MEV.
Per-session cap: ceil(weekly max x SESSION_CAP_RATIO[goal]).
Full-body splits (2-3 days) have no calf slot, so calves are optional there.
"""
import math
from functools import lru_cache

from fitness.models import AppUser

HYPERTROPHY = AppUser.Goal.HYPERTROPHY
STRENGTH = AppUser.Goal.STRENGTH
Level = AppUser.ExperienceLevel
DEFAULT_GOAL = HYPERTROPHY
GOALS = (HYPERTROPHY, STRENGTH)

STRENGTH_MIN_RATIO = 0.7
TWO_DAY_MIN_RATIO = 0.65
LOW_FREQUENCY_DAYS = 2
SESSION_CAP_RATIO = {HYPERTROPHY: 0.5, STRENGTH: 0.4}
LEVEL_MIN_RATIO = {Level.INTERMEDIATE: 1.2, Level.ADVANCED: 1.2}

DIRECT_SESSION = (3, 6)  # session (min, ideal) before scaling
DIRECT_FREQ = (2, 3)
INDIRECT_SESSION = (0, 3)
INDIRECT_FREQ = (0, 3)
BACK_FREQ = (2, 6)  # heavy hinge days load the back too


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
    # Lats + upper back (retractors) + lower back (erectors) in one muscle,
    # same range as the other large muscles. Only pulls count fully; heavy
    # hinges (deadlifts, RDL, good morning) add half a set.
    'back': _base((10, 15, 20), freq=BACK_FREQ),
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


def _ceil(value):
    return math.ceil(round(value, 6))  # 10 x 0.7 x 1.2 must not become 8.400001


def level_key(level):
    """Levels that change targets; anything else -> None (MEV, cache key)."""
    return level if level in LEVEL_MIN_RATIO else None


def optional_muscles(training_days):
    return frozenset(
        muscle for muscle, days in OPTIONAL_BY_DAYS.items() if training_days in days
    )


def _optional(config):
    _, w_ideal, w_max = config['weekly']
    return {'weekly': (0, w_ideal, w_max), 'session': (0, config['session'][1]),
            'freq': (0, config['freq'][1])}


def weekly_min(base_min, goal, training_days=None, level=None):
    ratio = min_ratio(goal, training_days)
    level_ratio = LEVEL_MIN_RATIO.get(level)
    if level_ratio is None:
        return _round(base_min * ratio)
    return _ceil(base_min * ratio * level_ratio)


def scale(config, goal, training_days=None, level=None):
    """Base (hypertrophy) config -> {'weekly', 'session', 'freq'} for a goal."""
    ratio = min_ratio(goal, training_days)
    w_min, w_ideal, w_max = config['weekly']
    s_min, s_ideal = config['session']
    cap = math.ceil(w_max * SESSION_CAP_RATIO[goal])
    low = weekly_min(w_min, goal, training_days, level)
    return {
        'weekly': (low, max(_round(w_ideal * ratio), low), w_max),
        'session': (min(_round(s_min * ratio), cap), min(_round(s_ideal * ratio), cap), cap),
        'freq': config['freq'],
    }


def relevant_days(training_days):
    """Only these day counts change targets; anything else -> None (cache key)."""
    special = {LOW_FREQUENCY_DAYS, *(d for days in OPTIONAL_BY_DAYS.values() for d in days)}
    return training_days if training_days in special else None


@lru_cache(maxsize=None)
def targets_for(goal, training_days=None, level=None):
    """{muscle: config} for a goal, weekly training days and level."""
    optional = optional_muscles(training_days)
    return {
        name: scale(_optional(cfg) if name in optional else cfg, goal, training_days, level)
        for name, cfg in BASE_MUSCLES.items()
    }
