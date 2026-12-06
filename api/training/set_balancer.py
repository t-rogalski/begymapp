"""Raise generated sets until directly trained muscles reach the weekly target.

Runs after exercises are selected, so it counts the real muscle weights of
the chosen exercises with the same rules as the volume heatmap (direct set
= 1, indirect = 0.5). One set at a time is added to a slot that trains the
lacking muscle directly, never pushing any muscle over its per-session or
weekly maximum and never above MAX_SLOT_SETS. With
`grow_accessories=False` (strength) accessory slots keep their table sets:
only compounds are raised, and they still count towards every muscle.
"""
from collections import defaultdict

from .split_templates import ACCESSORY
from .volume.volume_targets import VolumeTargets

MAX_SLOT_SETS = 5
PRESCRIPTION_KEYS = ('prescription', 'rep_prescription', 'time_prescription')


def exercise_weights(exercise):
    return {link.muscle.name: float(link.weight) for link in exercise.muscle_weights.all()}


def balance_weekly_sets(days, targets=None, weights_of=exercise_weights,
                        grow_accessories=True):
    """Mutates `days` (generator output) in place; returns the number of sets added."""
    targets = targets or VolumeTargets.for_profile()
    slots = [
        (day_index, slot, weights_of(slot['selected_exercise']['exercise']))
        for day_index, day in enumerate(days)
        for slot in day['slots']
        if slot['selected_exercise']
    ]
    added = 0
    while (choice := _next_slot(slots, targets, grow_accessories)) is not None:
        for key in PRESCRIPTION_KEYS:
            if choice.get(key):
                choice[key]['sets'] += 1
        added += 1
    return added


def _next_slot(slots, targets, grow_accessories):
    per_session = _volume(slots, targets)
    weekly = {muscle: sum(days.values()) for muscle, days in per_session.items()}
    lacking = sorted(
        (
            (weekly.get(muscle, 0) - target.weekly_min, muscle)
            for muscle, target in targets.muscles.items()
            if weekly.get(muscle, 0) < target.weekly_min
        ),
    )
    for _, muscle in lacking:
        candidates = [
            (slot['prescription']['sets'], -slot['order'], index)
            for index, (day_index, slot, weights) in enumerate(slots)
            if targets.is_direct(weights.get(muscle, 0))
            and (grow_accessories or slot.get('role') != ACCESSORY)
            and slot['prescription']['sets'] < MAX_SLOT_SETS
            and _fits(day_index, weights, per_session, weekly, targets)
        ]
        if candidates:
            return slots[min(candidates)[2]][1]
    return None


def _volume(slots, targets):
    per_session = defaultdict(lambda: defaultdict(float))
    for day_index, slot, weights in slots:
        for muscle, weight in weights.items():
            value = _set_value(weight, targets)
            per_session[muscle][day_index] += slot['prescription']['sets'] * value
    return per_session


def _fits(day_index, weights, per_session, weekly, targets):
    """One more set must keep every trained muscle within its maxima."""
    for muscle, weight in weights.items():
        target = targets.for_muscle(muscle)
        if target is None:
            continue
        value = _set_value(weight, targets)
        if per_session[muscle][day_index] + value > target.session_max:
            return False
        if weekly.get(muscle, 0) + value > target.weekly_max:
            return False
    return True


def _set_value(weight, targets):
    direct = targets.is_direct(weight)
    return targets.direct_set_value if direct else targets.indirect_set_value
