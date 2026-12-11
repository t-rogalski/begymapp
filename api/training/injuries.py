"""How the user's injuries limit exercises (every goal and slot).

Maximum stress on an injured joint rules an exercise out; lower stress costs
points. An injury matters more than the bonus for a main lift, so strength
primary slots are not exempt.
"""
from fitness.models import Injury

from .context_points import SFR_STEP
from .scoring_context import MAX_JOINT_STRESS

INJURY_JOINTS = {injury.value: f'joint_{injury.value}' for injury in Injury}

# Joint stress -> penalty for each matching injury. The maximum only matters
# when a slot has nothing safer (see exercise_pools.find_pools).
INJURY_PENALTIES = {
    1: 0.5 * SFR_STEP,
    2: 1.5 * SFR_STEP,
    MAX_JOINT_STRESS: 2.5 * SFR_STEP,
}


def injured_joints(injuries):
    """`Exercise` joint fields for the given injuries; unknown ones are ignored."""
    return tuple(joint for injury, joint in INJURY_JOINTS.items() if injury in injuries)


def aggravates_injury(exercise, joints):
    return any(getattr(exercise, joint) == MAX_JOINT_STRESS for joint in joints)


def is_joint_friendly(exercise, joints):
    """No more than low stress (1) on any injured joint."""
    return all(getattr(exercise, joint) < 2 for joint in joints)


def injury_penalty(exercise, joints):
    return sum(INJURY_PENALTIES.get(getattr(exercise, joint), 0) for joint in joints)
