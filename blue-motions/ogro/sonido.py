"""Banda sonora original y diseño de sonido en estéreo."""

import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import read, write

sr, y = read("/tmp/reinovoz.wav")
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


# Pizzicato, flautas y cuerdas de aventura. Silencio cómico tras la silla.
def flute(t, n, d, v, pan=0):
    x = times(d)
    a = tau * 440 * 2 ** ((n - 69) / 12) * x + 0.078 * np.sin(x * 31)
    add(
        t,
        (np.sin(a) + 0.274 * np.sin(2 * a) + 0.099 * np.sin(3 * a))
        * v
        * np.sin(np.pi * x / d) ** 0.62,
        pan,
    )


def chime(t, v):
    for j in range(4):
        x = times(0.47)
        add(
            t + j * 0.067,
            v
            * (
                np.sin(tau * [1319, 1976, 1760, 2637][j] * x)
                + 0.36 * np.sin(tau * 3212 * x)
            )
            * np.exp(-12 * x),
            (-1) ** j * 0.45,
        )


for a, b, step, bass, tune in [
    (0, 3.74, 0.28, [45, 41, 38, 40], [76, 73, 69, 71, 72, 69, 65, 64]),
    (4.14, 6.28, 0.385, [38, 37], [62, 57, 53, 52]),
    (6.87, 11.21, 0.203, [38, 41, 43, 45], [62, 65, 69, 76, 74, 72, 69, 67]),
    (11.9, 14.08, 0.29, [41, 40], [69, 72, 76, 79]),
    (15.85, 18.36, 0.275, [37, 38, 41], [65, 64, 58, 57]),
    (
        18.69,
        24.83,
        0.288,
        [41, 45, 46, 48],
        [72, 69, 65, 67, 69, 72, 76, 74, 70, 74, 77, 76],
    ),
    (26.92, 29.59, 0.37, [41, 46], [69, 72, 76, 81, 77, 74, 70, 69]),
    (29.61, 33.35, 0.254, [45, 41, 38, 40], [76, 73, 69, 71, 72, 69, 65, 64]),
    (36.1, 38.56, 0.159, [38, 41, 43, 45], [62, 69, 74, 77, 81, 77, 76, 74]),
]:
    for j, t in enumerate(np.arange(a, b, step)):
        n = bass[(j // 4) % len(bass)]
        p = tune[j % len(tune)]
        if j % 2 == 0:
            note(t, n, 0.071, 0.83)
        note(t, p, 0.036, 0.51, (-1) ** j * 0.32)
        if j % 4 == 0:
            flute(t, p - 12, 0.72, 0.026, 0.41)
            flute(t, n + 7, 0.91, 0.036, -0.44)
        if 6.81 < t < 11.18 or t > 36:
            boom(t, 0.21 if j % 2 == 0 else 0.078)
for t in [0, 0.69, 1.33, 2.24, 17.43, 29.9, 30.35, 31.96, 34.54]:
    chime(t, 0.038)
for t in [
    2.3,
    5.45,
    6.83,
    8.48,
    10.77,
    11.83,
    13.68,
    14.21,
    15.81,
    17.34,
    18.68,
    22.41,
    23.78,
    28.4,
    31.47,
    36.1,
]:
    whizz(t - 0.149, 0.31, 0.031, -0.46 if t % 2 > 1 else 0.46)
for a, b in [(5.54, 0.81), (10.99, 1.21), (14.41, 0.87), (17.34, 0.41), (36.09, 0.65)]:
    boom(a, b)
for j in range(13):
    x = times(0.41)
    f = 340 + r.uniform(0, 1300)
    add(
        14.417 + j * 0.024,
        0.058 * np.sin(x * tau * f) * np.exp(-x * 25),
        r.uniform(-0.72, 0.72),
    )
for t in np.arange(6.9, 10, 0.192):
    x = times(0.19)
    add(t, 0.039 * (noise(x, 320, 1300) + np.sin(tau * 176 * x)) * np.exp(-29 * x))
for t in [7.12, 7.81, 8.19, 27, 27.36, 27.57]:
    flute(t, r.choice([86, 88, 91]), 0.26, 0.029, r.uniform(-0.7, 0.7))
x = times(2.82)
add(8.49, 0.021 * noise(x, 76, 440) * np.sin(x * np.pi / 2.82))
x = times(1.05)
add(
    9.93,
    (noise(x, 92, 490) + 0.5 * np.sin(tau * (94 * x - 36 * x * x)))
    * np.sin(np.pi * x) ** 2
    * 0.039,
)
for t in (22.74, 23.34):
    x = times(0.166)
    add(t, noise(x, 510, 7750) * 0.039 * np.exp(-14 * x))
for j in range(18):
    t = 23.78 + r.uniform(0, 0.89)
    x = times(0.084)
    add(
        t,
        0.041
        * np.sin(tau * (x * r.uniform(480, 1100) + x * x * 1110))
        * np.exp(-31 * x),
        r.uniform(-0.8, 0.8),
    )
for t in [24.98, 25.91]:
    x = times(0.69)
    add(
        t,
        0.024
        * noise(x, 118, 640)
        * (1 + 0.66 * np.sin(x * 126))
        * np.sin(np.pi * x / 0.69),
    )
for t in np.arange(36.18, 38.61, 0.217):
    for dt in [0, 0.078]:
        x = times(0.103)
        add(
            t + dt,
            (0.071 * np.sin(tau * 143 * x) + 0.036 * noise(x, 690, 1800))
            * np.exp(-32 * x),
        )
out = out * 0.91 + voz[:, None] * 0.89
out[-4300:] *= np.linspace(1, 0, 4300)[:, None]
write("/tmp/reinomix.wav", sr, out.astype("f"))
