"""Puente 46. Partitura y efectos originales a dos relojes."""

import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
import subprocess

rng = np.random.default_rng(4618)
sr = 44100
mix = np.zeros((48 * sr, 2))


def put(t, y, p=0):
    j = round(sr * t)
    n = min(len(y), len(mix) - j)
    if n <= 0:
        return
    mix[j : j + n] += y[:n, None] * np.sqrt([1 - p, 1 + p])


def time(d):
    return np.arange(round(d * sr)) / sr


def sine(f, x):
    return np.sin(2 * np.pi * f * x)


def air(t, d, lo, hi, vol, pan=0, rise=0.01, decay=0.2):
    x = time(d)
    y = sosfilt(
        butter(3, [lo, hi], fs=sr, btype="bandpass", output="sos"),
        rng.normal(size=len(x)),
    )
    put(
        t,
        y / y.std() * vol * np.minimum(1, x / rise) * np.minimum(1, (d - x) / decay),
        pan,
    )


def hit(t, f, g, d, v, p=0):
    x = time(d)
    put(
        t,
        sine(f + (g - f) * x / (2 * d), x)
        * v
        * np.exp(-5 * x / d)
        * np.minimum(1, x / 0.003),
        p,
    )


def key(t, n, d, v, p=0, pad=False):
    x = time(d)
    f = 440 * 2 ** ((n - 69) / 12)
    if pad:
        y = (sine(f, x) + 0.43 * sine(f * 1.003, x) + 0.24 * sine(2 * f, x)) * np.sin(
            x * np.pi / d
        ) ** 1.3
    else:
        y = sum(
            sine(f * b, x) * a * np.exp(-x * b * 3.8 / d)
            for a, b in [(1, 1), (0.44, 2.001), (0.13, 3.002), (0.07, 4.01)]
        )
        y *= np.minimum(1, x / 0.007) * np.minimum(1, (d - x) / 0.13)
    for dt, g, pan in [
        (0, 1, p),
        (0.121, 0.14, -0.65),
        (0.249, 0.1, 0.61),
        (0.397, 0.05, -p),
    ]:
        put(t + dt, y * v * g, pan)


def pulse(t, v):
    hit(t, 106, 37, 0.35, v)
    hit(t + 0.145, 81, 32, 0.24, v * 0.62)


def click(t, p):
    hit(t, 1790 if p > 0 else 1370, 390, 0.051, 0.15, p)
    air(t, 0.034, 1500, 5900, 0.061, p, 0.001, 0.033)


def sweep(t):
    if t > 0:
        air(t - 0.59, 0.59, 90, 960, 0.089, -0.32, 0.56, 0.024)
    hit(t, 144, 24, 0.95, 0.41)
    air(t, 0.84, 36, 195, 0.105, 0.26, 0.006, 0.78)


# Felt keys and sustained harmonics in D minor
for t, notes, d in [
    (0, [38, 45, 57, 65], 3.1),
    (3.2, [34, 41, 53, 60], 4),
    (7, [36, 43, 52, 55], 4.2),
    (11, [41, 48, 57, 60], 2.6),
    (13.3, [45, 52, 61, 67], 2.1),
    (15.4, [38, 45, 51, 62], 4),
    (20.3, [38, 50, 57, 64], 3.6),
    (23.4, [34, 41, 53, 60], 3.8),
    (26.8, [31, 43, 53, 58], 3.4),
    (30, [34, 46, 53, 62], 3),
    (33, [36, 48, 55, 64], 3.3),
    (36, [33, 45, 52, 61], 2.61),
    (39.7, [34, 46, 53, 65], 3.2),
    (43, [41, 48, 57, 64], 2.85),
    (45.2, [38, 45, 53, 62], 3.1),
]:
    for j, n in enumerate(notes):
        key(t, n, d, 0.056 if j < 2 else 0.029, -0.52 + 0.34 * j, True)
        if j == 0:
            key(t, n + 12, d, 0.094)
