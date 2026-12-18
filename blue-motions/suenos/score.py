"""Partitura original en estéreo. Los tiempos coinciden con la voz sin recortes."""

import numpy as np
from scipy.signal import sosfilt, butter
from scipy.io.wavfile import read, write

R = 44100
rate, voice = read("voice.wav")
assert rate == R and voice.ndim == 1
track = np.zeros((69 * R, 2))
rng = np.random.default_rng(71)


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


def chime(t, notes):
    for j, n in enumerate(notes):
        tone(t + j * 0.082, n, 0.76, 0.054, 0.44 * (-1) ** j)


# Motivo del cachorro, primero saltarín y luego suspendido.
D = [50, 57, 62, 66, 69]
G = [43, 55, 59, 62, 69]
A = [45, 57, 61, 64, 71]
Bm = [47, 54, 59, 62, 66]
for i, c in enumerate([D, G, Bm, A, G, A, Bm, G, A, D, G, D, Bm, G, A, G]):
    t = i * 2
    tone(t, c[0], 1.86, 0.064, 0, "bass")
    for k, n in enumerate([2, 4, 3, 1, 2, 3, 4, 3]):
        tone(t + k * 0.25, c[n], 0.74, 0.035 if k % 2 else 0.052, (-1) ** k * 0.36)
    if i < 10:
        for dt in [0.5, 1.5]:
            noise(t + dt, 0.126, 2500, 7000, 0.012, 0.25, True)
    if i >= 9:
        tone(t, c[3] + 12, 2.19, 0.022, -0.3, "bow")
for i, c in enumerate([G, D, A, Bm, G, A]):
    for j, n in enumerate(c):
        tone(32 + 2 * i + j * 0.08, n, 2.34, 0.021, (j - 2) * 0.25, "bow")
        tone(32 + 2 * i + j * 0.29, n + 12, 1, 0.04)
track[44 * R : 45 * R] *= np.linspace(1, 0, R)[:, None]
track[45 * R :] = 0
for i, c in enumerate([Bm, G, D, A, Bm, G, A, D]):
    t = 48 + i * 2.6
    for j, n in enumerate(c):
        tone(t + j * 0.065, n, 2.96, 0.027 if i < 6 else 0.043, (j - 2) * 0.26, "bow")
        tone(t + j * 0.44, n + 12, 2.2, 0.043 if i < 6 else 0.072)
for t in [0, 2, 19.16, 32.34, 65.07, 67.04]:
    chime(t, [78, 81, 86, 88, 93])
for t in [12.29, 38.06, 45.02, 57.94]:
    chime(t, [93, 88, 86, 81, 78])
    noise(t - 0.1, 1.44, 460, 4600, 0.024)
for t in [14.69, 15.19, 15.69, 16.19, 30.54, 30.86, 31.18, 31.5, 31.82]:
    step(t, 0.3 * np.sin(t * 10))
for t in [7.09, 7.32, 16.95, 37.86]:
    chime(t, [86, 90])
for t in np.arange(32, 40, 0.97):
    noise(t, 1.45, 200, 1500, 0.015, 0.47 * np.sin(t))
for t in [43.55, 44.34, 46.64, 46.77, 63.94, 64.13]:
    noise(t, 0.12, 560, 5300, 0.074, 0, True)
    tone(t, 73, 0.14, 0.064)
for t in [44.94, 45.91, 47.02, 55.53, 56.53, 59.36]:
    tone(t, 37, 0.69, 0.15, 0, "bass")
    tone(t + 0.16, 32, 0.42, 0.089, 0, "bass")
# Motor, dos ladridos cortos y el saludo del final
for t, d, f in [
    (4.3, 1.61, 68),
    (48.08, 0.214, 394),
    (48.6, 0.176, 462),
    (49.64, 0.23, 369),
    (67.53, 0.22, 487),
]:
    x = np.arange(int(R * d)) / R
    u = x / d
    phase = (
        2
        * np.pi
        * np.cumsum(
            f * ((1 + u * 1.5) if t < 5 else (0.68 + 0.69 * np.sin(np.pi * u**0.66)))
            + rng.normal(0, 21, len(x))
        )
        / R
    )
    w = np.sin(phase + 1.18 * np.sin(phase) + 0.31 * np.sin(x * 145)) + 0.34 * np.sin(
        3 * phase
    )
    mix(t, w * np.sin(np.pi * u) ** 1.4, 0.094, -0.29)
    noise(t, d, 340, 1900, 0.025)
for t in [9.38, 18.66, 25.18, 32, 40.58, 58.96, 63.92]:
    noise(t, 0.68, 99, 1200, 0.034)
for d, g in [(0.13, 0.12), (0.29, 0.08), (0.48, 0.044)]:
    n = int(d * R)
    track[n:] += g * track[:-n, ::-1]
track[-R:] *= np.linspace(1, 0, R)[:, None]
track[: len(voice)] += voice[:, None] * (2.72 / 32768)
write("mix.wav", R, (np.tanh(track) * 30200).astype("int16"))
