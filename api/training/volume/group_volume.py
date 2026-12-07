"""Volume of a whole muscle group without double counting.

A row works lats and upper back at once: summing their rows would count
its 3 sets as 6 for "back". Here an exercise counts once for the group,
with the highest set value among the group's counted muscles:

    group_sets(slot) = slot.sets x max(set_value(weight) for counted muscles)

`lower_back` (erectors) is left out: it belongs to hinges, not to pulling.
"""
from .results import GroupVolume
from .session_rating import rate_session, weekly_status

GROUP_MUSCLES = {
    'back': ('lats', 'upper_back', 'traps'),
}


def group_volumes(sessions, targets):
    """{group: GroupVolume} for every group that has a target."""
    volumes = {}
    for group, muscles in GROUP_MUSCLES.items():
        target = targets.for_group(group)
        if target is None:
            continue
        sets_by_session = [_session_sets(session, muscles, targets) for session in sessions]
        volumes[group] = _group_volume(group, target, sessions, sets_by_session, targets)
    return volumes


def _session_sets(session, muscles, targets):
    total = 0.0
    for slot in session.slots:
        values = [
            targets.set_value(float(slot.muscle_weights[muscle]))
            for muscle in muscles
            if muscle in slot.muscle_weights
        ]
        if values:
            total += slot.sets * max(values)
    return total


def _group_volume(group, target, sessions, sets_by_session, targets):
    threshold = targets.min_sets_to_count_session
    weekly = sum(sets_by_session)
    frequency = sum(1 for sets in sets_by_session if sets >= threshold)
    return GroupVolume(
        group=group,
        weekly_sets=round(weekly, 1),
        frequency=frequency,
        status=weekly_status(weekly, frequency, sets_by_session, target),
        per_session=[
            rate_session(session.id, sets, target, threshold)
            for session, sets in zip(sessions, sets_by_session, strict=True)
        ],
        target=target,
    )

