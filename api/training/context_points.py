"""Score points that depend on the exercises already picked for the plan.

- Axial load (every goal and slot): one maximally loaded exercise per session.
- Joint stress (all slots except strength primary): avoid maximum stress and,
  across the week, relieve the joints strained in earlier sessions.
- Length bias (hypertrophy only): train a muscle stretched first, then in
  another range within the same session.

All values are fractions of `SFR_STEP`, so they keep their proportion to SFR.
"""
from fitness.models import Exercise

from .scoring_context import JOINTS, MAX_AXIAL_LOAD, MAX_JOINT_STRESS, primary_muscles
from .split_templates import HYPERTROPHY, PRIMARY, STRENGTH

SFR_STEP = 20  # points per SFR level (1-5)

REPEATED_AXIAL_PENALTY = 1.25 * SFR_STEP  # outweighs one SFR level

JOINT_STRESS_PENALTY = 0.3 * SFR_STEP
REPEATED_JOINT_PENALTY = 0.3 * SFR_STEP
JOINT_RELIEF_BONUS = 0.25 * SFR_STEP
LOW_JOINT_STRESS = 1

LENGTH_BONUS = 0.25 * SFR_STEP
REPEATED_STRETCH_PENALTY = 0.15 * SFR_STEP


def context_points(exercise, *, goal, role, context):
    """Points to add to the base score of `exercise` (may be negative)."""
    points = _axial_points(exercise, context)
    if _joints_matter(goal, role):
        points += _joint_points(exercise, context)
    if goal == HYPERTROPHY:
        points += _length_points(exercise, context)
    return points


def max_context_points(goal, role):
    """Highest usual bonus, used to keep scores on the 0-100 scale."""
    return (
        (JOINT_RELIEF_BONUS if _joints_matter(goal, role) else 0)
        + (LENGTH_BONUS if goal == HYPERTROPHY else 0)
    )


def _joints_matter(goal, role):
    return not (goal == STRENGTH and role == PRIMARY)


def _axial_points(exercise, context):
    if exercise.axial_load == MAX_AXIAL_LOAD and context.heavy_axial_today:
        return -REPEATED_AXIAL_PENALTY
    return 0


def _joint_points(exercise, context):
    points = 0
    if max(getattr(exercise, joint) for joint in JOINTS) == MAX_JOINT_STRESS:
        points -= JOINT_STRESS_PENALTY
    for joint, strained_muscles in context.strained_joints.items():
        stress = getattr(exercise, joint)
        if stress == MAX_JOINT_STRESS:
            points -= REPEATED_JOINT_PENALTY
        elif stress <= LOW_JOINT_STRESS and primary_muscles(exercise) & strained_muscles:
            points += JOINT_RELIEF_BONUS
    return points


def _length_points(exercise, context):
    is_stretched = exercise.length_bias == Exercise.LengthBias.STRETCHED
    if context.stretched_today and primary_muscles(exercise) & context.stretched_today:
        return -REPEATED_STRETCH_PENALTY if is_stretched else LENGTH_BONUS
    return LENGTH_BONUS if is_stretched else 0
