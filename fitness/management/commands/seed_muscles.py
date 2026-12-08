from django.core.management.base import BaseCommand

from fitness.models import Muscle

G = Muscle.MuscleGroup

# Order matters: it is the display order inside each muscle group.
MUSCLES = {
    'chest': G.CHEST,
    'front_delt': G.SHOULDERS,
    'lateral_delt': G.SHOULDERS,
    'rear_delt': G.SHOULDERS,
    'back': G.BACK,  # lats + upper back (retractors) + lower back (erectors)
    'traps': G.BACK,
    'biceps': G.ARMS,
    'triceps': G.ARMS,
    'forearms': G.ARMS,
    'quads': G.LEGS,
    'hamstrings': G.LEGS,
    'glutes': G.LEGS,
    'adductors': G.LEGS,
    'calves': G.LEGS,
    'abs': G.CORE,
}


class Command(BaseCommand):
    help = 'Seed (or update) the muscle list. Safe to run repeatedly.'

    def handle(self, *args, **options):
        created_count = 0
        for name, muscle_group in MUSCLES.items():
            _, created = Muscle.objects.update_or_create(
                name=name,
                defaults={'muscle_group': muscle_group},
            )
            created_count += int(created)

        self.stdout.write(self.style.SUCCESS(
            f'Muscles created: {created_count}; total: {Muscle.objects.count()}.'
        ))
