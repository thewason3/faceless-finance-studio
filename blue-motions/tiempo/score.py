"""Partitura original en estéreo. Los tiempos coinciden con la voz sin recortes."""

import numpy as np
from scipy.signal import sosfilt, butter
from scipy.io.wavfile import read, write

R = 44100
rate, voice = read("voice.wav")
assert rate == R and voice.ndim == 1
track = np.zeros((56 * R, 2))
rng = np.random.default_rng(15)


def mix(at, w, gain, pan=0):
    i = round(at * R)
    x = w[: len(track) - i] * gain
    track[i : i + len(x)] += x[:, None] * np.sqrt([1 - pan, 1 + pan])


def tone(at, m, d, g, p=0, style="bell"):
    f = 440 * 2 ** ((m - 69) / 12)
    x = np.arange(int(R * d)) / R
    u = x / d
    z = x * f * 2 * np.pi
    if style == "bow":
        w = 0
        for a in [-0.002, 0.002]:
            phi = z * (1 + a) + 0.09 * np.sin(31 * x)
            w += (
                np.sin(phi)
                + 0.34 * np.sin(2 * phi)
                + 0.19 * np.sin(3 * phi)
                + 0.096 * np.sin(4 * phi)
            )
        w *= 0.52 * np.sin(np.pi * u) ** 0.8
    elif style == "bass":
        w = np.sin(z + 9 * (1 - np.exp(-x * 60))) * np.exp(-5 * u)
    else:
        w = sum(
            np.sin(z * k) * np.exp(-u * (3 + k)) / k**1.44 for k in [1, 2, 3.01, 5.16]
        )
    mix(at, w * np.minimum(1, x * 350) * np.minimum(1, (d - x) * 35), g, p)


def noise(at, d, lo, hi, g, p=0, attack=False):
    w = sosfilt(
        butter(2, [lo, hi], fs=R, btype="band", output="sos"),
        rng.normal(size=int(d * R)),
    )
    u = np.arange(len(w)) / len(w)
    mix(at, w / w.std() * (np.exp(-7 * u) if attack else np.sin(np.pi * u) ** 2), g, p)


def step(at, p=0):
    tone(at, 39, 0.21, 0.14, p, "bass")
    noise(at, 0.25, 230, 1940, 0.075, p, True)


def tick(at, p=0):
    noise(at, 0.086, 2700, 6500, 0.067, p, True)
    tone(at, 95, 0.12, 0.055, p)


# Pulso irregular y bajos durante el derrumbe y la carrera.
chords = [
    (33, 45, 52, 60, 64),
    (29, 41, 48, 57, 64),
    (36, 43, 52, 55, 62),
    (31, 43, 50, 59, 62),
]
for at, j in [
    (0, 0),
    (2.7, 1),
    (5, 3),
    (7, 2),
    (9.4, 1),
    (11, 0),
    (18.6, 0),
    (21, 1),
    (23, 3),
    (25, 0),
    (27, 1),
    (29, 3),
]:
    ch = chords[j]
    for k, m in enumerate(ch):
        tone(at, m, 2.64, 0.039 if k < 2 else 0.019, (k - 2) * 0.32, "bow")
    for k in range(8):
        tone(
            at + 0.234 * k,
            ch[[1, 2, 3, 2, 4, 2, 3, 1][k]] + 12,
            0.51,
            0.034,
            (-1) ** k * 0.52,
        )
    tone(at, ch[0], 1, 0.135, 0, "bass")
for at in [
    1.55,
    2.63,
    5,
    6,
    7,
    9.68,
    11.49,
    12.94,
    20.21,
    21.14,
    27.18,
    36.94,
    45.56,
    46.24,
]:
    tick(at)
for at in [
    1.9,
    2.67,
    6.84,
    9.84,
    12.83,
    20.55,
    22.54,
    24.78,
    26.96,
    31.28,
    36.18,
    38.12,
    46.28,
]:
    noise(at - 0.39, 0.72, 115, 1210, 0.018 if at>30 else 0.031)
for at in [9.64, 10.13, 10.6, 46.28]:
    tone(at, 27, 1.72, 0.22, 0, "bass")
    noise(at, 1.42, 42, 392, 0.086, 0, True)
for k in range(36):
    noise(9.7 + rng.random() * 1.42, 0.26, 530, 3640, 0.032, rng.uniform(-1, 1), True)
for p in [-0.7, 0.7]:
    for at, d in [(0, 3), (3, 9.8), (8.4, 4.56), (45.8, 7.7)]:
        noise(at, d, 2200, 9870, 0.009, p)
        noise(at, d, 72, 329, 0.017, p)
for j in range(3):
    tone(13 + j * 0.37, 89 - j * 7, 2, 0.04, (-1) ** j * 0.8)
for k in range(5):
    step(16.74 + 0.49 * k, -0.76 + 0.36 * k)
for k in range(9):
    step(21.1 + 0.41 * k, 0.46 * (-1) ** k)
noise(25, 2.75, 290, 4950, 0.042)
for j in range(25):
    tick(27.2 + 0.159 * j, 0.64 * (-1) ** j)
# La misma figura melódica vuelve con otra armonía en la despedida.
for j, h in enumerate(
    [
        69,
        76,
        72,
        71,
        64,
        69,
        76,
        72,
        71,
        69,
        67,
        64,
        60,
        67,
        72,
        71,
        69,
        64,
        72,
        76,
        79,
        76,
        72,
    ]
):
    at = 31.29 + j * 1.025
    tone(at, h, 2.79, 0.061 if j < 19 else 0.044, 0.39 * np.sin(j))
    tone(at + 0.05, h + 12, 1.84, 0.012, -0.53)
for at, j in [
    (31.4, 0),
    (34.2, 1),
    (37.51, 2),
    (40.6, 3),
    (43.2, 1),
    (46.17, 2),
    (49.5, 1),
    (52.57, 2),
]:
    for k, h in enumerate(chords[j]):
        tone(
            at + 0.043 * k, h, 4.11, 0.034 if at < 52 else 0.022, (k - 2) * 0.31, "bow"
        )
for at in [39.62, 40.62, 41.62, 44.77, 45.59]:
    tone(at, 35, 0.57, 0.125, 0, "bass")
    tick(at)
for d, g in [(0.113, 0.092), (0.237, 0.079), (0.412, 0.052)]:
    n = int(d * R)
    track[n:] += g * track[:-n, ::-1]
track[-R:] *= np.linspace(1, 0, R)[:, None]
track[: len(voice)] += voice[:, None] * (2.26 / 32768)
write("mix.wav", R, (np.tanh(track) * 30450).astype("int16"))
