"""3 training days: 3x full body.

Each slot: P / S / A(pattern, h=..., s=...)
- P = primary, S = secondary, A = accessory (which exercises are picked),
- h = hypertrophy, s = strength: (sets, reps_min, reps_max, rir, rest_sec).
"""
from .slots import (
    A, BICEPS, CORE, HAMS, HINGE, H_PULL, H_PUSH, LATERAL, P, QUADS, REST, S,
    SQUAT, TRICEPS, V_PULL, V_PUSH, _workout,
)

TEMPLATE = {
    'split_name': '3x FBW',
    'recommended_schedule': ['FBW A', REST, 'FBW B', REST, 'FBW C', REST, REST],
    'workouts': [
        _workout('FBW A',
            P(SQUAT,   h=(3, 4, 6, 3, 180), s=(4, 3, 5, 3, 210)),
            P(H_PUSH,  h=(3, 4, 6, 2, 180), s=(4, 3, 5, 2, 210)),
            P(H_PULL,  h=(3, 4, 6, 2, 180), s=(4, 3, 5, 2, 210)),
            A(HAMS,    h=(3, 10, 12, 1, 90), s=(2, 6, 8, 1, 90)),
            S(V_PUSH,  h=(3, 8, 10, 2, 120), s=(3, 4, 6, 2, 180)),
            A(BICEPS,  h=(3, 10, 12, 1, 90), s=(2, 6, 8, 1, 90)),
        ),
        _workout('FBW B',
            P(HINGE,   h=(3, 4, 6, 3, 180), s=(4, 3, 5, 3, 210)),
            P(V_PUSH,  h=(3, 4, 6, 2, 180), s=(4, 3, 5, 2, 210)),
            P(V_PULL,  h=(3, 4, 6, 2, 180), s=(4, 3, 5, 2, 210)),
            A(QUADS,   h=(3, 10, 12, 1, 90), s=(2, 6, 8, 1, 90)),
            S(H_PULL,  h=(3, 8, 10, 2, 120), s=(3, 6, 8, 2, 150)),
            A(TRICEPS, h=(3, 10, 12, 1, 90), s=(2, 6, 8, 1, 90)),
        ),
        _workout('FBW C',
            S(SQUAT,   h=(3, 8, 10, 3, 120), s=(3, 6, 8, 3, 150)),
            S(H_PUSH,  h=(3, 8, 10, 2, 120), s=(3, 6, 8, 2, 150)),
            S(V_PULL,  h=(3, 8, 10, 2, 120), s=(3, 6, 8, 2, 150)),
            A(HAMS,    h=(3, 10, 12, 1, 90), s=(2, 6, 8, 1, 90)),
            A(LATERAL, h=(3, 10, 12, 1, 90), s=(2, 6, 8, 1, 90)),
            A(CORE,    h=(3, 10, 15, 1, 60), s=(3, 8, 12, 1, 60)),
        ),
    ],
}
