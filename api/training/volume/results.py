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
    sets: float
    status: str
    intensity: float
    trained: bool


@dataclass(frozen=True)
class MuscleContribution:
    exercise_id: int
    name: str
    sets: float
    direct: bool


@dataclass(frozen=True)
class MuscleVolume:
    muscle: str
    group: str
    weekly_sets: float
    direct_sets: float
    indirect_sets: float
    frequency: int
    status: str
    per_session: list[SessionVolume]
    target: MuscleTarget
    contributions: list[MuscleContribution]


@dataclass(frozen=True)
class GroupVolume:
    """A muscle group rated as a whole (each exercise counted once)."""
    group: str
    weekly_sets: float
    frequency: int
    status: str
    per_session: list[SessionVolume]
    target: MuscleTarget


@dataclass(frozen=True)
class VolumeWarning:
    code: str
    muscle: str
    message: str


@dataclass(frozen=True)
class PlanVolume:
    sessions: list[SessionRef]
    goal: str = ''
    muscles: dict[str, MuscleVolume] = field(default_factory=dict)
    groups: dict[str, GroupVolume] = field(default_factory=dict)
    warnings: list[VolumeWarning] = field(default_factory=list)
