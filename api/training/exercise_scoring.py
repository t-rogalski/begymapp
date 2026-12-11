"""Deterministic exercise scoring (0.00-100.00, higher = better fit).

- Hypertrophy (every slot) and strength accessory slots: SFR only.
- Strength secondary slots: SFR plus a bonus for bilateral exercises
  (except squats).
- Strength primary slots: equipment plus a bonus for the main lifts. SFR is
  ignored there, so heavy barbell lifts do not lose to machines. A protective
  slot (every primary exercise stresses an injured joint) scores by SFR instead.
- A slot's `prefer` muscle adds a bonus scaled by the exercise's muscle weight.
- Earlier picks of the plan adjust the score (see context_points.py).
- Stress on the user's injured joints lowers it (see injuries.py).
"""
from fitness.models import Exercise
from fitness.models.users import Equipment

from .context_points import SFR_STEP, context_points, max_context_points
from .injuries import injury_penalty, is_joint_friendly
from .scoring_context import ScoringContext
from .slot_preferences import muscle_weight
from .split_templates import PRIMARY, SECONDARY, STRENGTH

MAX_SCORE = 100  # SFR is an integer 1-5, so SFR * SFR_STEP is 20-100

STRENGTH_EQUIPMENT_SCORES = {
    Equipment.BARBELL: 85,
    Equipment.PULL_UP_BAR: 85,
    Equipment.DUMBBELL: 75,
}
OTHER_EQUIPMENT_SCORE = 10
# Vertical pulls only: below the pull-up (100), above its variants (85), so a
# pulldown is the first alternative for users who cannot do pull-ups yet.
CABLE_VERTICAL_PULL_SCORE = 90

# One canonical lift per compound pattern; it leads strength primary slots.
# Names as in fitness/seed_data/exercises.
MAIN_LIFTS = frozenset({
    'Przysiad ze sztangą',                  # back squat
    'Martwy ciąg klasyczny',                # conventional deadlift
    'Wyciskanie sztangi leżąc',             # barbell bench press
    'Wyciskanie sztangi nad głowę stojąc',  # standing overhead press
    'Podciąganie na drążku',                # pull-up
    'Wiosłowanie sztangą',                  # barbell row
})
MAIN_LIFT_BONUS = 15  # barbell / pull-up bar 85 + 15 = MAX_SCORE

# Strength secondary slots: outweighs one SFR point, but not two.
BILATERAL_BONUS = 30

# Must stay below 65 (dumbbell 75 - other 10), so that a preferred muscle
# never lifts a machine above free weights in a strength primary slot (before
# the penalty for a repeated heavy axial load).
# Half of it (muscle weight 1.0 vs 0.5) outweighs one SFR point, but not two.
PREFER_BONUS = 60


def calculate_exercise_score(exercise, *, goal, role, prefer=None, context=None,
                             protective=False):
    """Score how well `exercise` fits a slot of `role` for `goal`.

    `context` holds the earlier picks and the user's injuries; without it the
    plan counts as empty and the user as healthy.
    """
    return _to_scale(_unbounded_score(exercise, goal, role, prefer, context, protective))


def _to_scale(score):
    return float(min(max(score, 0), MAX_SCORE))


def _unbounded_score(exercise, goal, role, prefer, context, protective=False):
    """Score before clamping: penalties below 0 still decide the ranking."""
    context = context or ScoringContext()
    best_possible = MAX_SCORE + max_context_points(goal, role)
    if goal == STRENGTH and role == PRIMARY and not protective:
        score = _strength_primary_score(exercise)
    else:
        score = exercise.sfr * SFR_STEP
    if goal == STRENGTH and role == SECONDARY:
        best_possible += BILATERAL_BONUS
        if _earns_bilateral_bonus(exercise):
            score += BILATERAL_BONUS
    if prefer:
        best_possible += PREFER_BONUS
        score += PREFER_BONUS * muscle_weight(exercise, prefer)
    score += context_points(exercise, goal=goal, role=role, context=context)
    score -= injury_penalty(exercise, context.injured_joints)
    return round(score * MAX_SCORE / best_possible, 2)


def _strength_primary_score(exercise):
    if (exercise.movement_pattern == Exercise.MovementPattern.VERTICAL_PULL
            and exercise.equipment == Equipment.CABLE):
        return CABLE_VERTICAL_PULL_SCORE
    score = STRENGTH_EQUIPMENT_SCORES.get(exercise.equipment, OTHER_EQUIPMENT_SCORE)
    return score + MAIN_LIFT_BONUS if exercise.name in MAIN_LIFTS else score


def _earns_bilateral_bonus(exercise):
    """Bilateral exercises that can be loaded heavily enough for strength.

    Left out: RIR-only bodyweight moves (e.g. pike push-ups), band exercises
    (light, hard to progress) and squats, where the only bilateral secondary is
    the goblet squat, limited by the dumbbell.
    """
    return (
        exercise.laterality == Exercise.Laterality.BILATERAL
        and not exercise.rir_only
        and exercise.loading_scheme != Exercise.LoadingScheme.BAND_TENSION
        and exercise.movement_pattern != Exercise.MovementPattern.SQUAT
    )


def rank_exercises(exercises, *, goal, role, prefer=None, context=None, protective=False,
                   limit=3):
    """Return up to `limit` `{exercise, score}` entries, best first.

    Equal scores are ordered by SFR (it separates bodyweight exercises, which
    all score the same in strength primary slots), then loadable before RIR-only
    bodyweight exercises, then by name, so the result never depends on input order.
    For an injured user a tie goes first to the exercise with low stress (1 or
    less) on every injured joint, in every slot.
    """
    joints = (context or ScoringContext()).injured_joints
    scored = [
        (_unbounded_score(exercise, goal, role, prefer, context, protective), exercise)
        for exercise in exercises
    ]
    scored.sort(key=lambda item: (
        -item[0], not is_joint_friendly(item[1], joints),
        -item[1].sfr, item[1].rir_only, item[1].name,
    ))
    return [
        {'exercise': exercise, 'score': _to_scale(score)} for score, exercise in scored[:limit]
    ]
