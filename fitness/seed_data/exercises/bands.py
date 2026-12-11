"""Resistance band isolation exercises.

The generator treats the band as always available, so these fill isolation
slots when the chosen equipment has nothing for the muscle. Tension rises
towards the end of the range (`shortened`, except overhead extensions), and
the load is hard to progress, so SFR stays at 3: any loaded option wins.
"""
from .builder import ex


def band(name, pattern, laterality, muscles, joints, length='shortened'):
    return ex(name, pattern, 'accessory', 'resistance_band', laterality,
              ratings=(3, 1, 1, 1, 1), length=length, loading='band_tension',
              joints=joints, muscles=muscles)


CHEST = {'chest': 1.0, 'front_delt': 0.5}
LATS = {'back': 1.0, 'triceps': 0.5, 'chest': 0.5}

EXERCISES = [
    band('Rozpiętki z gumą', 'isolation_chest', 'bilateral', CHEST, (1, 0, 0, 0)),
    band('Krzyżowanie gumy jednorącz', 'isolation_chest', 'unilateral', CHEST, (1, 0, 0, 0)),
    band('Unoszenie ramion bokiem z gumą', 'isolation_lateral_delt', 'bilateral',
         {'lateral_delt': 1.0}, (1, 0, 0, 0)),
    band('Unoszenie ramienia bokiem z gumą jednorącz', 'isolation_lateral_delt', 'unilateral',
         {'lateral_delt': 1.0}, (1, 0, 0, 0)),
    band('Uginanie ramion z gumą', 'isolation_biceps', 'bilateral',
         {'biceps': 1.0}, (0, 1, 0, 0)),
    band('Uginanie ramion z gumą chwytem młotkowym', 'isolation_biceps', 'bilateral',
         {'biceps': 1.0}, (0, 1, 0, 0)),
    band('Prostowanie ramion z gumą zaczepioną nad głową', 'isolation_triceps', 'bilateral',
         {'triceps': 1.0}, (0, 1, 0, 0)),
    band('Prostowanie ramion nad głową z gumą', 'isolation_triceps', 'bilateral',
         {'triceps': 1.0}, (1, 2, 0, 0), length='stretched'),
    band('Ściąganie gumy prostymi ramionami', 'isolation_lats', 'bilateral', LATS, (1, 0, 0, 0)),
    band('Uginanie nóg z gumą leżąc', 'isolation_hamstrings', 'bilateral',
         {'hamstrings': 1.0}, (0, 0, 1, 0)),
    band('Wzruszanie ramionami z gumą', 'isolation_traps', 'bilateral',
         {'traps': 1.0}, (0, 0, 0, 0)),
]
