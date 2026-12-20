"""4 training days: upper / lower.

Each slot: P / S / A(pattern, h=..., s=...)
- P = primary, S = secondary, A = accessory (which exercises are picked),
- h = hypertrophy, s = strength: (sets, reps_min, reps_max, rir, rest_sec);
  s=None: hypertrophy only (strength keeps fewer accessories).
`prefer` favours exercises that load a muscle the most (here: the incline
press, which adds lateral-delt work on Upper B, and hamstring-dominant
secondary hinges instead of back extensions).
"""
from .slots import (
    A, BICEPS, CALVES, CHEST, CORE, HAMS, HINGE, H_PULL, H_PUSH, LATERAL, P,
    QUADS, REST, S, SQUAT, TRICEPS, V_PULL, V_PUSH, _workout,
)

TEMPLATE = {
    'split_name': 'Upper / Lower',
    'recommended_schedule': ['Upper A', 'Lower A', REST, 'Upper B', 'Lower B', REST, REST],
    'workouts': [
        _workout('Upper A',
                 P(H_PUSH,  h=(4, 4, 6, 2, 180),  s=(4, 3, 5, 2, 210)),
                 P(V_PULL,  h=(3, 6, 8, 2, 150),  s=(3, 4, 6, 2, 180)),
                 S(V_PUSH,  h=(3, 8, 10, 2, 120), s=(3, 4, 6, 2, 180)),
                 S(H_PULL,  h=(3, 8, 12, 2, 120), s=(3, 4, 6, 2, 180)),
                 A(LATERAL, h=(3, 8, 12, 1, 90),  s=(2, 8, 12, 1, 90)),
                 A(TRICEPS, h=(3, 8, 12, 1, 90),  s=(2, 8, 12, 1, 90)),
                 ),
        _workout('Lower A',
                 P(SQUAT,   h=(3, 4, 6, 2, 180),  s=(4, 3, 5, 2, 210)),
                 S(HINGE,   h=(3, 8, 10, 2, 150), s=(3, 4, 6, 2, 180),
                   prefer='hamstrings'),
                 A(QUADS,   h=(3, 8, 12, 1, 90),  s=(2, 8, 12, 1, 90)),
                 A(HAMS,    h=(3, 8, 12, 1, 90),  s=(2, 8, 12, 1, 90)),
                 A(CALVES,  h=(3, 12, 15, 1, 75), s=(2, 8, 12, 1, 75)),
                 A(CORE,    h=(3, 12, 15, 1, 60), s=None),
                 ),
        _workout('Upper B',
                 P(H_PULL,  h=(3, 6, 8, 2, 180),  s=(4, 3, 5, 2, 210)),
                 P(V_PUSH,  h=(3, 6, 8, 2, 150),  s=(3, 4, 6, 2, 180)),
                 S(H_PUSH,  h=(3, 8, 10, 2, 120), s=(3, 4, 6, 2, 180),
                   prefer='lateral_delt'),
                 S(V_PULL,  h=(3, 8, 12, 2, 120), s=(3, 4, 6, 2, 180)),
                 A(CHEST,   h=(3, 8, 12, 1, 90),  s=(2, 8, 12, 1, 90)),
                 A(BICEPS,  h=(3, 8, 12, 1, 90),  s=(2, 8, 12, 1, 90)),
                 ),
        _workout('Lower B',
                 P(HINGE,   h=(3, 4, 6, 2, 180),  s=(4, 3, 5, 2, 210)),
                 S(SQUAT,   h=(3, 8, 10, 2, 150), s=(3, 4, 6, 2, 180)),
                 A(HAMS,    h=(3, 8, 12, 1, 90),  s=(2, 8, 12, 1, 90)),
                 A(QUADS,   h=(3, 8, 12, 1, 90),  s=None),
                 A(CALVES,  h=(3, 12, 15, 1, 75), s=(2, 8, 12, 1, 75)),
                 A(CORE,    h=(3, 12, 15, 1, 60), s=None),
                 ),
    ],
}
