"""Per-level set counts on top of the template schemes.

Templates hold one baseline per goal; a level only moves the number of
sets (reps, RIR and rest stay as in the template). Rules stack and the
result is clamped to MIN_SETS..MAX_SETS.
- BEGINNER: weekly volume near MEV. On 4-6 days hypertrophy accessories
  with slack above the minimum lose a set. 2-3 day full-body plans and
  strength plans stay as they are (strength plans of 4-6 days already
  have fewer accessories, see the templates).
- INTERMEDIATE (and ADVANCED): weekly volume in the middle of MAV.
  Compounds with 3 sets get a 4th; accessories of muscles that would
  stay near the minimum get one more. Strength plans of 4-6 days get no
  extra accessory sets, so 2/3 of their sets stay in 1-6 reps (Helms).
"""
from typing import NamedTuple

from fitness.models import AppUser

from .split_templates.slots import (
    ACCESSORY, BICEPS, CALVES, CHEST, CORE, HAMS, HINGE, HYPERTROPHY, H_PULL,
    H_PUSH, LATERAL, PRIMARY, QUADS, REAR_DELT, SECONDARY, SQUAT, STRENGTH, TRICEPS,
    V_PULL, V_PUSH,
)

Level = AppUser.ExperienceLevel

MIN_SETS = 2
MAX_SETS = 4
GOALS = (HYPERTROPHY, STRENGTH)
COMPOUNDS = (PRIMARY, SECONDARY)


class Rule(NamedTuple):
    delta: int
    roles: tuple
    goals: tuple = GOALS
    days: tuple = (2, 3, 4, 5, 6)
    patterns: tuple = None  # None = every pattern
    skip: tuple = ()        # patterns the rule leaves alone
    from_sets: int = None   # only slots with exactly this many sets

    def applies(self, slot, goal, training_days, sets):
        return (
            slot['role'] in self.roles and goal in self.goals
            and training_days in self.days
            and (self.patterns is None or slot['pattern'] in self.patterns)
            and slot['pattern'] not in self.skip
            and (self.from_sets is None or sets == self.from_sets)
        )


LEVEL_RULES = {
    Level.BEGINNER: (
        # Chest, hamstrings and calves sit right at the minimum: keep them.
        Rule(-1, (ACCESSORY,), (HYPERTROPHY,), (4, 5, 6),
             patterns=(QUADS, LATERAL, REAR_DELT, BICEPS, TRICEPS, CORE)),
    ),
    Level.INTERMEDIATE: (
        # Pulls stay at 3: two pulls on every upper/pull day plus heavy
        # hinges already put back mid-range; a 4th set would near its max.
        # Overhead presses stay too: they take front delts close to the cap.
        # Secondary hinges stay, and primary ones on 5 days, where Upper
        # pulls get a set (hinges add back work too).
        Rule(+1, COMPOUNDS, (HYPERTROPHY,), patterns=(SQUAT, H_PUSH), from_sets=3),
        Rule(+1, (PRIMARY,), (HYPERTROPHY,), (4, 6), patterns=(HINGE,), from_sets=3),
        Rule(+1, COMPOUNDS, (STRENGTH,), patterns=(H_PUSH,), from_sets=3),
        Rule(+1, (ACCESSORY,), (HYPERTROPHY,), patterns=(CHEST, HAMS, CALVES)),
        Rule(+1, (ACCESSORY,), (HYPERTROPHY,), (2, 3), patterns=(QUADS,)),
        Rule(+1, (ACCESSORY,), (HYPERTROPHY,), (3,), patterns=(LATERAL,)),
        Rule(+1, (ACCESSORY,), (HYPERTROPHY,), (3, 4), patterns=(BICEPS,)),
        # 5 days: Pull day biceps sit at the session cap, so the Upper day's
        # pulls carry the extra arm work (Upper: primary row + secondary
        # pulldown, Pull: the other way round). The row adds delt and back
        # work, so lateral and rear-delt raises give back a set.
        Rule(+1, (PRIMARY,), (HYPERTROPHY,), (5,), patterns=(H_PULL,)),
        Rule(+1, (SECONDARY,), (HYPERTROPHY,), (5,), patterns=(V_PULL,)),
        Rule(-1, (ACCESSORY,), (HYPERTROPHY,), (5,), patterns=(LATERAL, REAR_DELT)),
        # Strength: only 2-3 day plans, quad accessories stay (a Bulgarian
        # squat there tops up glutes).
        Rule(+1, (ACCESSORY,), (STRENGTH,), (2, 3), patterns=(TRICEPS, CALVES, CORE)),
        Rule(+1, (ACCESSORY,), (STRENGTH,), (2, 3), patterns=(HAMS, BICEPS)),
    ),
}
LEVEL_RULES[Level.ADVANCED] = LEVEL_RULES[Level.INTERMEDIATE]


def level_sets(slot, goal, training_days, experience_level):
    """Sets for a template slot at the given level (never touches RIR)."""
    sets = slot['schemes'][goal].sets
    delta = sum(
        rule.delta for rule in LEVEL_RULES.get(experience_level, ())
        if rule.applies(slot, goal, training_days, sets)
    )
    return max(MIN_SETS, min(MAX_SETS, sets + delta)) if delta else sets
