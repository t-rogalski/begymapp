import re

from django.utils import timezone
from django.core.exceptions import ValidationError

def validate_password(value):
    if len(value) < 8:
        raise ValidationError('Hasło musi mieć co najmniej 8 znaków.')
    if len(value) > 128:
        raise ValidationError('Hasło może mieć najwyżej 128 znaków.')
    if not re.search(r'[A-Z]', value):
        raise ValidationError('Hasło musi zawierać co najmniej jedną wielką literę.')
    if not re.search(r'[a-z]', value):
        raise ValidationError('Hasło musi zawierać co najmniej jedną małą literę.')
    if not re.search(r'\d', value):
        raise ValidationError('Hasło musi zawierać co najmniej jedną cyfrę.')

def validate_password_change(user, current_password, new_password, confirmation):
    errors = {}

    if not user.check_password(current_password):
        errors['current_password'] = 'Obecne hasło jest nieprawidłowe.'

    if new_password != confirmation:
        errors['new_password_confirmation'] = 'Hasła nie są takie same.'

    if current_password == new_password:
        errors['new_password'] = 'Nowe hasło musi się różnić od obecnego.'

    if errors:
        raise ValidationError(errors)

def validate_username(value):
    if len(value) < 3:
        raise ValidationError('Nazwa użytkownika musi mieć co najmniej 3 znaki.')
    if len(value) > 30:
        raise ValidationError('Nazwa użytkownika może mieć najwyżej 30 znaków.')
    if not re.match(r'^[a-zA-Z0-9_]+$', value):
        raise ValidationError('Nazwa użytkownika może zawierać tylko litery bez polskich znaków, cyfry i podkreślnik.')

def validate_birth_year(value):
    if value < 1900 or value > timezone.now().year:
        raise ValidationError('Rok urodzenia musi być z zakresu od 1900 do bieżącego roku.')

def validate_height_cm(value):
    if value < 50 or value > 300:
        raise ValidationError('Wzrost musi być z zakresu od 50 do 300 cm.')

def validate_weight_kg(value):
    if value < 20 or value > 500:
        raise ValidationError('Waga musi być z zakresu od 20 do 500 kg.')