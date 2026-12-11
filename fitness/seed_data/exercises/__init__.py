from .bands import EXERCISES as BANDS
from .bodyweight import EXERCISES as BODYWEIGHT
from .core import EXERCISES as CORE
from .legs import EXERCISES as LEGS
from .pull import EXERCISES as PULL
from .push import EXERCISES as PUSH
from .push_isolation import EXERCISES as PUSH_ISOLATION

ALL_EXERCISES = [*LEGS, *PUSH, *PUSH_ISOLATION, *PULL, *CORE, *BODYWEIGHT, *BANDS]
