from rest_framework import serializers

from fitness.models import AppUser, TrainingPlan, Workout


class TrainingPlanSerializer(serializers.ModelSerializer):
    days_per_week = serializers.IntegerField(min_value=1)
    is_generated = serializers.BooleanField(required=False, default=False)
    experience_level = serializers.ChoiceField(
        choices=AppUser.ExperienceLevel.choices,
        required=False,
    )
    goal = serializers.ChoiceField(choices=AppUser.Goal.choices, required=False)
    mesocycle_weeks = serializers.IntegerField(
        min_value=1,
        allow_null=True,
        required=False,
        read_only=True,
    )
    recommended_schedule = serializers.ListField(
        child=serializers.CharField(max_length=100, allow_null=True),
        min_length=7,
        max_length=7,
        allow_null=True,
        required=False,
    )

    class Meta:
        model = TrainingPlan
        fields = [
            'id',
            'name',
            'created_at',
            'days_per_week',
            'experience_level',
            'goal',
            'mesocycle_weeks',
            'is_generated',
            'recommended_schedule',
            'is_active',
        ]
        read_only_fields = [
            'id',
            'created_at',
            'is_active',
        ]

    def get_fields(self):
        fields = super().get_fields()
        if self.instance is not None:
            fields['is_generated'].read_only = True
            fields['recommended_schedule'].read_only = True
        return fields

    def validate_name(self, value):
        user = self.context['request'].user
        plans = TrainingPlan.objects.filter(user=user, name=value)
        if self.instance:
            plans = plans.exclude(pk=self.instance.pk)
        if plans.exists():
            raise serializers.ValidationError(
                'Masz już plan treningowy o tej nazwie.'
            )
        return value

    def validate_experience_level(self, value):
        if self.instance is not None:
            raise serializers.ValidationError(
                'Poziomu doświadczenia planu nie można edytować.',
            )
        return value

    def validate_goal(self, value):
        if self.instance is not None:
            raise serializers.ValidationError('Celu planu nie można edytować.')
        return value

    def create(self, validated_data):
        """The user's own level and goal fill in what the request leaves out."""
        user = self.context['request'].user
        validated_data.setdefault('experience_level', user.experience_level)
        validated_data.setdefault('goal', user.goal)
        return TrainingPlan.objects.create(user=user, **validated_data)


class WorkoutSerializer(serializers.ModelSerializer):
    day_order = serializers.IntegerField(min_value=1)

    class Meta:
        model = Workout
        fields = ['id', 'name', 'day_order']
        read_only_fields = ['id']

    def validate_name(self, value):
        workouts = Workout.objects.filter(
            plan=self.context['plan'],
            name=value,
        )
        if self.instance:
            workouts = workouts.exclude(pk=self.instance.pk)
        if workouts.exists():
            raise serializers.ValidationError(
                'Trening o tej nazwie jest już w tym planie.'
            )
        return value

    def validate_day_order(self, value):
        plan = self.context['plan']
        if value > plan.days_per_week:
            raise serializers.ValidationError(
                'Dzień treningu nie może przekraczać liczby dni treningowych planu.'
            )
        if self.instance is None and Workout.objects.filter(
            plan=plan,
            day_order=value,
        ).exists():
            raise serializers.ValidationError(
                'Na ten dzień jest już zaplanowany trening.'
            )
        return value



