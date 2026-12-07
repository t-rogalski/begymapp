"""Weekly volume targets per goal, in fractional sets.

A set counts 1.0 for the prime mover and 0.5 for a synergist/stabiliser.
Hypertrophy values: weekly min ~ MEV (status turns OK), max ~ top of MAV
(beyond it status is HIGH). Strength blocks run less volume, so their
minimum (and ideal) is STRENGTH_MIN_RATIO of the hypertrophy value; the
ceiling stays the same.
"""
from fitness.models import AppUser

HYPERTROPHY = AppUser.Goal.HYPERTROPHY
STRENGTH = AppUser.Goal.STRENGTH
STRENGTH_MIN_RATIO = 0.7

DIRECT_SESSION = (3, 6)  # session (min, ideal); max comes from the week
DIRECT_FREQ = (2, 3)


def _target(weekly, session=DIRECT_SESSION, freq=DIRECT_FREQ):
    """Per-session cap = weekly minimum (e.g. 8-16 a week -> max 8 in one
    session), so the minimum needs at least two sessions. Muscles with no
    weekly minimum are capped at half their weekly maximum instead."""
    w_min, _, w_max = weekly
    cap = w_min if w_min > 0 else w_max // 2
    session = (min(session[0], cap), min(session[1], cap), cap)
    return {'weekly': weekly, 'session': session, 'freq': freq}


LARGE = _target((10, 15, 20))
ARMS = _target((8, 12, 16))
SMALL = _target((6, 10, 14))
INDIRECT_SESSION = (0, 3)
INDIRECT_FREQ = (0, 3)

HYPERTROPHY_MUSCLES = {
    'chest': LARGE,
    'quads': LARGE,
    'hamstrings': LARGE,
    'glutes': LARGE,
    'lats': ARMS,
    'upper_back': SMALL,
    'biceps': ARMS,
    'triceps': ARMS,
    'lateral_delt': ARMS,
    # RP: MEV 4, MAV 4-12; rows already cover most of it.
    'rear_delt': _target((4, 8, 12)),
    'calves': _target((6, 10, 16)),
    # RP: MEV 0-4, MAV 4-12. Abs work hard as stabilisers in heavy
    # compounds, so no direct work is required (never "low").
    'abs': _target((0, 6, 12), session=(0, 3), freq=(0, 3)),
    # Synergists / stabilisers: never "low", only capped.
    **{
        muscle: _target((0, 6, 14), INDIRECT_SESSION, INDIRECT_FREQ)
        for muscle in ('front_delt', 'traps', 'forearms', 'adductors')
    },
    'lower_back': _target((0, 6, 12), INDIRECT_SESSION, INDIRECT_FREQ),
}

# Muscle groups rated as a whole (see group_volume.py).
HYPERTROPHY_GROUPS = {'back': LARGE}


def _scaled(value):
    return int(value * STRENGTH_MIN_RATIO + 0.5)


def _for_strength(config):
    """Lower minimum only; the per-session cap stays the hypertrophy one."""
    w_min, w_ideal, w_max = config['weekly']
    s_min, s_ideal, s_max = config['session']
    return {
        'weekly': (_scaled(w_min), _scaled(w_ideal), w_max),
        'session': (_scaled(s_min), _scaled(s_ideal), s_max),
        'freq': config['freq'],
    }


TARGETS_BY_GOAL = {
    HYPERTROPHY: (HYPERTROPHY_MUSCLES, HYPERTROPHY_GROUPS),
    STRENGTH: (
        {muscle: _for_strength(cfg) for muscle, cfg in HYPERTROPHY_MUSCLES.items()},
        {group: _for_strength(cfg) for group, cfg in HYPERTROPHY_GROUPS.items()},
    ),
}
DEFAULT_GOAL = HYPERTROPHY
