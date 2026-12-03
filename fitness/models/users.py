from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models


class Equipment(models.TextChoices):
    BARBELL = 'barbell', 'Barbell'
    DUMBBELL = 'dumbbell', 'Dumbbell'
    CABLE = 'cable', 'Cable'
    MACHINE = 'machine', 'Machine'
    SMITH_MACHINE = 'smith_machine', 'Smith machine'
    KETTLEBELL = 'kettlebell', 'Kettlebell'
    RESISTANCE_BAND = 'resistance_band', 'Resistance band'
    PULL_UP_BAR = 'pull_up_bar', 'Pull-up bar'
    DIP_BAR = 'dip_bar', 'Dip bar'
    TRX = 'trx', 'TRX'
    BODYWEIGHT = 'bodyweight', 'Bodyweight'


class Injury(models.TextChoices):
    SHOULDER = 'shoulder', 'Shoulder'
    ELBOW = 'elbow', 'Elbow'
    KNEE = 'knee', 'Knee'
    LOWER_BACK = 'lower_back', 'Lower back'


class AppUserManager(BaseUserManager):
    def create_user(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError('Username is required.')

        user = self.model(
            username=self.model.normalize_username(username),
            **extra_fields,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user


class AppUser(AbstractBaseUser):
    class ExperienceLevel(models.TextChoices):
        BEGINNER = 'beginner', 'Beginner'
        INTERMEDIATE = 'intermediate', 'Intermediate'
        ADVANCED = 'advanced', 'Advanced'

    class Goal(models.TextChoices):
        HYPERTROPHY = 'hypertrophy', 'Hypertrophy'
        STRENGTH = 'strength', 'Strength'

    username = models.CharField(max_length=100, unique=True)
    birth_year = models.IntegerField()
    height_cm = models.IntegerField()
    weight_kg = models.DecimalField(max_digits=5, decimal_places=2)
    experience_level = models.CharField(
        max_length=20,
        choices=ExperienceLevel.choices,
    )
    goal = models.CharField(
        max_length=20,
        choices=Goal.choices,
        default=Goal.HYPERTROPHY,
    )
    available_equipment = models.JSONField(default=list)
    injuries = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    objects = AppUserManager()

    def __str__(self):
        return self.username


class BodyWeightLog(models.Model):
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1)
    date = models.DateField()

    class Meta:
        db_table = 'body_weight_log'
        indexes = [models.Index(fields=['user', 'date'])]

    def __str__(self):
        return f'{self.user} - {self.date}: {self.weight_kg} kg'
