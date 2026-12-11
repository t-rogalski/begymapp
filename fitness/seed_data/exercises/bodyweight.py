"""Basics that need no equipment, so a plan can be built for an empty list.

Compounds are `secondary`: with equipment at hand, loaded lifts still lead the
primary slots; without it, primary slots fall back to these. There is no
vertical pull without a bar or a cable (the generator uses rows instead).
"""

from .builder import ex

ROW_MUSCLES = {'back': 1.0, 'rear_delt': 0.5, 'biceps': 0.5, 'lateral_delt': 0.5}
PRESS_MUSCLES = {'chest': 1.0, 'front_delt': 0.5, 'triceps': 0.5}

EXERCISES = [
    # squat
    ex('Przysiad bez obciążenia', 'squat', 'secondary', 'bodyweight', 'bilateral',
       ratings=(2, 1, 1, 1, 1), length='stretched', loading='reps', rir_only=True,
       joints=(0, 0, 1, 0),
       muscles={'quads': 1.0, 'glutes': 1.0}),
    ex('Przysiad bułgarski bez obciążenia', 'squat', 'secondary', 'bodyweight', 'unilateral',
       ratings=(3, 2, 4, 2, 1), length='stretched', loading='reps', rir_only=True,
       joints=(0, 0, 2, 0),
       muscles={'quads': 1.0, 'glutes': 1.0}),
    ex('Zakroki bez obciążenia', 'squat', 'secondary', 'bodyweight', 'alternating',
       ratings=(3, 1, 3, 1, 1), length='stretched', loading='reps', rir_only=True,
       joints=(0, 0, 1, 0),
       muscles={'quads': 1.0, 'glutes': 1.0}),
    # hinge
    ex('Mostek biodrowy jednonóż', 'hinge', 'secondary', 'bodyweight', 'unilateral',
       ratings=(3, 1, 2, 1, 1), length='shortened', loading='reps', rir_only=True,
       joints=(0, 0, 1, 0),
       muscles={'glutes': 1.0, 'hamstrings': 0.5}),
    ex('Martwy ciąg rumuński jednonóż bez obciążenia', 'hinge', 'secondary', 'bodyweight', 'unilateral',
       ratings=(2, 3, 4, 1, 1), length='stretched', loading='reps', rir_only=True,
       joints=(0, 0, 1, 1),
       muscles={'glutes': 1.0, 'hamstrings': 1.0}),
    # horizontal_push
    ex('Pompki z nogami na podwyższeniu', 'horizontal_push', 'secondary', 'bodyweight', 'bilateral',
       ratings=(3, 2, 2, 1, 1), length='stretched', loading='reps', rir_only=True,
       joints=(2, 1, 0, 0),
       muscles=PRESS_MUSCLES),
    ex('Pompki diamentowe', 'horizontal_push', 'secondary', 'bodyweight', 'bilateral',
       ratings=(3, 2, 2, 1, 1), length='midrange', loading='reps', rir_only=True,
       joints=(1, 2, 0, 0),
       muscles=PRESS_MUSCLES),
    # vertical_push
    ex('Pompki pike z nogami na podwyższeniu', 'vertical_push', 'secondary', 'bodyweight', 'bilateral',
       ratings=(3, 4, 3, 2, 1), length='midrange', loading='reps', rir_only=True,
       joints=(3, 2, 0, 0),
       muscles={'front_delt': 1.0, 'triceps': 0.5, 'lateral_delt': 0.5}),
    # horizontal_pull
    ex('Wiosłowanie odwrócone pod stołem', 'horizontal_pull', 'secondary', 'bodyweight', 'bilateral',
       ratings=(3, 2, 2, 1, 1), length='midrange', loading='reps', rir_only=True,
       joints=(0, 1, 0, 0),
       muscles=ROW_MUSCLES),
    ex('Wiosłowanie odwrócone pod stołem podchwytem', 'horizontal_pull', 'secondary', 'bodyweight', 'bilateral',
       ratings=(3, 2, 2, 1, 1), length='midrange', loading='reps', rir_only=True,
       joints=(0, 2, 0, 0),
       muscles=ROW_MUSCLES),
    ex('Wiosłowanie z ręcznikiem zaczepionym o drzwi', 'horizontal_pull', 'secondary', 'bodyweight', 'bilateral',
       ratings=(2, 1, 2, 1, 1), length='stretched', loading='reps', rir_only=True,
       joints=(0, 1, 0, 0),
       muscles=ROW_MUSCLES),
    ex('Wiosłowanie jednorącz przy framudze drzwi', 'horizontal_pull', 'secondary', 'bodyweight', 'unilateral',
       ratings=(2, 1, 2, 1, 1), length='stretched', loading='reps', rir_only=True,
       joints=(0, 1, 0, 0),
       muscles=ROW_MUSCLES),
    # isolation_calves (no compound pattern can stand in for calves)
    ex('Wspięcia na palce jednonóż bez obciążenia', 'isolation_calves', 'accessory', 'bodyweight', 'unilateral',
       ratings=(3, 1, 2, 1, 1), length='stretched', loading='reps', rir_only=True,
       joints=(0, 0, 0, 0),
       muscles={'calves': 1.0}),
    ex('Wspięcia na palce bez obciążenia', 'isolation_calves', 'accessory', 'bodyweight', 'bilateral',
       ratings=(2, 1, 1, 1, 1), length='stretched', loading='reps', rir_only=True,
       joints=(0, 0, 0, 0),
       muscles={'calves': 1.0}),
]
