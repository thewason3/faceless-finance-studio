"""Comprueba el agarre muestreando los centros de las palmas en coordenadas de mundo."""

import numpy as np
from PIL import Image
import film as f

f.s.draw = lambda *a: Image.new("RGB", (1, 1))
original = f.actor


def registrar(*args, **kwargs):
    result = original(*args, **kwargs)
    role = args[2] if len(args) > 2 else 0
    if role in (0, 1):
        hands[role] = (f.s.palms[1 - role] @ [0, -0.48, 0.01, 1])[:3]
    return result


f.actor = registrar
deltas = []
for frame in range(35 * 24, 38 * 24 + 10):
    hands = {}
    f.shot(frame / 24)
    deltas.append(hands[1] - hands[0])
d = np.array(deltas)
print("Separación entre centros, rango XYZ", d.min(0), d.max(0))
print("Distancia máxima", np.linalg.norm(d, axis=1).max())
print("Ancho combinado de las dos semipalmas", 0.125 * (1 + 0.70))
assert abs(d[:, 2]).max() < 0.09
assert abs(d[:, 1]).max() < 0.12
assert min(d[:, 0]) > 0.14 and max(d[:, 0]) < 0.28
