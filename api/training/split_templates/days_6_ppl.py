"""6 training days: push / pull / legs x2.

Each slot: P / S / A(pattern, h=..., s=...)
- P = primary, S = secondary, A = accessory (which exercises are picked),
- h = hypertrophy, s = strength: (sets, reps_min, reps_max, rir, rest_sec).
Hypertrophy: A days lead with 5-7 reps, B days with 6-8 (heavy / moderate).
`prefer='hamstrings'`: the secondary hinge is a hamstring-dominant one, so
a hip thrust on Legs B still leaves enough hamstring work.
"""
from .slots import (
    A, BICEPS, CALVES, CHEST, CORE, HAMS, HINGE, H_PULL, H_PUSH, LATERAL,
    P, QUADS, REAR_DELT, REST, S, SQUAT, TRICEPS, V_PULL, V_PUSH, _workout,
)

TEMPLATE = {
    'split_name': 'Push / Pull / Legs x2',
    'recommended_schedule': ['Push A', 'Pull A', 'Legs A', REST, 'Push B', 'Pull B', 'Legs B'],
    'workouts': [
        _workout('Push A',
                 P(H_PUSH,  h=(3, 5, 7, 2, 180),  s=(4, 3, 5, 2, 210)),
                 S(V_PUSH,  h=(3, 8, 12, 2, 120), s=(3, 6, 8, 2, 150)),
                 A(CHEST,   h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(LATERAL, h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(TRICEPS, h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 ),
        _workout('Pull A',
                 P(V_PULL,  h=(3, 5, 7, 2, 180),  s=(3, 3, 5, 2, 210)),
                 S(H_PULL,  h=(3, 8, 10, 2, 120), s=(3, 5, 7, 2, 180)),
                 A(REAR_DELT, h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(BICEPS,  h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(CORE,    h=(3, 10, 15, 1, 60), s=(2, 10, 15, 1, 60)),
                 ),
        _workout('Legs A',
                 P(SQUAT,   h=(3, 5, 7, 2, 180),  s=(4, 3, 5, 2, 210)),
                 S(HINGE,   h=(3, 8, 10, 2, 150), s=(3, 5, 7, 2, 180),
                   prefer='hamstrings'),
                 A(QUADS,   h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(HAMS,    h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(CALVES,  h=(3, 10, 15, 1, 75), s=(2, 10, 15, 1, 75)),
                 ),
        _workout('Push B',
                 P(V_PUSH,  h=(3, 6, 8, 2, 180),  s=(3, 3, 5, 2, 210)),
                 S(H_PUSH,  h=(3, 8, 10, 2, 120), s=(3, 5, 7, 2, 180)),
                 A(LATERAL, h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(CHEST,   h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(TRICEPS, h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 ),
        _workout('Pull B',
                 P(H_PULL,  h=(3, 6, 8, 2, 180),  s=(3, 3, 5, 2, 210)),
                 S(V_PULL,  h=(3, 8, 12, 2, 120), s=(3, 6, 8, 2, 150)),
                 A(REAR_DELT, h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(BICEPS,  h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(CORE,    h=(3, 10, 15, 1, 60), s=(2, 10, 15, 1, 60)),
                 ),
        _workout('Legs B',
                 P(HINGE,   h=(3, 6, 8, 2, 180),  s=(4, 3, 5, 2, 210)),
                 S(SQUAT,   h=(3, 8, 10, 2, 150), s=(3, 5, 7, 2, 180)),
                 A(HAMS,    h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(QUADS,   h=(3, 10, 15, 1, 90), s=(2, 10, 15, 1, 90)),
                 A(CALVES,  h=(3, 10, 15, 1, 75), s=(2, 10, 15, 1, 75)),
                 ),
    ],
}
