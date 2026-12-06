"""Pure plan -> sets-per-muscle calculation (no ORM, no generator)."""
from collections import defaultdict

from .results import (
    MuscleContribution,
    MuscleVolume,
    PlanVolume,
    SessionRef,
    SessionVolume,
    VolumeStatus,
)
from .volume_targets import VolumeTargets
from .volume_warnings import muscle_warnings


class VolumeCalculator:
    """Counts effective sets per muscle per session and rates them.

    sets(slot, muscle) = slot.sets x (1.0 if direct else 0.5)
    where "direct" means the exercise's weight for the muscle >= 0.75.
    """

    def __init__(self, targets=None):
        self.targets = targets or VolumeTargets.for_profile()

    def calculate(self, sessions, muscle_groups):
        """`sessions`: SessionInput list in weekly order (each done once a week).

        `muscle_groups`: ordered {muscle: group}; defines which muscles are
        reported and in what order.
        """
        session_sets = defaultdict(lambda: defaultdict(float))
        raw_sets = defaultdict(lambda: {True: 0.0, False: 0.0})
        contributions = defaultdict(dict)

        for session in sessions:
            for slot in session.slots:
                for muscle, weight in slot.muscle_weights.items():
                    direct = self.targets.is_direct(float(weight))
                    sets = slot.sets * self.set_value(direct)
                    session_sets[muscle][session.id] += sets
                    raw_sets[muscle][direct] += slot.sets
                    previous = contributions[muscle].get(slot.exercise_id)
                    contributions[muscle][slot.exercise_id] = MuscleContribution(
                        slot.exercise_id, slot.exercise_name,
                        sets + (previous.sets if previous else 0), direct,
                    )

        muscles = {}
        warnings = []
        for muscle, group in muscle_groups.items():
            target = self.targets.for_muscle(muscle)
            if target is None:
                continue
            volume = self._muscle_volume(
                muscle, group, target,
                [session_sets[muscle][session.id] for session in sessions],
                sessions, raw_sets[muscle], contributions[muscle].values(),
            )
            muscles[muscle] = volume
            warnings.extend(muscle_warnings(volume, sessions))

        return PlanVolume(
            sessions=[SessionRef(session.id, session.name) for session in sessions],
            muscles=muscles,
            warnings=warnings,
        )

    def set_value(self, direct):
        return self.targets.direct_set_value if direct else self.targets.indirect_set_value

    def _muscle_volume(self, muscle, group, target, sets_by_session, sessions,
                       raw_sets, contributions):
        threshold = self.targets.min_sets_to_count_session
        per_session = [
            SessionVolume(
                session_id=session.id,
                sets=round(sets, 1),
                status=_rate(sets, target.session_min, target.session_max),
                intensity=round(sets / target.session_ideal, 2)
                if target.session_ideal else 0.0,
                trained=sets >= threshold,
            )
            for session, sets in zip(sessions, sets_by_session, strict=True)
        ]
        weekly = sum(sets_by_session)
        frequency = sum(1 for sets in sets_by_session if sets >= threshold)
        return MuscleVolume(
            muscle=muscle,
            group=group,
            weekly_sets=round(weekly, 1),
            direct_sets=raw_sets[True],
            indirect_sets=raw_sets[False],
            frequency=frequency,
            status=_weekly_status(weekly, frequency, sets_by_session, target),
            per_session=per_session,
            target=target,
            contributions=sorted(
                (
                    MuscleContribution(c.exercise_id, c.name, round(c.sets, 1), c.direct)
                    for c in contributions if c.sets > 0
                ),
                key=lambda contribution: contribution.sets,
                reverse=True,
            ),
        )


def _rate(value, minimum, maximum):
    if value < minimum:
        return VolumeStatus.LOW
    if value > maximum:
        return VolumeStatus.HIGH
    return VolumeStatus.OK


def _weekly_status(weekly, frequency, sets_by_session, target):
    """Low wins over high: missing stimulus is the bigger problem."""
    if frequency < target.freq_min or weekly < target.weekly_min:
        return VolumeStatus.LOW
    if (frequency > target.freq_max or weekly > target.weekly_max
            or any(sets > target.session_max for sets in sets_by_session)):
        return VolumeStatus.HIGH
    return VolumeStatus.OK
