"""Plain data types for the volume calculator (input and output)."""
from dataclasses import dataclass, field
from typing import Mapping

from .volume_targets import MuscleTarget


class VolumeStatus:
    LOW = 'low'
    OK = 'ok'
    HIGH = 'high'


class WarningCode:
    FREQUENCY_LOW = 'FREQUENCY_LOW'
    FREQUENCY_HIGH = 'FREQUENCY_HIGH'
    VOLUME_LOW = 'VOLUME_LOW'
    VOLUME_HIGH = 'VOLUME_HIGH'


@dataclass(frozen=True)
class SlotInput:
    exercise_id: int
    exercise_name: str
    sets: int
    reps_min: int
    reps_max: int
    loading_scheme: str
    muscle_weights: Mapping[str, float]


@dataclass(frozen=True)
class SessionInput:
    id: int
    name: str
    slots: tuple[SlotInput, ...] = ()


@dataclass(frozen=True)
class SessionRef:
    id: int
    name: str


@dataclass(frozen=True)
class SessionVolume:
    session_id: int
    reps: float
    status: str
    intensity: float
    trained: bool


@dataclass(frozen=True)
class MuscleContribution:
    exercise_id: int
    name: str
    reps: float


@dataclass(frozen=True)
class MuscleVolume:
    muscle: str
    group: str
    weekly_reps: float
    frequency: int
    status: str
    per_session: list[SessionVolume]
    target: MuscleTarget
    contributions: list[MuscleContribution]


@dataclass(frozen=True)
class VolumeWarning:
    code: str
    muscle: str
    message: str


@dataclass(frozen=True)
class PlanVolume:
    sessions: list[SessionRef]
    muscles: dict[str, MuscleVolume] = field(default_factory=dict)
    warnings: list[VolumeWarning] = field(default_factory=list)
