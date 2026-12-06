"""Weekly volume targets, counted in SETS per muscle.

~10-20 effective sets per muscle per week spread over 2-3 sessions, with
no more than ~10 per session (beyond that sets add fatigue, not growth).

A set counts fully for a muscle the exercise trains directly (weight >=
DIRECT_WEIGHT_THRESHOLD) and as INDIRECT_SET_VALUE for a muscle it only
assists with (e.g. triceps on a bench press). Profiles are keyed by
experience level; only `intermediate` exists today.
"""
from dataclasses import dataclass, field
from types import MappingProxyType

from fitness.models import Exercise

DIRECT_WEIGHT_THRESHOLD = Exercise.PRIMARY_WEIGHT_THRESHOLD
DIRECT_SET_VALUE = 1.0
INDIRECT_SET_VALUE = 0.5
# A session counts as training a muscle from this many effective sets.
MIN_SETS_TO_COUNT_SESSION = 2

# Muscles that get their own exercises: 10-20 sets a week, 2-3 sessions.
DIRECT = {'weekly': (10, 15, 20), 'session': (3, 6, 10), 'freq': (2, 3)}
# Muscles trained only as helpers: never "low", capped like the others.
INDIRECT = {'weekly': (0, 6, 20), 'session': (0, 3, 10), 'freq': (0, 3)}

DIRECT_MUSCLES = (
    'chest', 'lats', 'upper_back', 'quads', 'hamstrings', 'glutes',
    'lateral_delt', 'rear_delt', 'biceps', 'triceps', 'calves', 'abs',
)
INDIRECT_MUSCLES = ('front_delt', 'lower_back', 'forearms', 'traps', 'adductors')

TARGET_PROFILES = {
    'intermediate': {
        **{muscle: DIRECT for muscle in DIRECT_MUSCLES},
        **{muscle: INDIRECT for muscle in INDIRECT_MUSCLES},
    },
}
DEFAULT_PROFILE = 'intermediate'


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


@dataclass(frozen=True)
class VolumeTargets:
    muscles: MappingProxyType = field(default_factory=lambda: MappingProxyType({}))
    direct_weight_threshold: float = DIRECT_WEIGHT_THRESHOLD
    direct_set_value: float = DIRECT_SET_VALUE
    indirect_set_value: float = INDIRECT_SET_VALUE
    min_sets_to_count_session: float = MIN_SETS_TO_COUNT_SESSION

    @classmethod
    def for_profile(cls, profile=DEFAULT_PROFILE, **overrides):
        config = TARGET_PROFILES.get(profile, TARGET_PROFILES[DEFAULT_PROFILE])
        muscles = {name: MuscleTarget.from_config(cfg) for name, cfg in config.items()}
        return cls(muscles=MappingProxyType(muscles), **overrides)

    def for_muscle(self, muscle):
        return self.muscles.get(muscle)

    def is_direct(self, weight):
        return weight >= self.direct_weight_threshold
