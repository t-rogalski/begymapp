"""Pick the exercise pool for a template slot by its role."""
from .split_templates import ACCESSORY, PRIMARY, SECONDARY

# Where to look when the slot's own role has too few exercises.
FALLBACK_ROLES = {
    PRIMARY: (SECONDARY,),
    SECONDARY: (PRIMARY,),
    ACCESSORY: (),
}
MIN_POOL = 3


def role_pools(exercises, role, exclude=()):
    """Return (preferred, fallback) exercise lists for a slot.

    `preferred` holds exercises whose role matches the slot. `fallback`
    holds the adjacent role (primary <-> secondary), used only to fill
    the alternatives (or the pick, when `preferred` is empty). If both
    are empty, any remaining exercise of the pattern is used.
    """
    available = [exercise for exercise in exercises if exercise.id not in exclude]
    preferred = [exercise for exercise in available if exercise.exercise_role == role]
    fallback_roles = FALLBACK_ROLES.get(role, ())
    fallback = [
        exercise for exercise in available if exercise.exercise_role in fallback_roles
    ]
    if not preferred and not fallback:
        fallback = available
    return preferred, fallback
