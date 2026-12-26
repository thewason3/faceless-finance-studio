"""Banda sonora original y diseño de sonido en estéreo."""

import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import read, write

sr, y = read("narracion.wav")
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


for i in range(78):
    t = 0.65 + 0.427 * i
    if 16.76 < t < 19.1 or 28.51 < t < 31.61:
        continue
    bass = [38, 41, 34, 33, 38, 45, 43, 37][i // 4 % 8]
    if i % 2 == 0:
        note(t, bass, 0.096, 0.71)
        x = times(0.24)
        add(
            t,
            0.079
            * np.sin(tau * (51 * x + 2 * (1 - np.exp(-48 * x))))
            * np.exp(-18 * x),
        )
    if i % 4 in [1, 2, 3]:
        note(t + 0.06, bass + [19, 24, 27, 31][i % 4], 0.04, 0.31, 0.27)
    if i % 4 == 3:
        x = times(0.14)
        add(t, noise(x, 850, 4400) * 0.036 * np.exp(-32 * x))
    for dt in [0.214, 0.32] if 19 < t < 25 else [0.214]:
        x = times(0.043)
        add(t + dt, noise(x, 6000, 12100) * 0.017 * np.exp(-76 * x), -0.35)
for i, t in enumerate([0.012, 0.30]):
    whizz(t, 0.196, 0.028, 0.59 * (-1) ** (i + 1))
for start, d, n in [
    (0.664, 0.55, 3),
    (9.74, 0.59, 3),
    (21.22, 0.56, 2),
    (22.43, 0.49, 2),
    (24.29, 1, 1),
    (30.53, 1, 1),
]:
    for j in range(n):
        t = start + d * j
        whizz(t - 0.12, 0.16, 0.038)
        boom(t, 0.79 if j else 1)
for t in [2.24, 4.47, 7.57, 11.57, 13.43, 15.44, 18.21, 25, 28.48, 31.66]:
    whizz(t - 0.09, 0.22)
for t in [
    6.09,
    8.21,
    8.48,
    8.94,
    14.5,
    14.65,
    15.57,
    16.08,
    16.68,
    26.93,
    27.28,
    27.67,
    31.2,
]:
    note(t, 76 + int(t * 10) % 8, 0.052, 0.28)
for t in [5, 5.46, 5.93]:
    boom(t, 0.21)
for t in [17.19, 17.37, 17.91, 18.08]:
    note(t, 35, 0.147, 0.39)
boom(18.47, 0.73)
for t in [9.18, 19.34, 19.72, 20.22, 20.41, 20.8, 33.35]:
    boom(t, 0.42)
    x = times(0.39)
    add(t, noise(x, 180, 2500) * np.exp(-12 * x) * 0.1 * (np.sin(130 * x) > 0.35))
whizz(23.33, 1.48, 0.081)
for h in [319, 402]:
    x = times(0.76)
    add(
        23.51,
        0.029 * np.sin(tau * h * (1.06 * x - 0.07 * x * x)) * np.sin(np.pi * x / 0.76),
    )
x = times(1.44)
add(31.76, np.sin(tau * (610 * x - 193 * x * x)) * 0.035 * np.sin(np.pi * x / 1.44))
for i, n in enumerate([50, 57, 64, 62, 74]):
    note(33.36 + i * 0.32, n, 0.11, 0.64)
x = times(1.97)
add(33.26, 0.041 * noise(x, 100, 380) * np.sin(np.pi * x / 1.97))
env = np.repeat(np.sqrt(np.mean(voz.reshape(-1, 960) ** 2, axis=1)), 960)
env = np.convolve(env[::480], np.ones(11) / 11, mode="same").repeat(480)
mix = out * (1 - 0.52 * np.clip(env[:, None] * 6, 0, 1)) + 0.82 * voz[:, None]
mix[-3200:] *= np.linspace(1, 0, 3200)[:, None]
write("/tmp/peso-mix.wav", sr, mix.astype("f4"))
