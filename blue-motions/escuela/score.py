"""Partitura original en estéreo. Los tiempos coinciden con la voz sin recortes."""

import numpy as np
from scipy.signal import sosfilt, butter
from scipy.io.wavfile import read, write

R = 44100
rate, voice = read("voice.wav")
assert rate == R and voice.ndim == 1
track = np.zeros((49 * R, 2))
rng = np.random.default_rng(903)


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


def bend(t, a, b, d, g, pan=0, wobble=0):
    x = np.arange(int(R * d)) / R
    u = x / d
    hz = a * (b / a) ** u * (1 + wobble * np.sin(48 * x))
    q = 2 * np.pi * np.cumsum(hz) / R
    mix(t, (np.sin(q) + 0.19 * np.sin(q * 2.02)) * np.sin(np.pi * u) ** 0.76, g, pan)


def tap(t, p):
    noise(t, 0.135, 290, 2740, 0.054, p, True)
    tone(t, 43, 0.16, 0.086, p, "bass")


def inflate(t, d):
    noise(t, d, 480, 3800, 0.024, -0.16)
    bend(t, 156, 693, d, 0.064, 0.09, 0.076)
    bend(t + d - 0.099, 566, 206, 0.21, 0.097, 0, 0.09)
    tone(t + d, 42, 0.41, 0.117, 0, "bass")


# Pizzicatos con respuesta de marimba
for i, n in enumerate(
    [48, 43, 45, 41, 43, 48, 41, 43, 48, 45, 41, 43, 45, 43, 41, 43, 48, 41, 45, 43]
):
    s = 0.021 + i * 1.64
    if 8 < s < 10 or 29 < s < 33:
        continue
    for k in [0, 0.82]:
        tone(s + k, n - 12 if k == 0 else n - 5, 0.62, 0.067, 0, "bass")
    for k in [0.41, 1.23]:
        for j, v in enumerate([12, 15 if n == 45 else 16, 19]):
            tone(s + k + j * 0.017, n + v, 0.29, 0.031, (j - 1) * 0.41)
        noise(s + k, 0.12, 2300, 6600, 0.011, -0.22, True)
    for j, v in enumerate([19, 24, 19, 16 if n != 45 else 15]):
        if i % 2 == 0:
            tone(s + j * 0.206, n + v, 0.48, 0.036, 0.34)
for s in [0.05, 5.17, 18.74]:
    for i, v in enumerate([86, 83]):
        tone(s + i * 0.13, v, 0.84, 0.046, 0.17)
for s in [5.02, 10.55, 13.1, 15.68, 18.6, 23.11, 27.52, 36, 41.3, 43.37]:
    noise(s - 0.21, 0.415, 280, 2200, 0.041, 0.18)
for s in [9.24, 9.62, 10.01]:
    bend(s, 1810, 2070, 0.072, 0.035, 0.41)
    bend(s + 0.108, 1840, 2070, 0.081, 0.027, 0.44)
for s in [13.31, 13.68, 14.97]:
    bend(s, 571, 186, 0.156, 0.088, -0.27, 0.12)
    noise(s, 0.161, 375, 1660, 0.023, -0.26)
for s in [16.14, 16.81, 17.51, 18.8, 19.05, 19.31, 19.54, 19.79, 20.03]:
    tap(s, 0.33 * np.sin(14 * s))
for s, d in [
    (0.39, 1.57),
    (3.29, 0.62),
    (22.97, 1.49),
    (27.61, 1.33),
    (32.92, 0.45),
    (47.31, 0.93),
]:
    inflate(s, d)
for s in [29.72, 30.57, 31.29, 31.86, 32.34]:
    tone(s, 37, 0.37, 0.109, 0, "bass")
    tone(s + 0.13, 39, 0.32, 0.068, 0, "bass")
noise(33.31, 1.89, 80, 1810, 0.058)
bend(33.44, 131, 1220, 1.6, 0.061, 0.3)
for j in range(9):
    tone(
        33.56 + j * 0.157,
        [60, 62, 64, 67, 69, 72, 76, 79, 84][j],
        0.47,
        0.039,
        j * 0.122 - 0.5,
    )
for i, n in enumerate([41, 43, 48, 45, 41]):
    t = 35.61 + i * 1.61
    noise(t, 1.86, 89, 1030, 0.016, (-1) ** i * 0.36)
    for j, v in enumerate([0, 7, 12, 19]):
        tone(t + j * 0.086, n + v, 2.12, 0.018, (j - 2) * 0.25, "bow")
        tone(t + 0.37 * j, n + v + 12, 1.1, 0.052, 0.22)
bend(38.46, 230, 719, 1.98, 0.037, -0.23, 0.041)
for i in range(4):
    tone(43.53 + i * 0.083, 63 + i * 3, 0.78, 0.047, -0.31)
for i, v in enumerate([60, 67, 72, 76, 84]):
    tone(47.52 + i * 0.154, v, 0.89, 0.083, 0.24)
bend(48.25, 920, 214, 0.48, 0.064, -0.2, 0.12)
for d, g in [(0.096, 0.092), (0.224, 0.047), (0.383, 0.04)]:
    n = int(d * R)
    track[n:] += track[:-n, ::-1] * g
track[-R // 3 :] *= np.linspace(1, 0, R // 3)[:, None]
track[: len(voice)] += voice[:, None] * (1.65 / 32768)
write("mix.wav", R, (np.tanh(track) * 29800).astype("int16"))
