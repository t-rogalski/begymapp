"""Weekly volume targets, counted in fractional SETS per muscle.

A set counts fully for a muscle the exercise trains as prime mover
(weight >= DIRECT_WEIGHT_THRESHOLD) and as INDIRECT_SET_VALUE for a
synergist / stabiliser (e.g. triceps on a bench press). The numbers live
in target_table.py, one table per training goal.
"""
from dataclasses import dataclass, field
from types import MappingProxyType

from fitness.models import Exercise

from .target_table import DEFAULT_GOAL, GOALS, level_key, relevant_days, targets_for

DIRECT_WEIGHT_THRESHOLD = Exercise.PRIMARY_WEIGHT_THRESHOLD
DIRECT_SET_VALUE = 1.0
INDIRECT_SET_VALUE = 0.5
# A session counts as training a muscle from this many effective sets.
MIN_SETS_TO_COUNT_SESSION = 2


@dataclass(frozen=True)
class MuscleTarget:
    weekly_min: float
    weekly_ideal: float
    weekly_max: float
    session_min: float
    session_ideal: float
    session_max: float
    freq_min: int
    freq_max: int

    @classmethod
    def from_config(cls, config):
        return cls(*config['weekly'], *config['session'], *config['freq'])


def _frozen(config):
    return MappingProxyType({name: MuscleTarget.from_config(cfg) for name, cfg in config.items()})


@dataclass(frozen=True)
class VolumeTargets:
    muscles: MappingProxyType = field(default_factory=lambda: MappingProxyType({}))
    goal: str = DEFAULT_GOAL
    direct_weight_threshold: float = DIRECT_WEIGHT_THRESHOLD
    direct_set_value: float = DIRECT_SET_VALUE
    indirect_set_value: float = INDIRECT_SET_VALUE
    min_sets_to_count_session: float = MIN_SETS_TO_COUNT_SESSION

    @classmethod
    def for_goal(cls, goal=DEFAULT_GOAL, training_days=None, level=None, **overrides):
        """Targets for a goal; 2 training days lower the minimums, 2-3 days
        make calves optional and intermediate+ levels raise the minimums
        (see target_table.py)."""
        goal = goal if goal in GOALS else DEFAULT_GOAL
        muscles = targets_for(goal, relevant_days(training_days), level_key(level))
        return cls(muscles=_frozen(muscles), goal=goal, **overrides)

    def for_muscle(self, muscle):
        return self.muscles.get(muscle)

    def is_direct(self, weight):
        return weight >= self.direct_weight_threshold

    def set_value(self, weight):
        return self.direct_set_value if self.is_direct(weight) else self.indirect_set_value
