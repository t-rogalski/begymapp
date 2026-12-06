"""Split templates for the plan generator (2–6 training days per week).

`recommended_schedule` has 7 entries (Mon–Sun); each is a workout `day_name`
or REST. `workouts` lists sessions in schedule order; each slot is
`{'order': int, 'pattern': str}`.
"""

REST = 'Rest'
DEFAULT_TRAINING_DAYS = 3

SQUAT = 'squat'
HINGE = 'hinge'
H_PUSH = 'horizontal_push'
H_PULL = 'horizontal_pull'
V_PUSH = 'vertical_push'
V_PULL = 'vertical_pull'
QUADS = 'isolation_quads'
HAMS = 'isolation_hamstrings'
CHEST = 'isolation_chest'
BACK = 'isolation_back'
LATERAL = 'isolation_lateral_delt'
BICEPS = 'isolation_biceps'
TRICEPS = 'isolation_triceps'
CALVES = 'calves'
CORE = 'core'

# Template slot patterns that are not 1:1 with Exercise.movement_pattern.
SLOT_PATTERN_SOURCES = {
    CALVES: ('isolation_calves',),
    BACK: ('isolation_lats', 'isolation_rear_delt'),
}


def _workout(day_name, *patterns):
    return {
        'day_name': day_name,
        'slots': [
            {'order': order, 'pattern': pattern}
            for order, pattern in enumerate(patterns, start=1)
        ],
    }


SPLIT_TEMPLATES = {
    2: {
        'split_name': '2x FBW',
        'recommended_schedule': ['FBW A', REST, REST, 'FBW B', REST, REST, REST],
        'workouts': [
            _workout('FBW A', SQUAT, H_PUSH, H_PULL,
                     HAMS, V_PUSH, V_PULL, BICEPS),
            _workout('FBW B', HINGE, V_PUSH, V_PULL,
                     QUADS, H_PUSH, H_PULL, TRICEPS),
        ],
    },
    3: {
        'split_name': '3x FBW',
        'recommended_schedule': ['FBW A', REST, 'FBW B', REST, 'FBW C', REST, REST],
        'workouts': [
            _workout('FBW A', SQUAT, H_PUSH, H_PULL, HAMS, V_PUSH, BICEPS),
            _workout('FBW B', HINGE, V_PUSH, V_PULL, QUADS, H_PULL, TRICEPS),
            _workout('FBW C', SQUAT, H_PUSH, V_PULL, HAMS, LATERAL, CORE),
        ],
    },
    4: {
        'split_name': 'Upper / Lower',
        'recommended_schedule': [
            'Upper A', 'Lower A', REST, 'Upper B', 'Lower B', REST, REST,
        ],
        'workouts': [
            _workout('Upper A', H_PUSH, H_PULL,
                     V_PUSH, V_PULL, LATERAL, TRICEPS),
            _workout('Lower A', SQUAT, HINGE, QUADS, HAMS, CALVES),
            _workout('Upper B', V_PULL, H_PUSH, H_PULL, V_PUSH, CHEST, BICEPS),
            _workout('Lower B', HINGE, SQUAT, HAMS, QUADS, CORE),
        ],
    },
    5: {
        'split_name': 'Upper / Lower + Push / Pull / Legs',
        'recommended_schedule': [
            'Upper', 'Lower', REST, 'Push', 'Pull', 'Legs', REST,
        ],
        'workouts': [
            _workout('Upper', H_PUSH, H_PULL, V_PUSH, V_PULL, CORE),
            _workout('Lower', SQUAT, HINGE, QUADS, HAMS, CALVES),
            _workout('Push', H_PUSH, V_PUSH, CHEST, LATERAL, TRICEPS),
            _workout('Pull', V_PULL, H_PULL, BACK, BICEPS, CORE),
            _workout('Legs', HINGE, SQUAT, HAMS, QUADS, CALVES),
        ],
    },
    6: {
        'split_name': 'Push / Pull / Legs x2',
        'recommended_schedule': [
            'Push A', 'Pull A', 'Legs A', REST, 'Push B', 'Pull B', 'Legs B',
        ],
        'workouts': [
            _workout('Push A', H_PUSH, V_PUSH, CHEST, LATERAL, TRICEPS),
            _workout('Pull A', V_PULL, H_PULL, BACK, BICEPS, CORE),
            _workout('Legs A', SQUAT, HINGE, QUADS, HAMS, CALVES),
            _workout('Push B', V_PUSH, H_PUSH, LATERAL, CHEST, TRICEPS),
            _workout('Pull B', H_PULL, V_PULL, BACK, BICEPS, CORE),
            _workout('Legs B', HINGE, SQUAT, HAMS, QUADS, CALVES),
        ],
    },
}

SLOT_PATTERNS = tuple(sorted({
    slot['pattern']
    for template in SPLIT_TEMPLATES.values()
    for workout in template['workouts']
    for slot in workout['slots']
}))


def resolve_training_days(training_days):
    """Return a supported day count, falling back to the 3-day template."""
    return training_days if training_days in SPLIT_TEMPLATES else DEFAULT_TRAINING_DAYS


def get_split_template(training_days):
    return SPLIT_TEMPLATES[resolve_training_days(training_days)]


def source_patterns(slot_pattern):
    """Exercise.movement_pattern values that can fill a template slot."""
    return SLOT_PATTERN_SOURCES.get(slot_pattern, (slot_pattern,))
