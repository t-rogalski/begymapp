from .calculator import VolumeCalculator
from .plan_loader import build_preview_sessions, load_muscle_groups, load_plan_sessions
from .volume_targets import VolumeTargets


def calculator_for(goal):
    return VolumeCalculator(VolumeTargets.for_goal(goal))


def calculate_plan_volume(plan, goal=None, calculator=None):
    calculator = calculator or calculator_for(goal or plan.user.goal)
    return calculator.calculate(load_plan_sessions(plan), load_muscle_groups())


def calculate_preview_volume(sessions_data, goal=None, calculator=None):
    calculator = calculator or calculator_for(goal)
    return calculator.calculate(build_preview_sessions(sessions_data), load_muscle_groups())
