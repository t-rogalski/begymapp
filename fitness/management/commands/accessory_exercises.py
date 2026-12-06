"""Batch 4: 25 exercises filling every generator movement pattern to 4+ options.

Compact row format (one exercise per entry):
(name, pattern, role, equipment, laterality,
 (sfr, skill, stability, recovery, axial), length_bias, loading_scheme,
 (shoulder, elbow, knee, lower_back), primary_muscles, secondary_muscles)
"""

_ROWS = [
    # hinge
    ('Dzień dobry ze sztangą', 'hinge', 'secondary', 'barbell', 'bilateral',
     (3, 3, 3, 3, 3), 'stretched', 'weight', (1, 0, 1, 2),
     ['hamstrings', 'glutes'], ['lower_back']),
    # horizontal_pull
    ('Wiosłowanie na maszynie T-bar z podparciem', 'horizontal_pull', 'secondary', 'machine',
     'bilateral', (5, 1, 2, 2, 1), 'midrange', 'weight', (1, 1, 0, 0),
     ['upper_back', 'lats'], ['biceps', 'rear_delt']),
    # vertical_push
    ('Wyciskanie na maszynie na barki', 'vertical_push', 'secondary', 'machine', 'bilateral',
     (4, 1, 1, 2, 1), 'midrange', 'weight', (2, 1, 0, 0),
     ['front_delt'], ['triceps', 'lateral_delt']),
    ('Wyciskanie hantli nad głowę stojąc', 'vertical_push', 'secondary', 'dumbbell', 'bilateral',
     (3, 3, 4, 2, 2), 'midrange', 'weight', (3, 1, 0, 1),
     ['front_delt', 'lateral_delt'], ['triceps', 'abs']),
    # vertical_pull
    ('Ściąganie uchwytu neutralnego na wyciągu górnym', 'vertical_pull', 'secondary', 'cable',
     'bilateral', (4, 1, 1, 2, 1), 'stretched', 'weight', (1, 1, 0, 0),
     ['lats'], ['biceps', 'upper_back']),
    # isolation_quads
    ('Sissy Squat', 'isolation_quads', 'accessory', 'bodyweight', 'bilateral',
     (4, 3, 3, 2, 1), 'stretched', 'reps', (0, 0, 3, 0), ['quads'], []),
    ('Prostowanie nóg jednonóż na maszynie', 'isolation_quads', 'accessory', 'machine',
     'unilateral', (5, 1, 1, 1, 1), 'shortened', 'weight', (0, 0, 2, 0), ['quads'], []),
    ('Przysiad bułgarski z naciskiem na czworogłowe', 'isolation_quads', 'accessory', 'dumbbell',
     'unilateral', (4, 3, 4, 3, 1), 'stretched', 'weight', (0, 0, 2, 1),
     ['quads'], ['glutes']),
    # isolation_hamstrings
    ('Uginanie nóg stojąc jednonóż', 'isolation_hamstrings', 'accessory', 'machine',
     'unilateral', (4, 1, 2, 1, 1), 'midrange', 'weight', (0, 0, 1, 0), ['hamstrings'], []),
    ('Nordic curl', 'isolation_hamstrings', 'accessory', 'bodyweight', 'bilateral',
     (3, 4, 3, 4, 1), 'stretched', 'reps', (0, 0, 2, 1), ['hamstrings'], []),
    # isolation_chest
    ('Rozpiętki na maszynie Butterfly', 'isolation_chest', 'accessory', 'machine', 'bilateral',
     (5, 1, 1, 1, 1), 'shortened', 'weight', (1, 0, 0, 0), ['chest'], ['front_delt']),
    ('Krzyżowanie linek wyciągu górnego w bramie', 'isolation_chest', 'accessory', 'cable',
     'bilateral', (4, 2, 2, 1, 1), 'shortened', 'weight', (1, 0, 0, 0),
     ['chest'], ['front_delt']),
    ('Rozpiętki z hantlami na ławce skośnej', 'isolation_chest', 'accessory', 'dumbbell',
     'bilateral', (4, 2, 3, 2, 1), 'stretched', 'weight', (2, 1, 0, 0),
     ['chest'], ['front_delt']),
    # isolation_back (lats / rear delts)
    ('Pullover z hantlem na ławce', 'isolation_lats', 'accessory', 'dumbbell', 'bilateral',
     (4, 2, 3, 2, 1), 'stretched', 'weight', (2, 1, 0, 0), ['lats'], ['chest', 'triceps']),
    ('Odwrotne rozpiętki z hantlami w opadzie', 'isolation_rear_delt', 'accessory', 'dumbbell',
     'bilateral', (4, 2, 3, 1, 1), 'midrange', 'weight', (1, 0, 0, 1),
     ['rear_delt'], ['upper_back']),
    # isolation_lateral_delt
    ('Wznosy ramion bokiem na maszynie', 'isolation_lateral_delt', 'accessory', 'machine',
     'bilateral', (5, 1, 1, 1, 1), 'midrange', 'weight', (1, 0, 0, 0), ['lateral_delt'], []),
    ('Wznosy hantli bokiem leżąc na ławce skośnej', 'isolation_lateral_delt', 'accessory',
     'dumbbell', 'unilateral', (4, 2, 2, 1, 1), 'stretched', 'weight', (1, 0, 0, 0),
     ['lateral_delt'], []),
    # isolation_biceps
    ('Uginanie ramion ze sztangą łamaną stojąc', 'isolation_biceps', 'accessory', 'barbell',
     'bilateral', (4, 2, 2, 1, 1), 'midrange', 'weight', (0, 2, 0, 1), ['biceps'], []),
    ('Uginanie ramion na wyciągu dolnym', 'isolation_biceps', 'accessory', 'cable',
     'bilateral', (4, 1, 1, 1, 1), 'shortened', 'weight', (0, 1, 0, 0), ['biceps'], []),
    # isolation_triceps
    ('Prostowanie ramienia zza głowy z hantlem', 'isolation_triceps', 'accessory', 'dumbbell',
     'unilateral', (4, 2, 2, 1, 1), 'stretched', 'weight', (2, 2, 0, 0), ['triceps'], []),
    ('Prostowanie ramienia w opadzie z hantlem', 'isolation_triceps', 'accessory', 'dumbbell',
     'unilateral', (3, 1, 2, 1, 1), 'shortened', 'weight', (1, 1, 0, 1), ['triceps'], []),
    # calves
    ('Wypychanie palcami na suwnicy', 'isolation_calves', 'accessory', 'machine', 'bilateral',
     (5, 1, 1, 1, 1), 'stretched', 'weight', (0, 0, 1, 0), ['calves'], []),
    ('Wspięcia na palce jednonóż z hantlem', 'isolation_calves', 'accessory', 'dumbbell',
     'unilateral', (4, 2, 3, 1, 1), 'stretched', 'weight', (0, 0, 1, 0), ['calves'], []),
    # core
    ('Deska z obciążeniem', 'core', 'accessory', 'bodyweight', 'bilateral',
     (4, 1, 2, 1, 1), 'midrange', 'time', (1, 1, 0, 1), ['abs'], ['lower_back']),
    ('Wyjścia z kółkiem ab wheel', 'core', 'accessory', 'bodyweight', 'bilateral',
     (4, 3, 3, 2, 1), 'stretched', 'reps', (2, 1, 0, 2), ['abs'], ['lats']),
]


def _to_exercise(row):
    (name, pattern, role, equipment, laterality, ratings, length_bias, loading,
     joints, primary, secondary) = row
    sfr, skill, stability, recovery, axial = ratings
    shoulder, elbow, knee, lower_back = joints
    return {
        'name': name, 'movement_pattern': pattern, 'exercise_role': role,
        'equipment': equipment, 'laterality': laterality, 'sfr': sfr,
        'skill_requirement': skill, 'stability': stability,
        'recovery_cost': recovery, 'axial_load': axial,
        'length_bias': length_bias, 'loading_scheme': loading,
        'joint_shoulder': shoulder, 'joint_elbow': elbow, 'joint_knee': knee,
        'joint_lower_back': lower_back, 'primary_muscles': primary,
        'secondary_muscles': secondary,
    }


EXERCISES_BATCH_4 = [_to_exercise(row) for row in _ROWS]
