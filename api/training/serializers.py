from django.db.models import Max
from rest_framework import serializers

from fitness.models import Exercise, TrainingPlan, Workout, WorkoutExercise


class TrainingPlanSerializer(serializers.ModelSerializer):
    days_per_week = serializers.IntegerField(min_value=1)
    mesocycle_weeks = serializers.IntegerField(
        min_value=1,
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
            'mesocycle_weeks',
            'is_generated',
        ]
        read_only_fields = ['id', 'created_at', 'is_generated']

    def validate_name(self, value):
        user = self.context['request'].user
        plans = TrainingPlan.objects.filter(user=user, name=value)
        if self.instance:
            plans = plans.exclude(pk=self.instance.pk)
        if plans.exists():
            raise serializers.ValidationError(
                'You already have a training plan with this name.'
            )
        return value

    def create(self, validated_data):
        return TrainingPlan.objects.create(
            user=self.context['request'].user,
            **validated_data,
        )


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
                'A workout with this name already exists in this plan.'
            )
        return value

    def validate_day_order(self, value):
        plan = self.context['plan']
        if value > plan.days_per_week:
            raise serializers.ValidationError(
                'Workout day cannot exceed the plan days per week.'
            )
        if self.instance is None and Workout.objects.filter(
            plan=plan,
            day_order=value,
        ).exists():
            raise serializers.ValidationError(
                'A workout already exists for this day.'
            )
        return value


class ExerciseSerializer(serializers.ModelSerializer):
    primary_muscles = serializers.SerializerMethodField()
    secondary_muscles = serializers.SerializerMethodField()

    class Meta:
        model = Exercise
        fields = [
            'id',
            'name',
            'movement_pattern',
            'exercise_role',
            'equipment',
            'laterality',
            'sfr',
            'skill_requirement',
            'stability',
            'recovery_cost',
            'axial_load',
            'length_bias',
            'loading_scheme',
            'joint_shoulder',
            'joint_elbow',
            'joint_knee',
            'joint_lower_back',
            'primary_muscles',
            'secondary_muscles',
        ]

    def get_primary_muscles(self, obj) -> list[str]:
        return [
            link.muscle.name
            for link in obj.exercisemuscle_set.all()
            if link.is_primary
        ]

    def get_secondary_muscles(self, obj) -> list[str]:
        return [
            link.muscle.name
            for link in obj.exercisemuscle_set.all()
            if not link.is_primary
        ]


class WorkoutExerciseSerializer(serializers.ModelSerializer):
    exercise_id = serializers.PrimaryKeyRelatedField(
        source='exercise',
        queryset=Exercise.objects.all(),
    )
    loading_scheme = serializers.CharField(
        source='exercise.loading_scheme',
        read_only=True,
    )
    target_sets = serializers.IntegerField(min_value=1, max_value=32767)
    rep_min = serializers.IntegerField(min_value=1, max_value=32767)
    rep_max = serializers.IntegerField(min_value=1, max_value=32767)
    position = serializers.IntegerField(
        min_value=1,
        max_value=32767,
        required=False,
    )
    target_rir = serializers.IntegerField(min_value=0, max_value=4)
    rest_seconds = serializers.IntegerField(min_value=0, max_value=32767)

    class Meta:
        model = WorkoutExercise
        fields = [
            'id',
            'exercise_id',
            'loading_scheme',
            'position',
            'target_sets',
            'rep_min',
            'rep_max',
            'target_rir',
            'rest_seconds',
        ]
        read_only_fields = ['id']

    def validate_exercise_id(self, value):
        workout_exercises = WorkoutExercise.objects.filter(
            workout=self.context['workout'],
            exercise=value,
        )
        if self.instance:
            workout_exercises = workout_exercises.exclude(
                pk=self.instance.pk,
            )
        if workout_exercises.exists():
            raise serializers.ValidationError(
                'This exercise is already in the workout.'
            )
        return value

    def validate(self, attrs):
        rep_min = attrs.get(
            'rep_min',
            self.instance.rep_min if self.instance else None,
        )
        rep_max = attrs.get(
            'rep_max',
            self.instance.rep_max if self.instance else None,
        )
        if rep_min is not None and rep_max is not None and rep_max < rep_min:
            raise serializers.ValidationError({
                'rep_max': 'Maximum reps must be greater than or equal to minimum reps.'
            })
        return attrs

    def validate_position(self, value):
        workout_exercises = WorkoutExercise.objects.filter(
            workout=self.context['workout'],
            position=value,
        )
        if self.instance:
            workout_exercises = workout_exercises.exclude(pk=self.instance.pk)
        if workout_exercises.exists():
            raise serializers.ValidationError(
                'This position is already used in the workout.'
            )
        return value

    def create(self, validated_data):
        if 'position' not in validated_data:
            last_position = WorkoutExercise.objects.filter(
                workout=self.context['workout'],
            ).aggregate(max_position=Max('position'))['max_position'] or 0
            if last_position >= 32767:
                raise serializers.ValidationError({
                    'position': 'This workout cannot contain more exercises.'
                })
            validated_data['position'] = last_position + 1
        return super().create(validated_data)

