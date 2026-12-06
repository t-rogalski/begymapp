"""Weekly volume targets, counted in REPS per muscle per session.

Based on Eric Helms (The Muscle and Strength Pyramid): ~40-70 reps per muscle
group per session, 2-3 sessions per week. Values are a starting point meant
for calibration. Profiles are keyed by experience level so level/goal
specific targets can be added later; only `intermediate` exists today.
"""
from dataclasses import dataclass, field
from types import MappingProxyType

# A session counts as training a muscle from this many (weighted) reps.
MIN_REPS_TO_COUNT_SESSION = 15
# Cap of reps counted per set so high-rep sets don't inflate volume (None = off).
MAX_COUNTED_REPS_PER_SET = 12
# Timed sets (loading_scheme == 'time') are converted: seconds / this = reps.
SECONDS_PER_REP = 3

DIRECT = {'session': (40, 55, 70), 'freq': (2, 3)}
INDIRECT = {'session': (0, 15, 40), 'freq': (0, 3)}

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
    session_min: float
    session_ideal: float
    session_max: float
    freq_min: int
    freq_max: int

    @classmethod
    def from_config(cls, config):
        session_min, session_ideal, session_max = config['session']
        freq_min, freq_max = config['freq']
        return cls(session_min, session_ideal, session_max, freq_min, freq_max)


@dataclass(frozen=True)
class VolumeTargets:
    muscles: MappingProxyType = field(default_factory=lambda: MappingProxyType({}))
    min_reps_to_count_session: float = MIN_REPS_TO_COUNT_SESSION
    max_counted_reps_per_set: float | None = MAX_COUNTED_REPS_PER_SET
    seconds_per_rep: float = SECONDS_PER_REP

    @classmethod
    def for_profile(cls, profile=DEFAULT_PROFILE, **overrides):
        config = TARGET_PROFILES.get(profile, TARGET_PROFILES[DEFAULT_PROFILE])
        muscles = {name: MuscleTarget.from_config(cfg) for name, cfg in config.items()}
        return cls(muscles=MappingProxyType(muscles), **overrides)

    def for_muscle(self, muscle):
        return self.muscles.get(muscle)
