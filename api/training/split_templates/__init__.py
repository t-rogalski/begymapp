"""Split templates for the plan generator (2–6 training days per week).

`recommended_schedule` has 7 entries (Mon–Sun); each is a workout `day_name`
or REST. `workouts` lists sessions in schedule order.

Each slot: P / S / A(pattern, h=..., s=...):
- P = primary, S = secondary, A = accessory: which `Exercise.exercise_role`
  the generator picks for the slot,
- h = hypertrophy, s = strength: (sets, reps_min, reps_max, rir, rest_sec).
Beginners get the same values without RIR.

Rep ranges follow Helms et al.: each range lies in one of their bands
(1-6, 6-12, 12-20 reps) and 2/3-3/4 of the sets fall in 6-12 reps for
hypertrophy and in 1-6 reps for strength. `s=None` leaves an accessory out
of strength plans (4-6 days have fewer accessories, so the heavy share holds).

Edit the templates in this folder, one file per number of training days:
days_2_fbw.py, days_3_fbw.py, days_4_upper_lower.py, days_5_upper_lower_ppl.py,
days_6_ppl.py. Patterns and the P / S / A helpers live in slots.py.
"""
from . import (
    days_2_fbw,
    days_3_fbw,
    days_4_upper_lower,
    days_5_upper_lower_ppl,
    days_6_ppl,
)
from .slots import (  # noqa: F401  (re-exported for the generator)
    ACCESSORY,
    CORE,
    CORE_TIMED,
    DEFAULT_TRAINING_DAYS,
    HYPERTROPHY,
    PRIMARY,
    REST,
    SECONDARY,
    SLOT_PATTERN_SOURCES,
    SLOT_ROLES,
    STRENGTH,
    slots_for_goal,
)

SPLIT_TEMPLATES = {
    2: days_2_fbw.TEMPLATE,
    3: days_3_fbw.TEMPLATE,
    4: days_4_upper_lower.TEMPLATE,
    5: days_5_upper_lower_ppl.TEMPLATE,
    6: days_6_ppl.TEMPLATE,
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
