"""Human-readable warnings derived from a computed MuscleVolume."""
from .results import VolumeWarning, WarningCode


def muscle_warnings(volume, sessions):
    target = volume.target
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

    if volume.weekly_sets < target.weekly_min:
        warnings.append(_warning(
            WarningCode.VOLUME_LOW,
            volume.muscle,
            f'Za mało serii: {volume.weekly_sets:g} w tygodniu '
            f'(zalecane {target.weekly_min:g}-{target.weekly_max:g}).',
        ))
    elif volume.weekly_sets > target.weekly_max:
        warnings.append(_warning(
            WarningCode.VOLUME_HIGH,
            volume.muscle,
            f'Za dużo serii: {volume.weekly_sets:g} w tygodniu '
            f'(maksymalnie {target.weekly_max:g}).',
        ))

    high = [entry for entry in volume.per_session if entry.sets > target.session_max]
    if high:
        warnings.append(_warning(
            WarningCode.VOLUME_HIGH,
            volume.muscle,
            f'Za dużo serii w jednej sesji: {_session_list(high, names)} '
            f'(maksymalnie {target.session_max:g} na sesję).',
        ))
    return warnings


def _session_list(entries, names):
    return ', '.join(
        f'{names.get(entry.session_id, entry.session_id)} ({entry.sets:g})'
        for entry in entries
    )


def _warning(code, muscle, message):
    return VolumeWarning(code=code, muscle=muscle, message=message)
