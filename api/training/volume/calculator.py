"""Pure plan -> volume-per-muscle calculation (no ORM, no generator)."""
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
    """Counts weighted reps per muscle per session and rates them.

    reps(slot, muscle) = sets x min(avg(reps_min, reps_max), cap) x weight
    """

    def __init__(self, targets=None):
        self.targets = targets or VolumeTargets.for_profile()

    def calculate(self, sessions, muscle_groups):
        """`sessions`: SessionInput list in weekly order (each done once a week).

        `muscle_groups`: ordered {muscle: group}; defines which muscles are
        reported and in what order.
        """
        session_reps = defaultdict(lambda: defaultdict(float))
        contributions = defaultdict(lambda: defaultdict(float))
        exercise_names = {}

        for session in sessions:
            for slot in session.slots:
                exercise_names[slot.exercise_id] = slot.exercise_name
                counted = slot.sets * self.reps_per_set(slot)
                for muscle, weight in slot.muscle_weights.items():
                    reps = counted * float(weight)
                    session_reps[muscle][session.id] += reps
                    contributions[muscle][slot.exercise_id] += reps

        muscles = {}
        warnings = []
        for muscle, group in muscle_groups.items():
            target = self.targets.for_muscle(muscle)
            if target is None:
                continue
            volume = self._muscle_volume(
                muscle,
                group,
                target,
                [session_reps[muscle][session.id] for session in sessions],
                sessions,
                contributions[muscle],
                exercise_names,
            )
            muscles[muscle] = volume
            warnings.extend(muscle_warnings(volume, sessions))

        return PlanVolume(
            sessions=[SessionRef(session.id, session.name) for session in sessions],
            muscles=muscles,
            warnings=warnings,
        )

    def reps_per_set(self, slot):
        reps = (slot.reps_min + slot.reps_max) / 2
        if slot.loading_scheme == 'time':
            reps /= self.targets.seconds_per_rep
        cap = self.targets.max_counted_reps_per_set
        return reps if cap is None else min(reps, cap)

    def _muscle_volume(self, muscle, group, target, reps_by_session, sessions,
                       contributions, exercise_names):
        threshold = self.targets.min_reps_to_count_session
        per_session = [
            SessionVolume(
                session_id=session.id,
                reps=round(reps, 1),
                status=_rate(reps, target.session_min, target.session_max),
                intensity=round(reps / target.session_ideal, 2)
                if target.session_ideal else 0.0,
                trained=reps >= threshold,
            )
            for session, reps in zip(sessions, reps_by_session, strict=True)
        ]
        trained = [reps for reps in reps_by_session if reps >= threshold]
        return MuscleVolume(
            muscle=muscle,
            group=group,
            weekly_reps=round(sum(reps_by_session), 1),
            frequency=len(trained),
            status=_weekly_status(trained, reps_by_session, target),
            per_session=per_session,
            target=target,
            contributions=sorted(
                (
                    MuscleContribution(exercise_id, exercise_names[exercise_id], round(reps, 1))
                    for exercise_id, reps in contributions.items()
                    if reps > 0
                ),
                key=lambda contribution: contribution.reps,
                reverse=True,
            ),
        )


def _rate(reps, minimum, maximum):
    if reps < minimum:
        return VolumeStatus.LOW
    if reps > maximum:
        return VolumeStatus.HIGH
    return VolumeStatus.OK


def _weekly_status(trained, reps_by_session, target):
    """Low wins over high: missing stimulus is the bigger problem."""
    average = sum(trained) / len(trained) if trained else 0.0
    if len(trained) < target.freq_min or average < target.session_min:
        return VolumeStatus.LOW
    if len(trained) > target.freq_max or any(
        reps > target.session_max for reps in reps_by_session
    ):
        return VolumeStatus.HIGH
    return VolumeStatus.OK
