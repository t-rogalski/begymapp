from django.db import models
from django.db.models import Q

from .users import AppUser


class TrainingPlan(models.Model):
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    days_per_week = models.PositiveSmallIntegerField()
    experience_level = models.CharField(
        max_length=20,
        choices=AppUser.ExperienceLevel.choices,
        default=AppUser.ExperienceLevel.INTERMEDIATE,
    )
    # Picks the volume targets; kept when the user's own goal changes.
    goal = models.CharField(
        max_length=20,
        choices=AppUser.Goal.choices,
        default=AppUser.Goal.HYPERTROPHY,
    )
    mesocycle_weeks = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
    )
    is_generated = models.BooleanField(default=False)
    # 7 entries (Mon–Sun): workout name for a training day, null for rest.
    recommended_schedule = models.JSONField(blank=True, null=True)
    is_active = models.BooleanField(default=False)

    class Meta:
        db_table = 'training_plan'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'name'],
                name='unique_training_plan_name_per_user',
            ),
            models.UniqueConstraint(
                fields=['user'],
                condition=Q(is_active=True),
                name='unique_active_training_plan_per_user',
            ),
        ]

    def __str__(self):
        return f'{self.user} - {self.name}'


class Workout(models.Model):
    plan = models.ForeignKey(TrainingPlan, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    day_order = models.PositiveSmallIntegerField()

    class Meta:
        db_table = 'workout'

    def __str__(self):
        return f'{self.plan}: {self.name}'


class Muscle(models.Model):
    class MuscleGroup(models.TextChoices):
        CHEST = 'chest', 'Chest'
        SHOULDERS = 'shoulders', 'Shoulders'
        ARMS = 'arms', 'Arms'
        BACK = 'back', 'Back'
        LEGS = 'legs', 'Legs'
        CORE = 'core', 'Core'

    name = models.CharField(max_length=50, unique=True)
    muscle_group = models.CharField(max_length=50, choices=MuscleGroup.choices)

    class Meta:
        db_table = 'muscle'
        ordering = ['id']

    def __str__(self):
        return self.name
