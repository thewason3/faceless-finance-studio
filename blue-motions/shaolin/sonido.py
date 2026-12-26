"""Banda sonora original y diseño de sonido en estéreo."""

import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import read, write

sr, y = read("/tmp/shaovoz.wav")
voz = y.astype(float) / 32768
out = np.zeros((len(y), 2))
r = np.random.default_rng(184)
tau = np.pi * 2


def times(d):
    return np.arange(round(d * sr)) / sr


def add(at, w, pan=0):
    i = round(at * sr)
    size = min(len(w), len(out) - i)
    if size <= 0:
        return
    out[i : i + size] += w[:size, None] * np.sqrt([1 - pan, 1 + pan])


def noise(x, lo, hi):
    z = sosfilt(
        butter(2, [lo, hi], fs=sr, btype="band", output="sos"), r.normal(size=len(x))
    )
    return z / np.std(z)


def whizz(at, d, level=0.051, pan=0):
    x = times(d)
    add(at, level * noise(x, 270, 2500) * np.sin(x * np.pi / d) ** 3, pan)


def boom(at, v):
    x = times(0.79)
    add(
        at,
        (
            0.32 * np.sin(tau * (43 * x + 2.8 * (1 - np.exp(-55 * x)))) * np.exp(-7 * x)
            + noise(x, 70, 430) * 0.125 * np.exp(-5 * x)
            + noise(x, 520, 5400) * 0.078 * np.exp(-29 * x)
        )
        * v,
    )
    for _ in range(12):
        x = times(0.14)
        add(
            at + r.uniform(0.032, 0.41),
            noise(x, 700, 4100) * np.exp(-60 * x) * 0.039 * v,
            r.uniform(-0.7, 0.7),
        )


def note(at, n, v, d=0.43, pan=0):
    x = times(d)
    a = x * 440 * 2 ** ((n - 69) / 12) * tau
    w = (
        np.sin(a + 0.6 * np.sin(2 * a) * np.exp(-25 * x))
        + 0.37 * np.sin(2 * a)
        + 0.17 * np.sin(3.003 * a)
    )
    add(at, w * v * np.minimum(x * 390, 1) * np.exp(-5 * x / d), pan)


# Tres secciones musicales originales. Se corta el ambiente al romperse la red.
for start, stop, step, roots in [
    (0, 4.03, 0.32, [40, 43, 38]),
    (5.18, 13.71, 0.35, [40, 36, 43, 38]),
    (14.16, 30.13, 0.39, [38, 41, 43, 36]),
    (31.9, 40.27, 0.32, [40, 36, 45, 38]),
    (42.2, 46.64, 0.25, [38, 39, 40, 41]),
    (49.89, 56, 0.54, [38, 34, 33]),
]:
    for i, t in enumerate(np.arange(start, stop, step)):
        n = roots[i // 4 % len(roots)]
        if not i % 2:
            note(t, n, 0.061, 0.92)
        if start == 14.16:
            note(
                t,
                n + [24, 31, 29, 19, 24, 27, 31, 36][i % 8],
                0.045,
                1.47,
                (-1) ** i * 0.42,
            )
        elif i % 4 != 2:
            note(t, n + [19, 24, 22, 15][i % 4], 0.031, 0.57, -0.2)
        if t < 48 and i % 2 == 0:
            boom(t, 0.19)
        if t < 44:
            x = times(0.1)
            add(t + step * 0.52, 0.016 * noise(x, 3400, 10000) * np.exp(-48 * x), 0.25)
for a, d in [(0, 13.95), (33.18, 14.65)]:
    for p in [-0.77, 0.77]:
        x = times(d)
        add(
            a,
            (0.009 + 0.003 * np.sin(x * 4))
            * (noise(x, 420, 2300) + noise(x, 150, 500))
            * np.minimum(1, (d - x) * 6),
            p,
        )
for a in [
    1.23,
    2.68,
    5.1,
    6.24,
    8.51,
    10.96,
    14.12,
    15.75,
    17.56,
    18.72,
    20.4,
    22.91,
    24,
    25.75,
    28.28,
    31.83,
    33.15,
    35.93,
    37.39,
    38.84,
    42.15,
    45.48,
    49.84,
    52.96,
]:
    whizz(a - 0.18, 0.34, 0.025, (-1) ** int(a) * 0.67)
for a, d in [(0, 4.1), (14.15, 3.3), (42.2, 1.05)]:
    for j, t in enumerate(np.arange(a, a + d, 0.34)):
        boom(t, 0.175)
        whizz(t, 0.094, 0.02, 0.45 * (-1) ** j)
for j in range(6):
    t = 20.41 + j * 0.241
    x = times(0.39)
    add(t, noise(x, 860, 8900) * np.exp(-10 * x) * 0.046, 0.45 * (-1) ** j)
    for k in range(7):
        note(t + 0.018 * k, r.integers(75, 94), 0.012, 0.123, r.uniform(-0.7, 0.7))
for j in range(3):
    whizz(21.88 + 0.42 * j, 0.26, 0.061, (-1) ** j * 0.68)
for t in [7.04, 18.64, 43.87, 46.79, 54.32]:
    boom(t, 1.23 if t > 40 else 0.79)
for t in [14.2, 23, 31.92, 49.96, 54.37]:
    for j, n in enumerate([62, 69, 81, 89]):
        note(t, n, 0.046 / (1 + j * 0.48), 3.4, 0.28 * (-1) ** j)
x = times(0.62)
add(7.6, 0.051 * np.sin(tau * (724 * x - 430 * x * x)) * np.sin(np.pi * x / 0.62))
x = times(2.86)
add(
    43.9,
    (0.034 * noise(x, 120, 1340) + 0.034 * np.sin(tau * (83 * x + 45 * x * x)))
    * np.sin(x * np.pi / 2.86),
)
for j in range(20):
    x = times(0.16)
    add(
        46.78 + j * 0.013,
        0.064 * noise(x, 920, 6910) * np.exp(-x * 49),
        r.uniform(-1, 1),
    )
for t in [48.34, 49.19]:
    boom(t, 0.31)
out = out * 0.83 + voz[:, None] * 0.78
write("/tmp/shaomix.wav", sr, out.astype("f"))
