"""Weekly view of a split template used to vary prescriptions per occurrence.

For every slot it decides the role (main / secondary / isolation / core),
and the variant (anchor / light / base).
"""
from collections import defaultdict
from typing import NamedTuple

from .prescription_rules import (
    ANCHOR, BASE, CORE, ISOLATION, LIGHT, MAIN, SECONDARY,
)
from .split_templates import (
    BACK, BICEPS, CALVES, CHEST, CORE as CORE_PATTERN, H_PULL, H_PUSH, HAMS,
    HINGE, LATERAL, QUADS, SQUAT, TRICEPS, V_PULL, V_PUSH,
    PRIMARY as PRIMARY_SLOT, SECONDARY as SECONDARY_SLOT,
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


class SlotContext(NamedTuple):
    pattern: str
    role: str
    variant: str

    @property
    def high_fatigue(self):
        return self.pattern in HIGH_FATIGUE_PATTERNS


def slot_role(slot):
    """Prescription role from the template's slot role."""
    if slot['pattern'] == CORE_PATTERN:
        return CORE
    return {PRIMARY_SLOT: MAIN, SECONDARY_SLOT: SECONDARY}.get(slot['role'], ISOLATION)


def build_week_context(template):
    """{(workout_index, order): SlotContext} for every slot of the template."""
    slots = [
        (index, slot['order'], slot['pattern'], slot_role(slot))
        for index, workout in enumerate(template['workouts'])
        for slot in workout['slots']
    ]
    variants = _variants(slots)
    return {
        (index, order): SlotContext(
            pattern=pattern,
            role=role,
            variant=variants.get((index, order), BASE),
        )
        for index, order, pattern, role in slots
    }


def _variants(slots):
    """Anchor: the first primary-slot occurrence of each compound pattern.

    Light: the last occurrence of a compound pattern trained at least twice,
    when that slot is a secondary one; and the last isolation of a muscle with no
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
        if mains:
            variants[mains[0]] = ANCHOR
        last_key, last_role = entries[-1]
        if len(entries) >= 2 and last_role == SECONDARY:
            variants[last_key] = LIGHT
    for muscle, keys in isolations.items():
        if len(keys) >= 2 and muscle not in compound_muscles:
            variants[keys[-1]] = LIGHT
    return variants
