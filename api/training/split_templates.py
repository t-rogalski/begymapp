"""Split templates for the plan generator (2–6 training days per week).

`recommended_schedule` has 7 entries (Mon–Sun); each is a workout `day_name`
or REST. `workouts` lists sessions in schedule order; each slot is
`{'order': int, 'pattern': str, 'role': 'primary' | 'secondary' | 'accessory'}`.
The role says which `Exercise.exercise_role` the generator prefers there.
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


PRIMARY = 'primary'
SECONDARY = 'secondary'
ACCESSORY = 'accessory'
SLOT_ROLES = (PRIMARY, SECONDARY, ACCESSORY)


def primary(pattern):
    """Heavy multi-joint lift that leads the session."""
    return pattern, PRIMARY


def secondary(pattern):
    """Supporting multi-joint lift later in the session (or a lighter day)."""
    return pattern, SECONDARY


def accessory(pattern):
    """Isolation or core work."""
    return pattern, ACCESSORY


def _workout(day_name, *slots):
    return {
        'day_name': day_name,
        'slots': [
            {'order': order, 'pattern': pattern, 'role': role}
            for order, (pattern, role) in enumerate(slots, start=1)
        ],
    }


P, S, A = primary, secondary, accessory

SPLIT_TEMPLATES = {
    2: {
        'split_name': '2x FBW',
        'recommended_schedule': ['FBW A', REST, REST, 'FBW B', REST, REST, REST],
        'workouts': [
            _workout('FBW A', P(SQUAT), P(H_PUSH), P(H_PULL), A(HAMS), S(V_PUSH),
                     S(V_PULL), A(BICEPS)),
            _workout('FBW B', P(HINGE), P(V_PUSH), P(V_PULL), A(QUADS), S(H_PUSH),
                     S(H_PULL), A(TRICEPS)),
        ],
    },
    3: {
        'split_name': '3x FBW',
        'recommended_schedule': ['FBW A', REST, 'FBW B', REST, 'FBW C', REST, REST],
        'workouts': [
            _workout('FBW A', P(SQUAT), P(H_PUSH), P(
                H_PULL), A(HAMS), S(V_PUSH), A(BICEPS)),
            _workout('FBW B', P(HINGE), P(V_PUSH), P(
                V_PULL), A(QUADS), S(H_PULL), A(TRICEPS)),
            _workout('FBW C', S(SQUAT), S(H_PUSH), S(
                V_PULL), A(HAMS), A(LATERAL), A(CORE)),
        ],
    },
    4: {
        'split_name': 'Upper / Lower',
        'recommended_schedule': [
            'Upper A', 'Lower A', REST, 'Upper B', 'Lower B', REST, REST,
        ],
        'workouts': [
            _workout('Upper A', P(H_PUSH), S(H_PULL), S(V_PUSH), S(V_PULL), A(LATERAL),
                     A(TRICEPS)),
            _workout('Lower A', P(SQUAT), S(HINGE),
                     A(QUADS), A(HAMS), A(CALVES), A(CORE)),
            _workout('Upper B', P(V_PULL), S(H_PUSH), P(H_PULL), S(V_PUSH), A(CHEST),
                     A(BICEPS)),
            _workout('Lower B', P(HINGE), S(SQUAT), A(
                HAMS), A(QUADS), A(CALVES), A(CORE)),
        ],
    },
    5: {
        'split_name': 'Upper / Lower + Push / Pull / Legs',
        'recommended_schedule': [
            'Upper', 'Lower', REST, 'Push', 'Pull', 'Legs', REST,
        ],
        'workouts': [
            _workout('Upper', P(H_PUSH), P(H_PULL),
                     S(V_PUSH), S(V_PULL), A(CORE)),
            _workout('Lower', P(SQUAT), S(HINGE),
                     A(QUADS), A(HAMS), A(CALVES)),
            _workout('Push', P(H_PUSH), S(V_PUSH),
                     A(CHEST), A(LATERAL), A(TRICEPS)),
            _workout('Pull', P(V_PULL), S(H_PULL),
                     A(BACK), A(BICEPS), A(CORE)),
            _workout('Legs', P(HINGE), S(SQUAT), A(HAMS), A(QUADS), A(CALVES)),
        ],
    },
    6: {
        'split_name': 'Push / Pull / Legs x2',
        'recommended_schedule': [
            'Push A', 'Pull A', 'Legs A', REST, 'Push B', 'Pull B', 'Legs B',
        ],
        'workouts': [
            _workout('Push A', P(H_PUSH), S(V_PUSH),
                     A(CHEST), A(LATERAL), A(TRICEPS)),
            _workout('Pull A', P(V_PULL), S(H_PULL),
                     A(BACK), A(BICEPS), A(CORE)),
            _workout('Legs A', P(SQUAT), S(HINGE),
                     A(QUADS), A(HAMS), A(CALVES)),
            _workout('Push B', P(V_PUSH), S(H_PUSH),
                     A(LATERAL), A(CHEST), A(TRICEPS)),
            _workout('Pull B', P(H_PULL), S(V_PULL),
                     A(BACK), A(BICEPS), A(CORE)),
            _workout('Legs B', P(HINGE), S(SQUAT),
                     A(HAMS), A(QUADS), A(CALVES)),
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
