"""2 training days: 2x full body.

Each slot: P / S / A(pattern, h=..., s=...)
- P = primary, S = secondary, A = accessory (which exercises are picked),
- h = hypertrophy, s = strength: (sets, reps_min, reps_max, rir, rest_sec).
Compounds first, isolations last. No calf slot: calves are optional for
2 training days (see volume/target_table.py). `prefer` favours exercises
that load a muscle the most (the incline press for lateral delts, no hip
thrust as the only hinge).
"""
from .slots import (
    A, BICEPS, HAMS, HINGE, H_PULL, H_PUSH, P, QUADS, REST, S, SQUAT, TRICEPS,
    V_PULL, V_PUSH, _workout,
)

TEMPLATE = {
    'split_name': '2x FBW',
    'recommended_schedule': ['FBW A', REST, REST, 'FBW B', REST, REST, REST],
    'workouts': [
        _workout('FBW A',
                 P(SQUAT,   h=(4, 5, 7, 2, 180),  s=(4, 3, 5, 2, 210)),
                 P(H_PUSH,  h=(4, 6, 8, 2, 150),  s=(3, 4, 6, 2, 180)),
                 P(H_PULL,  h=(3, 6, 8, 2, 150),  s=(3, 4, 6, 2, 180)),
                 S(V_PUSH,  h=(3, 8, 12, 2, 120), s=(3, 6, 8, 2, 150)),
                 S(V_PULL,  h=(3, 8, 12, 2, 120), s=(3, 6, 8, 2, 150)),
                 A(HAMS,    h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(BICEPS,  h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 ),
        _workout('FBW B',
                 P(HINGE,   h=(4, 5, 7, 2, 180),  s=(4, 3, 5, 2, 210),
                   prefer='hamstrings'),
                 P(V_PUSH,  h=(3, 6, 8, 2, 150),  s=(3, 4, 6, 2, 180)),
                 P(V_PULL,  h=(3, 6, 8, 2, 150),  s=(3, 4, 6, 2, 180)),
                 S(H_PUSH,  h=(3, 8, 10, 2, 120), s=(3, 5, 7, 2, 180),
                   prefer='lateral_delt'),
                 S(H_PULL,  h=(3, 8, 10, 2, 120), s=(2, 5, 7, 2, 180)),
                 A(QUADS,   h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(TRICEPS, h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 ),
    ],
}
