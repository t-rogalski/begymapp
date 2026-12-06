import random

from django.utils import timezone

from fitness.models import AppUser, Exercise


MOVEMENT_PATTERNS = (
    Exercise.MovementPattern.HORIZONTAL_PUSH,
    Exercise.MovementPattern.HORIZONTAL_PULL,
    Exercise.MovementPattern.VERTICAL_PUSH,
    Exercise.MovementPattern.VERTICAL_PULL,
    Exercise.MovementPattern.HINGE,
    Exercise.MovementPattern.SQUAT,
    Exercise.MovementPattern.CORE,
)


def calculate_exercise_score(exercise, user_form_data):
    return round(random.uniform(0, 100), 2)


def generate_plan(*, training_days, experience_level, user_form_data):
    exercises = Exercise.objects.filter(
        movement_pattern__in=MOVEMENT_PATTERNS,
    ).prefetch_related('exercisemuscle_set__muscle').order_by('name')
    candidates_by_pattern = {pattern: [] for pattern in MOVEMENT_PATTERNS}
    for exercise in exercises:
        candidates_by_pattern[exercise.movement_pattern].append(exercise)

    days = []
    for day_number in range(1, training_days + 1):
        slots = []
        for position, pattern in enumerate(MOVEMENT_PATTERNS, start=1):
            slot = _generate_slot(
                pattern,
                candidates_by_pattern[pattern],
                user_form_data,
            )
            slot['prescription'] = _slot_prescription(
                position,
                pattern,
                slot['selected_exercise'],
                experience_level,
            )
            slots.append(slot)
        days.append({
            'day_number': day_number,
            'name': f'Trening {chr(64 + day_number)}',
            'slots': slots,
        })

    return {
        'name': f'Plan generatora {timezone.localtime():%d.%m.%Y %H:%M:%S}',
        'days_per_week': training_days,
        'experience_level': experience_level,
        'days': days,
    }


def _generate_slot(pattern, exercises, user_form_data):
    ranked = [
        {
            'exercise': exercise,
            'score': calculate_exercise_score(exercise, user_form_data),
        }
        for exercise in exercises
    ]
    ranked.sort(key=lambda recommendation: recommendation['score'], reverse=True)
    top_recommendations = ranked[:3]
    return {
        'movement_pattern': pattern,
        'selected_exercise': top_recommendations[0] if top_recommendations else None,
        'alternatives': top_recommendations[1:],
    }


def _slot_prescription(position, pattern, selected_exercise, experience_level):
    if position <= 2:
        reps_min, reps_max, rest_sec = 6, 8, 240
    elif position <= 4:
        reps_min, reps_max, rest_sec = 8, 10, 180
    elif pattern == Exercise.MovementPattern.CORE:
        reps_min, reps_max, rest_sec = 8, 10, 120
        exercise = (
            selected_exercise['exercise'] if selected_exercise else None
        )
        if exercise and exercise.loading_scheme == Exercise.LoadingScheme.TIME:
            reps_min = reps_max = 30
    else:
        reps_min, reps_max, rest_sec = 4, 6, 240

    return {
        'sets': 3,
        'reps_min': reps_min,
        'reps_max': reps_max,
        'rir': (
            None
            if experience_level == AppUser.ExperienceLevel.BEGINNER
            else 2
        ),
        'rest_sec': rest_sec,
    }
