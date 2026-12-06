"""Human-readable warnings derived from a computed MuscleVolume."""
from .results import VolumeWarning, WarningCode


def muscle_warnings(volume, sessions):
    target = volume.target
    trained = [entry for entry in volume.per_session if entry.trained]
    names = {session.id: session.name for session in sessions}
    warnings = []

    if volume.frequency < target.freq_min:
        warnings.append(_warning(
            WarningCode.FREQUENCY_LOW,
            volume.muscle,
            f'Trenowany {volume.frequency}x w tygodniu, '
            f'zalecane {target.freq_min}-{target.freq_max}x.',
        ))
    elif volume.frequency > target.freq_max:
        warnings.append(_warning(
            WarningCode.FREQUENCY_HIGH,
            volume.muscle,
            f'Trenowany {volume.frequency}x w tygodniu, '
            f'zalecane maksymalnie {target.freq_max}x.',
        ))

    low = [entry for entry in trained if entry.reps < target.session_min]
    if low:
        warnings.append(_warning(
            WarningCode.VOLUME_LOW,
            volume.muscle,
            f'Za mało powtórzeń w: {_session_list(low, names)} '
            f'(zalecane {target.session_min:g}-{target.session_max:g} na sesję).',
        ))

    high = [entry for entry in volume.per_session if entry.reps > target.session_max]
    if high:
        warnings.append(_warning(
            WarningCode.VOLUME_HIGH,
            volume.muscle,
            f'Za dużo powtórzeń w: {_session_list(high, names)} '
            f'(maksymalnie {target.session_max:g} na sesję).',
        ))
    return warnings


def _session_list(entries, names):
    return ', '.join(
        f'{names.get(entry.session_id, entry.session_id)} ({entry.reps:g})'
        for entry in entries
    )


def _warning(code, muscle, message):
    return VolumeWarning(code=code, muscle=muscle, message=message)
