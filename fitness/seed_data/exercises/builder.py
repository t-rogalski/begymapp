"""Compact constructor for exercise seed rows.

Muscle weights are a calibration heuristic, kept in data (not logic):
1.0 prime mover (full set), 0.5 clear synergist, 0.25 minor contribution.
"""


def ex(name, pattern, role, equipment, laterality, *, ratings, length, loading,
       joints, muscles):
    sfr, skill, stability, recovery, axial = ratings
    shoulder, elbow, knee, lower_back = joints
    return {
        'name': name,
        'movement_pattern': pattern,
        'exercise_role': role,
        'equipment': equipment,
        'laterality': laterality,
        'sfr': sfr,
        'skill_requirement': skill,
        'stability': stability,
        'recovery_cost': recovery,
        'axial_load': axial,
        'length_bias': length,
        'loading_scheme': loading,
        'joint_shoulder': shoulder,
        'joint_elbow': elbow,
        'joint_knee': knee,
        'joint_lower_back': lower_back,
        'muscles': muscles,
    }
