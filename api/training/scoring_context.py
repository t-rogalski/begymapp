"""What the exercises picked so far mean for the next slot of the same plan."""
from dataclasses import dataclass, field

from fitness.models import Exercise

JOINTS = ('joint_shoulder', 'joint_elbow', 'joint_knee', 'joint_lower_back')
MAX_JOINT_STRESS = 3
MAX_AXIAL_LOAD = 3


def primary_muscles(exercise):
    """Names of the muscles the exercise trains directly."""
    return {
        link.muscle.name for link in exercise.muscle_weights.all()
        if link.weight >= Exercise.PRIMARY_WEIGHT_THRESHOLD
    }


@dataclass
class ScoringContext:
    """Picks of the current session (`*_today`) and of the whole plan.

    Call `start_session` before each workout and `add` after each pick.
    """
    injured_joints: tuple = ()  # `Exercise` joint fields, fixed for the plan
    used_in_plan: set = field(default_factory=set)  # exercise ids
    used_today: set = field(default_factory=set)
    heavy_axial_today: int = 0  # exercises with the maximum axial load
    stretched_today: set = field(default_factory=set)  # muscles trained stretched
    # Joint -> primary muscles of the exercises that put the maximum stress on
    # it. A joint without such an exercise has no entry.
    strained_joints: dict = field(default_factory=dict)  # earlier sessions only
    strained_today: dict = field(default_factory=dict)

    def start_session(self):
        for joint, muscles in self.strained_today.items():
            self.strained_joints.setdefault(joint, set()).update(muscles)
        self.strained_today = {}
        self.used_today = set()
        self.heavy_axial_today = 0
        self.stretched_today = set()

    def add(self, exercise):
        self.used_in_plan.add(exercise.id)
        self.used_today.add(exercise.id)
        muscles = primary_muscles(exercise)
        if exercise.axial_load == MAX_AXIAL_LOAD:
            self.heavy_axial_today += 1
        if exercise.length_bias == Exercise.LengthBias.STRETCHED:
            self.stretched_today |= muscles
        for joint in JOINTS:
            if getattr(exercise, joint) == MAX_JOINT_STRESS:
                self.strained_today.setdefault(joint, set()).update(muscles)
