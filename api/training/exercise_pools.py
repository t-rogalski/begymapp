"""Which exercises may fill a template slot: equipment, injuries and fallbacks."""
from fitness.models import Equipment, Exercise

from .injuries import aggravates_injury, is_joint_friendly
from .split_templates import ACCESSORY, PRIMARY, SECONDARY, source_patterns
from .split_templates.slots import (
    BACK, BICEPS, CHEST, H_PULL, H_PUSH, HAMS, HINGE, LATERAL, QUADS, REAR_DELT,
    SQUAT, TRICEPS, V_PULL, V_PUSH,
)

ALWAYS_AVAILABLE = (Equipment.BODYWEIGHT, Equipment.RESISTANCE_BAND)

# Where to look, in order, when the slot's own role has too few exercises.
FALLBACK_ROLES = {
    PRIMARY: (SECONDARY, ACCESSORY),
    SECONDARY: (PRIMARY, ACCESSORY),
    ACCESSORY: (SECONDARY, PRIMARY),
}

# Slot pattern -> patterns that stand in for it, in order, when the available
# equipment leaves it without exercises (e.g. no bar or cable for a pulldown).
SUBSTITUTE_PATTERNS = {
    V_PULL: (H_PULL,),
    BACK: (V_PULL, H_PULL),
    BICEPS: (V_PULL, H_PULL),
    REAR_DELT: (H_PULL,),
    CHEST: (H_PUSH,),
    TRICEPS: (H_PUSH, V_PUSH),
    LATERAL: (V_PUSH, H_PUSH),
    QUADS: (SQUAT,),
    HAMS: (HINGE,),
}


def load_candidates(workouts, available_equipment=None):
    """Group exercises by slot pattern, substitutes included (one DB query).

    Bodyweight and resistance band exercises are always added to the chosen
    equipment (every user is assumed to own a band). `None` means no equipment
    limit. The API never passes an empty list (see
    generator_serializers.py).
    """
    patterns = {slot['pattern'] for workout in workouts for slot in workout['slots']}
    patterns |= {
        substitute for pattern in patterns
        for substitute in SUBSTITUTE_PATTERNS.get(pattern, ())
    }
    sources = {pattern: source_patterns(pattern) for pattern in patterns}
    by_db_pattern = {db_pattern: [] for group in sources.values() for db_pattern in group}

    exercises = Exercise.objects.filter(movement_pattern__in=by_db_pattern)
    if available_equipment is not None:
        exercises = exercises.filter(
            equipment__in={*available_equipment, *ALWAYS_AVAILABLE},
        )
    for exercise in exercises.prefetch_related('muscle_weights__muscle').order_by('name'):
        by_db_pattern[exercise.movement_pattern].append(exercise)

    return {
        pattern: [exercise for db_pattern in group for exercise in by_db_pattern[db_pattern]]
        for pattern, group in sources.items()
    }


def find_pools(slot, candidates, context):
    """Return the first non-empty (preferred, fallback) pools for a slot.

    Tried in order, for the slot's pattern and then for its substitutes:
    exercises new to the plan, then ones used only on other days. Exercises
    that aggravate an injury come back only when all of that finds nothing.
    """
    patterns = (slot['pattern'], *SUBSTITUTE_PATTERNS.get(slot['pattern'], ()))
    for injuries_respected in (True, False):
        for pattern in patterns:
            exercises = [
                exercise for exercise in candidates.get(pattern, ())
                if not (injuries_respected
                        and aggravates_injury(exercise, context.injured_joints))
            ]
            for used in (context.used_in_plan, context.used_today):
                pools = role_pools(exercises, slot['role'], used)
                if any(pools):
                    return pools
    return [], []


def protect_injured_joints(slot, preferred, fallback, injured_joints):
    """Return (preferred, fallback, protective) for a primary slot of an injured user.

    When every primary exercise stresses an injured joint (2+), the slot turns
    protective: the secondary exercises of the pattern join the pick, and the
    scorer drops the equipment and main-lift bonuses (see exercise_scoring.py).
    """
    protective = bool(
        slot['role'] == PRIMARY and injured_joints and preferred
        and not any(is_joint_friendly(exercise, injured_joints) for exercise in preferred)
    )
    if protective and fallback and fallback[0].exercise_role == SECONDARY:
        return [*preferred, *fallback], [], True
    return preferred, fallback, protective


def role_pools(exercises, role, exclude=()):
    """Return (preferred, fallback) exercise lists for a slot.

    `preferred` holds exercises whose role matches the slot. `fallback` holds
    the nearest other role that has any (see FALLBACK_ROLES), used only to
    fill the alternatives (or the pick, when `preferred` is empty).
    """
    by_role = {PRIMARY: [], SECONDARY: [], ACCESSORY: []}
    for exercise in exercises:
        if exercise.id not in exclude:
            by_role[exercise.exercise_role].append(exercise)
    fallback = next((by_role[other] for other in FALLBACK_ROLES[role] if by_role[other]), [])
    return by_role[role], fallback
