from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from fitness.models import Exercise, ExerciseMuscle, Muscle, WorkoutExercise
from fitness.seed_data.exercises import ALL_EXERCISES


class Command(BaseCommand):
    help = (
        'Upsert exercises (by name) with their muscle weight maps. '
        'Safe to run repeatedly; run seed_muscles first.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--prune',
            action='store_true',
            help='Delete exercises missing from the seed data '
                 '(exercises used by a training plan are kept).',
        )

    @transaction.atomic
    def handle(self, *args, prune=False, **options):
        muscles = {muscle.name: muscle for muscle in Muscle.objects.all()}
        self._validate(muscles)

        created_count = 0
        for data in ALL_EXERCISES:
            fields = {key: value for key, value in data.items() if key not in ('name', 'muscles')}
            exercise, created = Exercise.objects.update_or_create(
                name=data['name'],
                defaults=fields,
            )
            created_count += int(created)
            self._replace_weights(exercise, data['muscles'], muscles)

        pruned = self._prune() if prune else []
        self.stdout.write(self.style.SUCCESS(
            f'Exercises created: {created_count}; '
            f'updated: {len(ALL_EXERCISES) - created_count}; '
            f'pruned: {len(pruned)}; total: {Exercise.objects.count()}.'
        ))

    @staticmethod
    def _validate(muscles):
        names = [data['name'] for data in ALL_EXERCISES]
        duplicates = {name for name in names if names.count(name) > 1}
        if duplicates:
            raise CommandError(f'Duplicate exercise names: {sorted(duplicates)}')
        for data in ALL_EXERCISES:
            unknown = set(data['muscles']) - set(muscles)
            if unknown:
                raise CommandError(
                    f'{data["name"]}: unknown muscles {sorted(unknown)}. '
                    'Run seed_muscles first.'
                )
            if not data['muscles']:
                raise CommandError(f'{data["name"]}: no muscle weights.')

    @staticmethod
    def _replace_weights(exercise, weights, muscles):
        ExerciseMuscle.objects.filter(exercise=exercise).exclude(
            muscle__name__in=weights,
        ).delete()
        for muscle_name, weight in weights.items():
            ExerciseMuscle.objects.update_or_create(
                exercise=exercise,
                muscle=muscles[muscle_name],
                defaults={'weight': Decimal(str(weight))},
            )

    def _prune(self):
        seeded = {data['name'] for data in ALL_EXERCISES}
        used = set(WorkoutExercise.objects.values_list('exercise_id', flat=True))
        stale = Exercise.objects.exclude(name__in=seeded)
        kept = list(stale.filter(id__in=used).values_list('name', flat=True))
        if kept:
            self.stdout.write(self.style.WARNING(
                f'Kept (used by plans): {", ".join(sorted(kept))}'
            ))
        pruned = list(stale.exclude(id__in=used).values_list('name', flat=True))
        stale.exclude(id__in=used).delete()
        return pruned
