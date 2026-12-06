"""Weekly view of a split template used to vary prescriptions per occurrence.

For every slot it decides the role (main / secondary / isolation / core),
the variant (anchor / light / base) and how often the slot's primary muscle
is trained in the week.
"""
from collections import defaultdict
from typing import NamedTuple

from .prescription_rules import (
    ANCHOR, BASE, CORE, ISOLATION, LIGHT, MAIN, SECONDARY,
)
from .split_templates import (
    BACK, BICEPS, CALVES, CHEST, CORE as CORE_PATTERN, H_PULL, H_PUSH, HAMS,
    HINGE, LATERAL, QUADS, SQUAT, TRICEPS, V_PULL, V_PUSH,
)

PRIMARY_MUSCLE = {
    SQUAT: 'quads', QUADS: 'quads',
    HINGE: 'hamstrings', HAMS: 'hamstrings',
    H_PUSH: 'chest', CHEST: 'chest',
    V_PUSH: 'front_delt',
    H_PULL: 'upper_back',
    V_PULL: 'lats', BACK: 'lats',
    LATERAL: 'lateral_delt',
    BICEPS: 'biceps',
    TRICEPS: 'triceps',
    CALVES: 'calves',
    CORE_PATTERN: 'abs',
}
HIGH_FATIGUE_PATTERNS = frozenset({SQUAT, HINGE})
MAIN_MAX_ORDER = 2


class SlotContext(NamedTuple):
    pattern: str
    role: str
    variant: str
    frequency: int

    @property
    def high_fatigue(self):
        return self.pattern in HIGH_FATIGUE_PATTERNS


def slot_role(order, pattern):
    if pattern == CORE_PATTERN:
        return CORE
    if pattern == CALVES or pattern.startswith('isolation_'):
        return ISOLATION
    return MAIN if order <= MAIN_MAX_ORDER else SECONDARY


def build_week_context(template):
    """{(workout_index, order): SlotContext} for every slot of the template."""
    slots = [
        (index, slot['order'], slot['pattern'], slot_role(slot['order'], slot['pattern']))
        for index, workout in enumerate(template['workouts'])
        for slot in workout['slots']
    ]
    frequency = _muscle_frequency(slots)
    variants = _variants(slots)
    return {
        (index, order): SlotContext(
            pattern=pattern,
            role=role,
            variant=variants.get((index, order), BASE),
            frequency=frequency[PRIMARY_MUSCLE[pattern]],
        )
        for index, order, pattern, role in slots
    }


def _muscle_frequency(slots):
    sessions = defaultdict(set)
    for index, _, pattern, _ in slots:
        sessions[PRIMARY_MUSCLE[pattern]].add(index)
    return {muscle: len(indexes) for muscle, indexes in sessions.items()}


def _variants(slots):
    """Anchor: the first main occurrence of each compound pattern in the week
    (or its first occurrence when it never sits at order 1–2).

    Light: the last occurrence of a compound pattern trained at least twice,
    when it sits at order >= 3; and the last isolation of a muscle with no
    compound of its own in the template, trained by two or more isolations
    (muscles with a compound already get their heavy/light share there).
    """
    variants = {}
    occurrences = defaultdict(list)
    isolations = defaultdict(list)
    for index, order, pattern, role in slots:
        key = (index, order)
        if role in (MAIN, SECONDARY):
            occurrences[pattern].append((key, role))
        elif role == ISOLATION:
            isolations[PRIMARY_MUSCLE[pattern]].append(key)

    compound_muscles = {PRIMARY_MUSCLE[pattern] for pattern in occurrences}
    for entries in occurrences.values():
        mains = [key for key, role in entries if role == MAIN]
        variants[mains[0] if mains else entries[0][0]] = ANCHOR
        last_key, last_role = entries[-1]
        if len(entries) >= 2 and last_role == SECONDARY:
            variants[last_key] = LIGHT
    for muscle, keys in isolations.items():
        if len(keys) >= 2 and muscle not in compound_muscles:
            variants[keys[-1]] = LIGHT
    return variants
