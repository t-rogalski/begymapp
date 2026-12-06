from .calculator import VolumeCalculator
from .plan_loader import build_preview_sessions, load_muscle_groups, load_plan_sessions


def calculate_plan_volume(plan, calculator=None):
    calculator = calculator or VolumeCalculator()
    return calculator.calculate(load_plan_sessions(plan), load_muscle_groups())


def calculate_preview_volume(sessions_data, calculator=None):
    calculator = calculator or VolumeCalculator()
    return calculator.calculate(build_preview_sessions(sessions_data), load_muscle_groups())
