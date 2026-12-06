from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from fitness.models import Exercise, ExerciseMuscle, Muscle
from .accessory_exercises import EXERCISES_BATCH_4
from .core_exercises import EXERCISES_BATCH_3


EXERCISES_BATCH_1 = [
    {
        'name': 'Przysiad ze sztangą', 'movement_pattern': 'squat', 'exercise_role': 'primary',
        'equipment': 'barbell', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 4,
        'stability': 4, 'recovery_cost': 4, 'axial_load': 3, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 0, 'joint_knee': 2,
        'joint_lower_back': 2, 'primary_muscles': ['quads', 'glutes'],
        'secondary_muscles': ['abs', 'lower_back'],
    },
    {
        'name': 'Wyciskanie na suwnicy', 'movement_pattern': 'squat', 'exercise_role': 'secondary',
        'equipment': 'machine', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 2,
        'joint_lower_back': 1, 'primary_muscles': ['quads', 'glutes'], 'secondary_muscles': [],
    },
    {
        'name': 'Martwy ciąg rumuński', 'movement_pattern': 'hinge', 'exercise_role': 'primary',
        'equipment': 'barbell', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 3,
        'stability': 3, 'recovery_cost': 3, 'axial_load': 3, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 1,
        'joint_lower_back': 2, 'primary_muscles': ['hamstrings', 'glutes'],
        'secondary_muscles': ['lower_back'],
    },
    {
        'name': 'Martwy ciąg klasyczny', 'movement_pattern': 'hinge', 'exercise_role': 'primary',
        'equipment': 'barbell', 'laterality': 'bilateral', 'sfr': 2, 'skill_requirement': 4,
        'stability': 4, 'recovery_cost': 5, 'axial_load': 3, 'length_bias': 'midrange',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 1,
        'joint_lower_back': 3, 'primary_muscles': ['glutes', 'hamstrings'],
        'secondary_muscles': ['lower_back', 'quads', 'traps', 'upper_back'],
    },
    {
        'name': 'Wyciskanie sztangi leżąc', 'movement_pattern': 'horizontal_push', 'exercise_role': 'primary',
        'equipment': 'barbell', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 3,
        'stability': 3, 'recovery_cost': 3, 'axial_load': 1, 'length_bias': 'midrange',
        'loading_scheme': 'weight', 'joint_shoulder': 2, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['chest'], 'secondary_muscles': ['triceps', 'front_delt'],
    },
    {
        'name': 'Wyciskanie hantli na ławce skośnej', 'movement_pattern': 'horizontal_push', 'exercise_role': 'secondary',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 2,
        'stability': 3, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 2, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['chest'], 'secondary_muscles': ['front_delt', 'triceps'],
    },
    {
        'name': 'Wyciskanie na maszynie na klatkę piersiową', 'movement_pattern': 'horizontal_push', 'exercise_role': 'secondary',
        'equipment': 'machine', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'midrange',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['chest'], 'secondary_muscles': ['triceps', 'front_delt'],
    },
    {
        'name': 'Wyciskanie sztangi nad głowę stojąc', 'movement_pattern': 'vertical_push', 'exercise_role': 'primary',
        'equipment': 'barbell', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 4,
        'stability': 4, 'recovery_cost': 3, 'axial_load': 2, 'length_bias': 'midrange',
        'loading_scheme': 'weight', 'joint_shoulder': 3, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 1, 'primary_muscles': ['front_delt'],
        'secondary_muscles': ['triceps', 'lateral_delt', 'abs'],
    },
    {
        'name': 'Wyciskanie hantli nad głowę siedząc', 'movement_pattern': 'vertical_push', 'exercise_role': 'secondary',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 2,
        'stability': 3, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'midrange',
        'loading_scheme': 'weight', 'joint_shoulder': 3, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['front_delt', 'lateral_delt'], 'secondary_muscles': ['triceps'],
    },
    {
        'name': 'Wiosłowanie sztangą', 'movement_pattern': 'horizontal_pull', 'exercise_role': 'primary',
        'equipment': 'barbell', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 3,
        'stability': 3, 'recovery_cost': 3, 'axial_load': 3, 'length_bias': 'midrange',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 2, 'primary_muscles': ['lats', 'upper_back'],
        'secondary_muscles': ['biceps', 'rear_delt', 'lower_back'],
    },
    {
        'name': 'Wiosłowanie hantlami z podparciem klatki piersiowej', 'movement_pattern': 'horizontal_pull', 'exercise_role': 'secondary',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 5, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'midrange',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['upper_back', 'lats'],
        'secondary_muscles': ['biceps', 'rear_delt'],
    },
    {
        'name': 'Wiosłowanie na wyciągu siedząc', 'movement_pattern': 'horizontal_pull', 'exercise_role': 'secondary',
        'equipment': 'cable', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 1, 'primary_muscles': ['lats', 'upper_back'],
        'secondary_muscles': ['biceps', 'rear_delt'],
    },
    {
        'name': 'Ściąganie drążka wyciągu górnego', 'movement_pattern': 'vertical_pull', 'exercise_role': 'secondary',
        'equipment': 'cable', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['lats'], 'secondary_muscles': ['biceps', 'upper_back'],
    },
    {
        'name': 'Podciąganie na drążku', 'movement_pattern': 'vertical_pull', 'exercise_role': 'primary',
        'equipment': 'pull_up_bar', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 3,
        'stability': 3, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'reps', 'joint_shoulder': 2, 'joint_elbow': 2, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['lats'], 'secondary_muscles': ['biceps', 'upper_back'],
    },
    {
        'name': 'Przysiad bułgarski', 'movement_pattern': 'squat', 'exercise_role': 'secondary',
        'equipment': 'dumbbell', 'laterality': 'unilateral', 'sfr': 4, 'skill_requirement': 3,
        'stability': 4, 'recovery_cost': 3, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 2,
        'joint_lower_back': 1, 'primary_muscles': ['quads', 'glutes'], 'secondary_muscles': ['hamstrings'],
    },
    {
        'name': 'Unoszenie bioder ze sztangą', 'movement_pattern': 'hinge', 'exercise_role': 'secondary',
        'equipment': 'barbell', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 2,
        'stability': 2, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'shortened',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 1,
        'joint_lower_back': 1, 'primary_muscles': ['glutes'], 'secondary_muscles': ['hamstrings'],
    },
    {
        'name': 'Prostowanie nóg na maszynie', 'movement_pattern': 'isolation_quads', 'exercise_role': 'accessory',
        'equipment': 'machine', 'laterality': 'bilateral', 'sfr': 5, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'shortened',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 1,
        'joint_lower_back': 0, 'primary_muscles': ['quads'], 'secondary_muscles': [],
    },
    {
        'name': 'Uginanie nóg leżąc', 'movement_pattern': 'isolation_hamstrings', 'exercise_role': 'accessory',
        'equipment': 'machine', 'laterality': 'bilateral', 'sfr': 5, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'shortened',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 1,
        'joint_lower_back': 0, 'primary_muscles': ['hamstrings'], 'secondary_muscles': [],
    },
    {
        'name': 'Wspięcia na palce stojąc na maszynie', 'movement_pattern': 'isolation_calves', 'exercise_role': 'accessory',
        'equipment': 'machine', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 2, 'axial_load': 2, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 1, 'primary_muscles': ['calves'], 'secondary_muscles': [],
    },
    {
        'name': 'Unoszenie hantli bokiem', 'movement_pattern': 'isolation_lateral_delt', 'exercise_role': 'accessory',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'midrange',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['lateral_delt'], 'secondary_muscles': [],
    },
    {
        'name': 'Unoszenie linki bokiem', 'movement_pattern': 'isolation_lateral_delt', 'exercise_role': 'accessory',
        'equipment': 'cable', 'laterality': 'unilateral', 'sfr': 5, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['lateral_delt'], 'secondary_muscles': [],
    },
    {
        'name': 'Prostowanie ramion na wyciągu', 'movement_pattern': 'isolation_triceps', 'exercise_role': 'accessory',
        'equipment': 'cable', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'shortened',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['triceps'], 'secondary_muscles': [],
    },
    {
        'name': 'Prostowanie ramion nad głową na wyciągu', 'movement_pattern': 'isolation_triceps', 'exercise_role': 'accessory',
        'equipment': 'cable', 'laterality': 'bilateral', 'sfr': 5, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['triceps'], 'secondary_muscles': [],
    },
    {
        'name': 'Uginanie ramion z hantlami na ławce skośnej', 'movement_pattern': 'isolation_biceps', 'exercise_role': 'accessory',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['biceps'], 'secondary_muscles': [],
    },
    {
        'name': 'Rozpiętki na wyciągu', 'movement_pattern': 'isolation_chest', 'exercise_role': 'accessory',
        'equipment': 'cable', 'laterality': 'bilateral', 'sfr': 5, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['chest'], 'secondary_muscles': ['front_delt'],
    },
]


