"""Core and abs."""

from .builder import ex

EXERCISES = [
    # core
    ex('Deska', 'core', 'accessory', 'bodyweight', 'bilateral',
       ratings=(4, 1, 1, 1, 1), length='midrange', loading='time',
       joints=(1, 1, 0, 1),
       muscles={'abs': 1.0}),
    ex('Deska boczna', 'core', 'accessory', 'bodyweight', 'bilateral',
       ratings=(4, 2, 2, 1, 1), length='midrange', loading='time',
       joints=(1, 1, 0, 1),
       muscles={'abs': 1.0}),
    ex('Deska z obciążeniem', 'core', 'accessory', 'bodyweight', 'bilateral',
       ratings=(4, 1, 2, 1, 1), length='midrange', loading='time',
       joints=(1, 1, 0, 1),
       muscles={'abs': 1.0}),
    ex('Hollow body hold', 'core', 'accessory', 'bodyweight', 'bilateral',
       ratings=(4, 2, 2, 1, 1), length='stretched', loading='time',
       joints=(0, 0, 0, 1),
       muscles={'abs': 1.0}),
    ex('Martwy robak', 'core', 'accessory', 'bodyweight', 'alternating',
       ratings=(5, 1, 1, 1, 1), length='stretched', loading='reps', rir_only=True,
       joints=(0, 0, 0, 0),
       muscles={'abs': 1.0}),
    ex('Unoszenie kolan w zwisie na drążku', 'core', 'accessory', 'pull_up_bar', 'bilateral',
       ratings=(3, 2, 2, 2, 1), length='stretched', loading='reps', rir_only=True,
       joints=(2, 1, 0, 0),
       muscles={'abs': 1.0}),
    ex('Unoszenie prostych nóg w zwisie na drążku', 'core', 'accessory', 'pull_up_bar', 'bilateral',
       ratings=(3, 4, 4, 3, 1), length='stretched', loading='reps', rir_only=True,
       joints=(2, 1, 0, 1),
       muscles={'abs': 1.0}),
    ex('Wyjścia z kółkiem ab wheel', 'core', 'accessory', 'bodyweight', 'bilateral',
       ratings=(4, 3, 3, 2, 1), length='stretched', loading='reps', rir_only=True,
       joints=(2, 1, 0, 2),
       muscles={'abs': 1.0}),
    # isolation_abs
    ex('Spięcia brzucha na wyciągu', 'isolation_abs', 'accessory', 'cable', 'bilateral',
       ratings=(4, 1, 2, 1, 1), length='shortened', loading='weight',
       joints=(0, 0, 0, 1),
       muscles={'abs': 1.0}),
]