for t, n in [
    (0, 81),
    (0.68, 76),
    (1.65, 74),
    (3.24, 69),
    (4.2, 72),
    (5.78, 77),
    (7.07, 76),
    (8.6, 72),
    (9.39, 69),
    (11, 77),
    (11.62, 79),
    (12.26, 81),
    (13.4, 84),
    (14.1, 79),
    (14.7, 76),
    (20.2, 86),
    (22.1, 81),
    (24.63, 79),
    (25.24, 77),
    (26, 76),
    (39.95, 74),
    (40.8, 77),
    (41.68, 81),
    (42.31, 79),
    (43, 77),
    (44.28, 76),
    (45.05, 69),
    (46.1, 74),
    (46.75, 76),
    (47.18, 74),
]:
    key(t, n, 2.61, 0.072, 0.22 * np.sin(t))
for i in range(28):
    key(
        26.8 + i * 0.414,
        [62, 69, 74, 77, 79, 77, 74, 69][i % 8],
        0.72,
        0.045,
        0.31 * (-1) ** i,
    )
for t in [0, 3.2, 15.4, 19.45, 38.65]:
    sweep(t)
for t in [
    1.65,
    6,
    8.3,
    10.1,
    15.5,
    16.32,
    17,
    17.6,
    18.09,
    18.54,
    19,
    26.8,
    28,
    29.13,
    30.14,
    31.08,
    32,
    32.82,
    33.6,
    34.31,
    35,
    35.68,
    36.33,
    36.93,
    37.48,
    38.02,
    38.49,
    44.86,
]:
    pulse(t, 0.21)
# Rain cut and return
for start, d in [(11, 8.45), (38.65, 9.35)]:
    for p in [-0.79, 0.79]:
        air(start, d, 1100, 9400, 0.014, p, 0.09, 0.045)
        air(start, d, 90, 630, 0.019, p, 0.15, 0.05)
    for j in range(113):
        hit(
            start + rng.random() * d,
            930 + rng.random() * 810,
            400,
            0.048,
            0.024,
            rng.uniform(-1, 1),
        )
air(3.2, 7.77, 88, 310, 0.021, -0.29, 0.55, 1.1)
for t in np.arange(11.08, 15.5, 0.39):
    air(t, 0.17, 190, 1800, 0.039, -0.37, 0.014, 0.15)
    hit(t, 186, 61, 0.15, 0.12)
for t in np.arange(26.8, 38.4, 0.32):
    air(t, 0.14, 126, 840, 0.041, 0.15, 0.008, 0.132)
    hit(t, 143, 46, 0.177, 0.109)
previous = 18
for frame in range(467, 928):
    t = frame / 24
    u = np.clip((t - 33) / 3, 0, 1)
    years = 18 + round(
        min(1, (t - 19.45) / 19.2 * (1.115 + 0.045 * u * u * (3 - 2 * u))) * 46
    )
    if years > previous:
        click(t, 0.48 * (-1) ** years)
    previous = years
assert previous == 64
for t in [0.06, 0.48, 0.9, 1.32, 1.74, 2.16, 2.58, 3, 19.4, 38.62]:
    click(t, 0.23)
# Engine, horn, brakes and pass-by
for start, d in [(15.01, 4.44), (38.65, 1.64)]:
    x = time(d)
    u = x / d
    env = np.minimum(x / 0.06, 1) * np.minimum(1, (d - x) / 0.035)
    for f in [46, 92, 184, 276]:
        put(start, sine(f * (1.07 - 0.17 * u), x) * env * 0.043, 0.26)
    for f in [194, 244, 389, 490]:
        put(
            start,
            sine(f * (1.01 - 0.019 * u), x) * env * 0.047 * np.minimum(1, x * 2),
            0.32,
        )
    air(start, d, 64, 316, 0.054, 0.39, 0.4, 0.03)
    air(start + 0.32, d - 0.32, 1450, 1710, 0.019, -0.43, 0.18, 0.052)
for t in (20.25, 23.9, 27.37, 30.55, 32.51, 34.14, 35.5, 36.6, 37.57):
    air(t, 0.61, 350, 1350, 0.023, 0, 0.22, 0.38)
    air(t + 0.17, 0.38, 1050, 2200, 0.012, 0.22, 0.09, 0.29)
mix *= np.minimum(1, np.arange(len(mix))[::-1, None] / (sr * 0.45))
write("base.wav", sr, (mix * 0.72).astype("float32"))
subprocess.run(
    [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-i",
        "base.wav",
        "-af",
        "loudnorm=I=-16:TP=-1.8:LRA=9",
        "-ar",
        "44100",
        "mix.wav",
    ],
    check=True,
)