EXERCISES_BATCH_2 = [
    {
        'name': 'Przysiad z hantlem przy klatce piersiowej', 'movement_pattern': 'squat', 'exercise_role': 'secondary',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 2, 'axial_load': 2, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 1,
        'joint_lower_back': 1, 'primary_muscles': ['quads', 'glutes'], 'secondary_muscles': ['abs'],
    },
    {
        'name': 'Przysiad na maszynie hack', 'movement_pattern': 'squat', 'exercise_role': 'secondary',
        'equipment': 'machine', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 2,
        'stability': 1, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 2,
        'joint_lower_back': 1, 'primary_muscles': ['quads', 'glutes'], 'secondary_muscles': [],
    },
    {
        'name': 'Przysiad na suwnicy Smitha', 'movement_pattern': 'squat', 'exercise_role': 'secondary',
        'equipment': 'smith_machine', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 2,
        'stability': 2, 'recovery_cost': 3, 'axial_load': 3, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 2,
        'joint_lower_back': 2, 'primary_muscles': ['quads', 'glutes'], 'secondary_muscles': ['lower_back'],
    },
    {
        'name': 'Wykroki chodzone z hantlami', 'movement_pattern': 'squat', 'exercise_role': 'secondary',
        'equipment': 'dumbbell', 'laterality': 'alternating', 'sfr': 3, 'skill_requirement': 2,
        'stability': 4, 'recovery_cost': 3, 'axial_load': 2, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 2,
        'joint_lower_back': 1, 'primary_muscles': ['quads', 'glutes'], 'secondary_muscles': ['hamstrings'],
    },
    {
        'name': 'Rozciąganie gumy przed sobą', 'movement_pattern': 'isolation_rear_delt', 'exercise_role': 'accessory',
        'equipment': 'resistance_band', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'shortened',
        'loading_scheme': 'band_tension', 'joint_shoulder': 1, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['rear_delt'], 'secondary_muscles': ['upper_back'],
    },
    {
        'name': 'Martwy ciąg rumuński z hantlami', 'movement_pattern': 'hinge', 'exercise_role': 'secondary',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 2,
        'stability': 3, 'recovery_cost': 2, 'axial_load': 2, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 1,
        'joint_lower_back': 1, 'primary_muscles': ['hamstrings', 'glutes'], 'secondary_muscles': ['lower_back'],
    },
    {
        'name': 'Prostowanie tułowia na ławce rzymskiej 45°', 'movement_pattern': 'hinge', 'exercise_role': 'secondary',
        'equipment': 'bodyweight', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 2, 'axial_load': 2, 'length_bias': 'midrange',
        'loading_scheme': 'reps', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 2, 'primary_muscles': ['glutes', 'hamstrings'], 'secondary_muscles': ['lower_back'],
    },
    {
        'name': 'Uginanie nóg siedząc na maszynie', 'movement_pattern': 'isolation_hamstrings', 'exercise_role': 'accessory',
        'equipment': 'machine', 'laterality': 'bilateral', 'sfr': 5, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 1,
        'joint_lower_back': 0, 'primary_muscles': ['hamstrings'], 'secondary_muscles': [],
    },
    {
        'name': 'Wspięcia na palce siedząc', 'movement_pattern': 'isolation_calves', 'exercise_role': 'accessory',
        'equipment': 'machine', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['calves'], 'secondary_muscles': [],
    },
    {
        'name': 'Pompki', 'movement_pattern': 'horizontal_push', 'exercise_role': 'secondary',
        'equipment': 'bodyweight', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'reps', 'joint_shoulder': 1, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['chest'], 'secondary_muscles': ['triceps', 'front_delt', 'abs'],
    },
    {
        'name': 'Pompki na poręczach z naciskiem na klatkę piersiową', 'movement_pattern': 'horizontal_push', 'exercise_role': 'secondary',
        'equipment': 'dip_bar', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 3,
        'stability': 3, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'reps', 'joint_shoulder': 3, 'joint_elbow': 2, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['chest', 'triceps'], 'secondary_muscles': ['front_delt'],
    },
    {
        'name': 'Wyciskanie hantli leżąc', 'movement_pattern': 'horizontal_push', 'exercise_role': 'secondary',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 2,
        'stability': 3, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 2, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['chest'], 'secondary_muscles': ['triceps', 'front_delt'],
    },
    {
        'name': 'Wymach kettlebellem', 'movement_pattern': 'hinge', 'exercise_role': 'secondary',
        'equipment': 'kettlebell', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 3,
        'stability': 3, 'recovery_cost': 2, 'axial_load': 2, 'length_bias': 'midrange',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 1,
        'joint_lower_back': 2, 'primary_muscles': ['glutes', 'hamstrings'], 'secondary_muscles': ['lower_back', 'abs'],
    },
    {
        'name': 'Spacer farmera z hantlami', 'movement_pattern': 'carry', 'exercise_role': 'secondary',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 1,
        'stability': 3, 'recovery_cost': 2, 'axial_load': 2, 'length_bias': 'midrange',
        'loading_scheme': 'time', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 1, 'primary_muscles': ['traps'], 'secondary_muscles': ['abs', 'upper_back'],
    },
    {
        'name': 'Przyciąganie linki do twarzy', 'movement_pattern': 'isolation_rear_delt', 'exercise_role': 'accessory',
        'equipment': 'cable', 'laterality': 'bilateral', 'sfr': 5, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'shortened',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['rear_delt'], 'secondary_muscles': ['upper_back'],
    },
    {
        'name': 'Odwrotne rozpiętki na maszynie', 'movement_pattern': 'isolation_rear_delt', 'exercise_role': 'accessory',
        'equipment': 'machine', 'laterality': 'bilateral', 'sfr': 5, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'shortened',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['rear_delt'], 'secondary_muscles': ['upper_back'],
    },
    {
        'name': 'Wiosłowanie hantlem jednorącz', 'movement_pattern': 'horizontal_pull', 'exercise_role': 'secondary',
        'equipment': 'dumbbell', 'laterality': 'unilateral', 'sfr': 4, 'skill_requirement': 2,
        'stability': 3, 'recovery_cost': 2, 'axial_load': 2, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 1, 'primary_muscles': ['lats', 'upper_back'], 'secondary_muscles': ['biceps', 'rear_delt'],
    },
    {
        'name': 'Wiosłowanie na TRX', 'movement_pattern': 'horizontal_pull', 'exercise_role': 'secondary',
        'equipment': 'trx', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 2,
        'stability': 3, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'midrange',
        'loading_scheme': 'reps', 'joint_shoulder': 0, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['upper_back', 'lats'], 'secondary_muscles': ['biceps', 'rear_delt'],
    },
    {
        'name': 'Podciąganie podchwytem', 'movement_pattern': 'vertical_pull', 'exercise_role': 'secondary',
        'equipment': 'pull_up_bar', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 3,
        'stability': 3, 'recovery_cost': 2, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'reps', 'joint_shoulder': 1, 'joint_elbow': 3, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['lats', 'biceps'], 'secondary_muscles': ['upper_back'],
    },
    {
        'name': 'Ściąganie prostych ramion na wyciągu', 'movement_pattern': 'isolation_lats', 'exercise_role': 'accessory',
        'equipment': 'cable', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['lats'], 'secondary_muscles': [],
    },
    {
        'name': 'Wzruszanie ramionami z hantlami', 'movement_pattern': 'isolation_traps', 'exercise_role': 'accessory',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 3, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'shortened',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 1, 'primary_muscles': ['traps'], 'secondary_muscles': [],
    },
    {
        'name': 'Uginanie ramion chwytem młotkowym', 'movement_pattern': 'isolation_biceps', 'exercise_role': 'accessory',
        'equipment': 'dumbbell', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'midrange',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['biceps'], 'secondary_muscles': [],
    },
    {
        'name': 'Uginanie ramion na modlitewniku na maszynie', 'movement_pattern': 'isolation_biceps', 'exercise_role': 'accessory',
        'equipment': 'machine', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 1, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 1, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['biceps'], 'secondary_muscles': [],
    },
    {
        'name': 'Francuskie wyciskanie sztangi łamanej leżąc', 'movement_pattern': 'isolation_triceps', 'exercise_role': 'accessory',
        'equipment': 'barbell', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 2,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'stretched',
        'loading_scheme': 'weight', 'joint_shoulder': 1, 'joint_elbow': 2, 'joint_knee': 0,
        'joint_lower_back': 0, 'primary_muscles': ['triceps'], 'secondary_muscles': [],
    },
    {
        'name': 'Spięcia brzucha na wyciągu', 'movement_pattern': 'isolation_abs', 'exercise_role': 'accessory',
        'equipment': 'cable', 'laterality': 'bilateral', 'sfr': 4, 'skill_requirement': 1,
        'stability': 2, 'recovery_cost': 1, 'axial_load': 1, 'length_bias': 'shortened',
        'loading_scheme': 'weight', 'joint_shoulder': 0, 'joint_elbow': 0, 'joint_knee': 0,
        'joint_lower_back': 1, 'primary_muscles': ['abs'], 'secondary_muscles': [],
    },
]


