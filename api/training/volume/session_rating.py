"""Rating rules shared by every muscle (weekly and per-session status)."""
from .results import SessionVolume, VolumeStatus


def rate(value, minimum, maximum):
    if value < minimum:
        return VolumeStatus.LOW
    if value > maximum:
        return VolumeStatus.HIGH
    return VolumeStatus.OK


def rate_session(session_id, sets, target, threshold):
    return SessionVolume(
        session_id=session_id,
        sets=round(sets, 1),
        status=rate(sets, target.session_min, target.session_max),
        intensity=round(sets / target.session_ideal, 2) if target.session_ideal else 0.0,
        trained=sets >= threshold,
    )


def weekly_status(weekly, frequency, sets_by_session, target):
    """Low wins over high: missing stimulus is the bigger problem.

    Frequency has only a lower bound here. freq_max is the recommended
    range shown to the user, not a limit: with equal weekly volume, training
    a muscle more often has little effect on hypertrophy.
    """
    if frequency < target.freq_min or weekly < target.weekly_min:
        return VolumeStatus.LOW
    if (weekly > target.weekly_max
            or any(sets > target.session_max for sets in sets_by_session)):
        return VolumeStatus.HIGH
    return VolumeStatus.OK
