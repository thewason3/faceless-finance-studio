"""Partitura original en estéreo. Los tiempos coinciden con la voz sin recortes."""

import numpy as np
from scipy.signal import sosfilt, butter
from scipy.io.wavfile import read, write

R = 44100
rate, voice = read("voice.wav")
assert rate == R and voice.ndim == 1
track = np.zeros((61 * R, 2))
rng = np.random.default_rng(359)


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


def knock(t, g):
    for note in [56, 69, 76]:
        tone(t, note, 0.22, g * 0.51, -0.28)
    noise(t, 0.15, 350, 2300, g * 0.52, -0.32, True)


def splash(t, g):
    noise(t, 0.85, 95, 1600, g, -0.31, True)
    noise(t - 0.15, 0.88, 400, 6400, g * 0.51, 0.39)
    for i in range(10):
        a = t + rng.random() * 0.44
        tone(a, rng.uniform(70, 94), 0.092, 0.17 * g, rng.uniform(-0.68, 0.68), "bass")


def swell(t, n, d, level):
    for i, delta in enumerate([0, 7, 12, 19]):
        tone(t + i * 0.084, n + delta, d, level * (1 - i / 6), (-1) ** i * 0.4, "bow")


# Oleaje estéreo con llegadas alternas
for i in range(57):
    s = i * 1.057
    noise(s, 2.43, 190, 2200, 0.012 if s < 18 or s > 44 else 0.006, (-1) ** i * 0.51)
    noise(s + 0.09, 2.5, 60, 385, 0.014, (-1) ** i * 0.36)

# Persecución en compás compuesto. Motivo ascendente de tres notas.
for i, n in enumerate([38, 38, 34, 36, 38, 41, 43, 33, 38, 34, 36, 38, 41, 36, 38, 33]):
    s = 0.024 + i * 1.02
    for offset in [0, 0.51, 0.852]:
        tone(s + offset, n, 0.63, 0.083 if not offset else 0.047, 0.12, "bass")
    for j, delta in enumerate([12, 19, 24, 27 if i % 4 < 2 else 26]):
        tone(s + j * 0.17, n + delta, 0.54, 0.047, (-1) ** j * 0.42)
    noise(s + 0.51, 0.22, 2100, 6400, 0.022, 0.28, True)
    if i % 2 == 0:
        swell(s, n, 2.13, 0.024)
for i, v in enumerate([74, 77, 81, 77, 76, 72, 74, 69]):
    tone(6.54 + i * 0.51, v, 0.89, 0.046, -0.21)
for j in [0, 1, 2, 3, 4, 5]:
    splash(0.24 + 1.022 * j, 0.039)
for s in [0.18, 0.39, 30.26, 30.44, 31.76, 32.16, 32.76]:
    knock(s, 0.073 if s < 1 else 0.122)
for s in [1.14, 3.13, 6.49, 19.56, 28.8, 38.67, 43.12, 53.37, 59.46]:
    splash(s, 0.073)
for s in [3.19, 13.56, 16.26, 18.63, 26.84, 33.04, 38.99, 53.4, 58.89]:
    noise(s - 0.42, 0.72, 195, 1670, 0.036)
knock(12.43, 0.18)
for j in range(4):
    tone(12.47 + 0.072 * j, 90 - j * 4, 0.27, 0.06, 0.31)
for i in range(11):
    a = 18.69 + i * 0.084
    noise(a, 0.065, 3200, 8200, 0.042, 0.32, True)
    tone(a, 90 + i % 3, 0.13, 0.033, 0.21)
# Noche. Pulsos desiguales y cuerda sostenida
for i, n in enumerate([38, 34, 31, 33, 38, 37]):
    s = 16.4 + i * 2.79
    swell(s, n, 3.4, 0.036)
    for j in [0, 1.32]:
        tone(s + j, 33, 0.65, 0.111, 0, "bass")
        tone(s + j + 0.17, 38, 0.45, 0.064, 0, "bass")
for i in range(9):
    tone(25.06 + 0.45 * i, 69 + i, 0.85, 0.029, 0.33)
for i in range(14):
    tone(
        33.47 + i * 0.49,
        [74, 81, 84, 89, 86, 81, 77][i % 7],
        1.34,
        0.039,
        (-1) ** i * 0.41,
    )
for s in [19.66, 39.21, 43.18, 50.11]:
    for j in range(15):
        tone(s + 0.082 * j, rng.uniform(57, 84), 0.17, 0.027, np.sin(j) * 0.64, "bass")
# Pausa del ojo, acorde abierto y regreso al puerto
track[int(40.5 * R) : 41 * R] *= np.linspace(1, 0, int(R * 0.5))[:, None]
track[41 * R : int(42.56 * R)] = 0
tone(42.59, 30, 2, 0.191, 0, "bass")
noise(42.59, 1.25, 60, 560, 0.074, 0, True)
for i, n in enumerate([46, 41, 48, 50, 46, 48, 41]):
    s = 43.08 + 2.04 * i
    swell(s, n - 12, 2.88, 0.044)
    for j, v in enumerate([0, 7, 12, 16 if n != 50 else 15, 19, 24]):
        tone(s + j * 0.253, n + v, 1.43, 0.047, (-1) ** j * 0.36)
    if i > 3:
        tone(s, n - 12, 0.75, 0.092, 0, "bass")
        splash(s + 0.6, 0.026)
for i, n in enumerate([77, 79, 81, 84, 81, 89]):
    tone(59.22 + i * 0.127, n, 1.18, 0.066, 0.36 * (-1) ** i)
for d, g in [(0.117, 0.132), (0.241, 0.084), (0.416, 0.047)]:
    n = int(d * R)
    track[n:] += track[:-n, ::-1] * g
track[-R:] *= np.linspace(1, 0, R)[:, None]
track[: len(voice)] += voice[:, None] * (1.47 / 32768)
write("mix.wav", R, (np.tanh(track) * 30100).astype("int16"))
