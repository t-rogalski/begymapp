"""Shared rep-range validation for workout exercise serializers."""
from rest_framework import serializers


def rep_field():
    return serializers.IntegerField(
        min_value=1, max_value=32767, allow_null=True, required=False,
    )


def validate_rep_range(attrs, *, rir_only, instance=None):
    """Clear the range for RIR-only exercises; otherwise require a valid one."""
    if rir_only:
        attrs['rep_min'] = None
        attrs['rep_max'] = None
        return attrs
    rep_min = attrs.get('rep_min', getattr(instance, 'rep_min', None))
    rep_max = attrs.get('rep_max', getattr(instance, 'rep_max', None))
    missing = {
        field: 'To pole jest wymagane.'
        for field, value in (('rep_min', rep_min), ('rep_max', rep_max))
        if value is None
    }
    if missing:
        raise serializers.ValidationError(missing)
    if rep_max < rep_min:
        raise serializers.ValidationError({
            'rep_max': 'Maksymalna liczba powtórzeń nie może być '
            'mniejsza od minimalnej.',
        })
    return attrs
