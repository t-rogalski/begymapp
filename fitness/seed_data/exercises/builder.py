"""Compact constructor for exercise seed rows.

Muscle weights follow the hypertrophy table "Exercises and Muscle Groups
Trained" (Helms): primary muscle group -> 1.0 (a full set), secondary ->
0.5. Lats, scapular retractors and erectors share one `back` muscle (the
highest weight wins); `traps` stay separate; isolation exercises train only their target muscle. Kept in data, not logic.
`rir_only` marks bodyweight exercises prescribed by RIR alone (no rep range).
"""


def ex(name, pattern, role, equipment, laterality, *, ratings, length, loading,
       joints, muscles, rir_only=False):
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
        'rir_only': rir_only,
        'joint_shoulder': shoulder,
        'joint_elbow': elbow,
        'joint_knee': knee,
        'joint_lower_back': lower_back,
        'muscles': muscles,
    }
