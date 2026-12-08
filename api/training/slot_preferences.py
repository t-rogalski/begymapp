"""Template slots can favour exercises that load one muscle the most.

E.g. `S(H_PUSH, prefer='lateral_delt')` picks the incline press (the only
horizontal press with lateral delt weight) and `P(HINGE, prefer='hamstrings')`
keeps a hip thrust (hamstrings 0.5) out of the pick. Scoring stays random
among the favoured exercises; the others only fill the alternatives.
"""


def muscle_weight(exercise, muscle):
    for link in exercise.muscle_weights.all():
        if link.muscle.name == muscle:
            return float(link.weight)
    return 0.0


def favour_muscle(preferred, fallback, muscle):
    """Return new (preferred, fallback) pools for a slot preferring `muscle`.

    Exercises with the highest weight for `muscle` win; the slot's own role
    still comes first among them. Unchanged when nothing trains `muscle`.
    """
    pool = [*preferred, *fallback]
    weights = {exercise.id: muscle_weight(exercise, muscle) for exercise in pool}
    best = max(weights.values(), default=0.0)
    if best <= 0:
        return preferred, fallback
    top = [exercise for exercise in pool if weights[exercise.id] == best]
    favoured = [exercise for exercise in top if exercise in preferred] or top
    rest = [exercise for exercise in pool if exercise not in favoured]
    return favoured, rest
