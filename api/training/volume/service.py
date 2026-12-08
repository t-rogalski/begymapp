from .calculator import VolumeCalculator
from .plan_loader import build_preview_sessions, load_muscle_groups, load_plan_sessions
from .volume_targets import VolumeTargets


def calculator_for(goal, training_days=None, level=None):
    """Each session is one training day, so the session count sets the days."""
    return VolumeCalculator(
        VolumeTargets.for_goal(goal, training_days=training_days, level=level),
    )


def calculate_plan_volume(plan, goal=None, calculator=None):
    """Targets follow the plan's own level (stored when it was created)."""
    sessions = load_plan_sessions(plan)
    calculator = calculator or calculator_for(
        goal or plan.user.goal, len(sessions), plan.experience_level,
    )
    return calculator.calculate(sessions, load_muscle_groups())


def calculate_preview_volume(sessions_data, goal=None, calculator=None, experience_level=None):
    sessions = build_preview_sessions(sessions_data)
    calculator = calculator or calculator_for(goal, len(sessions), experience_level)
    return calculator.calculate(sessions, load_muscle_groups())