LEGACY_EXERCISE_NAMES = {
    'Przysiad ze sztangą': 'Barbell Back Squat',
    'Wyciskanie na suwnicy': 'Leg Press',
    'Martwy ciąg rumuński': 'Romanian Deadlift',
    'Martwy ciąg klasyczny': 'Conventional Deadlift',
    'Wyciskanie sztangi leżąc': 'Barbell Bench Press',
    'Wyciskanie hantli na ławce skośnej': 'Incline Dumbbell Press',
    'Wyciskanie na maszynie na klatkę piersiową': 'Machine Chest Press',
    'Wyciskanie sztangi nad głowę stojąc': 'Standing Barbell Overhead Press',
    'Wyciskanie hantli nad głowę siedząc': 'Seated Dumbbell Shoulder Press',
    'Wiosłowanie sztangą': 'Barbell Row',
    'Wiosłowanie hantlami z podparciem klatki piersiowej': 'Chest-Supported Dumbbell Row',
    'Wiosłowanie na wyciągu siedząc': 'Seated Cable Row',
    'Ściąganie drążka wyciągu górnego': 'Lat Pulldown',
    'Podciąganie na drążku': 'Pull-Up',
    'Przysiad bułgarski': 'Bulgarian Split Squat',
    'Unoszenie bioder ze sztangą': 'Barbell Hip Thrust',
    'Prostowanie nóg na maszynie': 'Leg Extension',
    'Uginanie nóg leżąc': 'Lying Leg Curl',
    'Wspięcia na palce stojąc na maszynie': 'Standing Calf Raise Machine',
    'Unoszenie hantli bokiem': 'Dumbbell Lateral Raise',
    'Unoszenie linki bokiem': 'Cable Lateral Raise',
    'Prostowanie ramion na wyciągu': 'Cable Triceps Pushdown',
    'Prostowanie ramion nad głową na wyciągu': 'Overhead Cable Triceps Extension',
    'Uginanie ramion z hantlami na ławce skośnej': 'Incline Dumbbell Curl',
    'Rozpiętki na wyciągu': 'Cable Chest Fly',
    'Przysiad z hantlem przy klatce piersiowej': 'Goblet Squat',
    'Przysiad na maszynie hack': 'Hack Squat Machine',
    'Przysiad na suwnicy Smitha': 'Smith Machine Squat',
    'Wykroki chodzone z hantlami': 'Dumbbell Walking Lunge',
    'Rozciąganie gumy przed sobą': 'Band Pull-Apart',
    'Martwy ciąg rumuński z hantlami': 'Dumbbell Romanian Deadlift',
    'Prostowanie tułowia na ławce rzymskiej 45°': '45-Degree Back Extension',
    'Uginanie nóg siedząc na maszynie': 'Seated Leg Curl',
    'Wspięcia na palce siedząc': 'Seated Calf Raise',
    'Pompki': 'Push-Up',
    'Pompki na poręczach z naciskiem na klatkę piersiową': 'Chest Dips',
    'Wyciskanie hantli leżąc': 'Dumbbell Bench Press',
    'Wymach kettlebellem': 'Kettlebell Swing',
    'Spacer farmera z hantlami': "Dumbbell Farmer's Carry",
    'Przyciąganie linki do twarzy': 'Face Pull',
    'Odwrotne rozpiętki na maszynie': 'Reverse Pec Deck',
    'Wiosłowanie hantlem jednorącz': 'One-Arm Dumbbell Row',
    'Wiosłowanie na TRX': 'TRX Row',
    'Podciąganie podchwytem': 'Chin-Up',
    'Ściąganie prostych ramion na wyciągu': 'Straight-Arm Cable Pulldown',
    'Wzruszanie ramionami z hantlami': 'Dumbbell Shrug',
    'Uginanie ramion chwytem młotkowym': 'Hammer Curl',
    'Uginanie ramion na modlitewniku na maszynie': 'Machine Preacher Curl',
    'Francuskie wyciskanie sztangi łamanej leżąc': 'EZ-Bar Skull Crusher',
    'Spięcia brzucha na wyciągu': 'Cable Crunch',
}


