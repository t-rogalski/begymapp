from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from fitness.models import TrainingPlan, Workout, WorkoutLog


def completed_session_count(plan: TrainingPlan) -> int:
    return WorkoutLog.objects.filter(
        user=plan.user,
        workout__plan=plan,
        finished_at__isnull=False,
    ).count()


def current_plan_week(
    plan: TrainingPlan,
    completed_count: int | None = None,
) -> int:
    if completed_count is None:
        completed_count = completed_session_count(plan)
    week_number = completed_count // plan.days_per_week + 1
    if plan.is_generated and plan.mesocycle_weeks is not None:
        return min(week_number, plan.mesocycle_weeks)
    return week_number


def is_plan_complete(
    plan: TrainingPlan,
    completed_count: int | None = None,
) -> bool:
    if not plan.is_generated or plan.mesocycle_weeks is None:
        return False
    if completed_count is None:
        completed_count = completed_session_count(plan)
    return completed_count >= plan.mesocycle_weeks * plan.days_per_week


def next_workout(
    plan: TrainingPlan,
    completed_count: int | None = None,
) -> Workout | None:
    if completed_count is None:
        completed_count = completed_session_count(plan)
    workouts = list(Workout.objects.filter(plan=plan).order_by('day_order'))
    if not workouts or is_plan_complete(plan, completed_count):
        return None
    return workouts[completed_count % len(workouts)]


@transaction.atomic
def activate_plan(plan: TrainingPlan) -> None:
    TrainingPlan.objects.filter(
        user=plan.user,
        is_active=True,
    ).exclude(pk=plan.pk).update(is_active=False)
    if not plan.is_active:
        plan.is_active = True
        plan.save(update_fields=['is_active'])


@transaction.atomic
def start_workout(plan: TrainingPlan, workout: Workout) -> WorkoutLog:
    plan = TrainingPlan.objects.select_for_update().get(pk=plan.pk)
    completed_count = completed_session_count(plan)
    if is_plan_complete(plan, completed_count):
        raise ValidationError('Ten mezocykl jest już ukończony.')
    activate_plan(plan)
    return WorkoutLog.objects.create(
        user=plan.user,
        workout=workout,
        date=timezone.localdate(),
        started_at=timezone.now(),
        plan_week=current_plan_week(plan, completed_count),
    )


@transaction.atomic
def finish_workout(workout_log: WorkoutLog) -> WorkoutLog:
    workout_log = WorkoutLog.objects.select_for_update().get(pk=workout_log.pk)
    if workout_log.finished_at is None:
        workout_log.finished_at = timezone.now()
        workout_log.save(update_fields=['finished_at'])
    return workout_log
