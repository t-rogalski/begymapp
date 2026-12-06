import random


def calculate_exercise_score(exercise, slot_order, user_form_data):
    """Score how well `exercise` fits a slot (0.00–100.00).

    Placeholder: returns a random score until the real scoring model
    (SFR, role, skill, axial load, joint stress, length bias) lands.
    """
    return round(random.uniform(0, 100), 2)


def rank_exercises(exercises, slot_order, user_form_data, limit=3):
    """Return up to `limit` `{exercise, score}` entries, best first."""
    ranked = [
        {
            'exercise': exercise,
            'score': calculate_exercise_score(exercise, slot_order, user_form_data),
        }
        for exercise in exercises
    ]
    ranked.sort(key=lambda recommendation: recommendation['score'], reverse=True)
    return ranked[:limit]