EXERCISE_FIELDS = (
    'movement_pattern', 'exercise_role', 'equipment', 'laterality', 'sfr',
    'skill_requirement', 'stability', 'recovery_cost', 'axial_load', 'length_bias',
    'loading_scheme', 'joint_shoulder', 'joint_elbow', 'joint_knee', 'joint_lower_back',
)


def exercise_batches():
    return [
        batch
        for name, batch in sorted(globals().items())
        if name.startswith('EXERCISES_BATCH_')
    ]


class Command(BaseCommand):
    help = 'Seed exercises and their muscle relationships.'

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0

        with transaction.atomic():
            for batch in exercise_batches():
                for exercise_data in batch:
                    muscle_names = exercise_data['primary_muscles'] + exercise_data['secondary_muscles']
                    muscles = {}
                    for muscle_name in muscle_names:
                        try:
                            muscles[muscle_name] = Muscle.objects.get(name=muscle_name)
                        except Muscle.DoesNotExist as exc:
                            raise CommandError(
                                f'Muscle "{muscle_name}" does not exist. Run seed_muscles first.'
                            ) from exc

                    defaults = {
                        field: exercise_data[field]
                        for field in EXERCISE_FIELDS
                    }
                    legacy_name = LEGACY_EXERCISE_NAMES.get(exercise_data['name'])
                    if legacy_name:
                        try:
                            exercise = Exercise.objects.get(name=legacy_name)
                        except Exercise.DoesNotExist:
                            pass
                        else:
                            if Exercise.objects.filter(name=exercise_data['name']).exists():
                                raise CommandError(
                                    f'Both legacy exercise "{legacy_name}" and translated '
                                    f'exercise "{exercise_data["name"]}" exist.'
                                )
                            exercise.name = exercise_data['name']
                            exercise.save(update_fields=['name'])

                    exercise, created = Exercise.objects.update_or_create(
                        name=exercise_data['name'],
                        defaults=defaults,
                    )
                    if created:
                        created_count += 1
                    else:
                        updated_count += 1

                    for muscle_name in exercise_data['primary_muscles']:
                        ExerciseMuscle.objects.update_or_create(
                            exercise=exercise,
                            muscle=muscles[muscle_name],
                            defaults={'is_primary': True},
                        )
                    for muscle_name in exercise_data['secondary_muscles']:
                        ExerciseMuscle.objects.update_or_create(
                            exercise=exercise,
                            muscle=muscles[muscle_name],
                            defaults={'is_primary': False},
                        )

        total_count = Exercise.objects.count()
        self.stdout.write(
            self.style.SUCCESS(
                f'Exercises created: {created_count}; updated: {updated_count}; '
                f'total: {total_count}.'
            )
        )