"""Banda sonora original y diseño de sonido en estéreo."""

import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import read, write

sr, y = read("/tmp/ariavoz.wav")
voz = y.astype(float) / 32768
out = np.zeros((len(y), 2), np.float32)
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


# Escenas y motivos escritos para el largometraje.
motifs = [
    (
        [38, 34, 41, 36],
        [74, 69, 65, 69, 70, 65, 62, 60, 65, 69, 72, 76, 79, 76, 72, 67],
        0.21,
    ),
    (
        [41, 48, 45, 46],
        [69, 65, 64, 60, 67, 64, 72, 67, 76, 72, 69, 64, 62, 65, 70, 69],
        0.39,
    ),
    (
        [38, 41, 36, 33],
        [65, 62, 57, 60, 65, 69, 60, 64, 62, 60, 55, 64, 61, 57, 64, 67],
        0.49,
    ),
    (
        [43, 41, 46, 38],
        [67, 74, 70, 62, 69, 72, 65, 60, 70, 65, 62, 58, 62, 65, 69, 72],
        0.28,
    ),
    (
        [36, 40, 41, 43],
        [72, 76, 79, 74, 76, 71, 67, 64, 69, 72, 76, 81, 79, 74, 71, 67],
        0.33,
    ),
]
for start, end, k in [
    (0, 13, 0),
    (14, 19, 2),
    (21, 26, 0),
    (28, 40, 1),
    (41, 53, 4),
    (57, 68, 2),
    (72, 78, 3),
    (81, 97, 4),
    (99, 112, 3),
    (115, 126, 1),
    (128, 143, 2),
    (144, 154, 3),
    (157, 168, 4),
    (171, 182, 1),
    (186, 205, 0),
    (208, 211, 2),
    (215, 224, 3),
    (226, 237, 0),
    (240, 252, 2),
    (253, 259, 3),
    (263, 272, 4),
    (274, 286, 1),
    (288, 306, 3),
    (309, 324, 2),
    (326, 334, 1),
    (337, 343, 3),
    (345, 363, 2),
    (368, 382, 4),
    (386, 400, 1),
    (401, 414, 2),
    (415, 430, 4),
    (431, 441, 1),
    (445, 458, 3),
    (460, 470, 2),
    (473, 482, 1),
    (484, 493, 2),
    (496, 504, 0),
    (507, 518, 3),
    (520, 554, 0),
    (558, 568, 4),
    (572, 585, 3),
    (586, 609, 2),
    (611, 620, 1),
    (621, 632, 2),
    (637, 642, 0),
    (643, 652, 4),
    (657, 677, 1),
    (678, 689, 4),
    (690, 701, 1),
]:
    roots, mel, dt = motifs[k]
    for j, t in enumerate(np.arange(start, end, dt)):
        root = roots[j // 4 % 4]
        p = mel[j % 16]
        v = min(1, (end - t) / 1.4) * (0.69 if k in [1, 2] else 0.88)
        if not j % 2:
            note(t, root, 0.061 * v, dt * 3.14)
        if j % 8 != 7 and (j % 2 == 0 or k != 2):
            note(t, p, 0.036 * v, 0.58, (-1) ** j * 0.51)
        if j % 4 == 0:
            flute(t, root + 12, dt * 4.4, 0.033 * v, 0.22)
            flute(t, root + 19, dt * 4.2, 0.018 * v, -0.47)
            if k in (0, 3):
                boom(t, 0.245 * v)
        if j % 8 == 2 and k != 0:
            flute(t, p, dt * 2.7, 0.024 * v, -0.3)
        if j % 16 == 14:
            note(t + 0.12, p + 12, 0.014 * v, 0.76, 0.5)
for a, b in [(0, 21), (531.15, 556), (637, 642)]:
    for t in np.arange(a, b, 0.235):
        for dt in [0, 0.086]:
            x = times(0.113)
            add(
                t + dt,
                (0.083 * np.sin(tau * 137 * x) + 0.025 * noise(x, 210, 1500))
                * np.exp(-33 * x),
                r.uniform(-0.45, 0.45),
            )
for t in [
    9,
    17.8,
    21,
    27,
    30.7,
    60,
    91,
    99,
    114,
    128,
    144,
    155,
    186,
    200,
    205,
    225,
    230,
    237,
    255,
    259.23,
    292.4,
    317,
    367,
    410,
    444,
    460,
    482,
    505,
    524,
    531,
    536,
    539,
    541,
    555,
    559,
    572,
    580,
    605,
    622,
    637,
    643,
    667,
    702.83,
]:
    whizz(
        t - 0.21,
        0.5,
        0.024 if t not in [259.23, 536, 539, 541] else 0.047,
        r.uniform(-0.63, 0.63),
    )
for t in [
    19,
    41.8,
    65,
    91,
    155.45,
    199.8,
    235.6,
    259.64,
    292.3,
    443.98,
    504.7,
    506,
    525,
    555.7,
    559.56,
    606.4,
    635,
    653.1,
    702.91,
]:
    boom(t, 1.021 if t in [235.6, 259.64, 506, 702.91] else 0.61)
for t in [
    12,
    72.3,
    73.6,
    90.2,
    92.2,
    123,
    164.35,
    213.43,
    217,
    333.8,
    375.75,
    418,
    435.11,
    453.73,
    485.45,
    492.6,
    515,
    569,
    595,
    649,
    696.2,
]:
    chime(t, 0.024)
for t in [42, 45, 56, 82, 169.7, 283.4, 408, 423, 496.7, 667, 695]:
    for j in range(4):
        x = times(0.16)
        add(
            t + 0.29 * j,
            (0.09 * np.sin(tau * 218 * x) + 0.041 * noise(x, 380, 2130))
            * np.exp(-x * 28),
            0.29,
        )
for t in [80, 81, 107, 447, 448, 449]:
    for n in [57, 64, 69]:
        flute(t, n, 0.78, 0.038)
for a in [144, 158, 189, 202, 227, 237, 369, 398, 434, 531, 560, 649, 703]:
    x = times(4.14)
    add(a, 0.011 * noise(x, 92, 1290) * np.sin(x * np.pi / 4.14), -0.24)
for t in [199.71, 225.2, 233.7, 383.46, 385.2, 559.3, 650.55]:
    x = times(1.04)
    add(
        t,
        0.036
        * (noise(x, 92, 470) + np.sin(tau * (107 * x - 33 * x * x)))
        * np.sin(np.pi * x / 1.04) ** 2,
    )
for a, b in [(144, 181), (369, 381), (395, 441), (656, 690)]:
    for t in np.arange(a, b, 3.3):
        for j in range(3):
            flute(
                t + r.random() * 0.31,
                r.integers(83, 94),
                0.132,
                0.008,
                r.uniform(-1, 1),
            )
for a in [259.66, 505.8, 526.1, 703]:
    for j in range(24):
        x = times(0.4)
        add(
            a + r.random() * 0.58,
            noise(x, 720, 5100) * 0.048 * np.exp(-23 * x),
            r.uniform(-1, 1),
        )
for a, b in [(401, 444), (650, 656), (703, 707)]:
    for t in np.arange(a, b, 0.12):
        x = times(0.082)
        add(
            t + r.random() * 0.04,
            noise(x, 480, 1900) * r.uniform(0.003, 0.019) * np.exp(-52 * x),
            r.uniform(-1, 1),
        )
# Compensación progresiva por bloques, sin alterar la cadencia
rms = np.array(
    [np.sqrt(np.mean(voz[j : j + sr * 6] ** 2)) for j in range(0, len(voz), sr * 6)]
)
gains = np.clip(0.153 / np.maximum(rms, 0.01), 0.72, 1.42)
for j, g in enumerate(gains):
    p = slice(j * sr * 6, (j + 1) * sr * 6)
    voz[p] *= np.linspace(gains[max(0, j - 1)], g, len(voz[p]))
out *= 0.89
out += voz[:, None]
out[-2400:] *= np.linspace(1, 0, 2400)[:, None]
write("/tmp/ariamix.wav", sr, out)
