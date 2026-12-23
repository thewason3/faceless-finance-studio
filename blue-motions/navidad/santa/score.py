"""Reloj de Santa."""

from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d

sr = 44100
mix = np.zeros((round(43.2 * sr), 2))
rng = np.random.default_rng(1024)


def add(t, y, pan=0, room=0):
    k = int(sr * t)
    n = min(len(mix) - k, len(y))
    if n > 0:
        mix[k : k + n] += y[:n, None] * np.sqrt([1 - pan, 1 + pan])
    if room:
        for dt, vol, p in [
            (0.094, 0.32, -0.72),
            (0.178, 0.18, 0.79),
            (0.312, 0.12, -0.22),
            (0.415, 0.073, 0.82),
        ]:
            add(t + dt, y * vol * room, p)


def T(d):
    return np.arange(round(sr * d)) / sr


def wind(t, d, lo, hi, v, pan=0, c=1):
    x = T(d)
    y = sosfilt(
        butter(3, [lo, hi], btype="bandpass", fs=sr, output="sos"),
        rng.normal(size=len(x)),
    )
    add(t, v * y / y.std() * np.sin(np.pi * x / d) ** c, pan)


def boom(t, v):
    x = T(0.79)
    add(
        t,
        v
        * np.sin(2 * np.pi * (42 * x + 8 * (1 - np.exp(-22 * x))))
        * np.exp(-7 * x)
        * np.minimum(1, x / 0.004),
    )
    wind(t, 0.28, 52, 295, v * 0.31, 0, 0.51)


def note(t, n, d, v, pan=0, kind="pluck"):
    x = T(d)
    f = 440 * 2 ** ((n - 69) / 12)
    a = 2 * np.pi * f * x
    if kind == "pad":
        y = (np.sin(a) + 0.36 * np.sin(a * 1.003) + 0.24 * np.sin(2 * a)) * np.sin(
            np.pi * x / d
        ) ** 0.82
    elif kind == "bell":
        y = sum(
            w * np.sin(a * r) * np.exp(-x * b / d)
            for w, r, b in [
                (1, 1, 3.7),
                (0.52, 2.005, 4.5),
                (0.23, 2.71, 7.2),
                (0.17, 4.13, 8.8),
                (0.26, 0.5, 3.2),
            ]
        )
    elif kind == "reed":
        y = (
            np.sin(a + 0.125 * np.sin(35 * x))
            + 0.24 * np.sin(2 * a)
            + 0.12 * np.sin(3 * a)
        )
        y *= np.sin(np.pi * x / d) ** 0.64
    else:
        y = (np.sin(a) + 0.55 * np.sin(2 * a) + 0.2 * np.sin(3 * a)) * np.exp(
            -5.7 * x / d
        )
    add(
        t,
        y * v * np.clip(x / 0.006, 0, 1) * np.clip((d - x) / 0.05, 0, 1),
        pan,
        0.94 if kind == "bell" else 0.42,
    )


def whip(t, d=0.47):
    wind(t - d * 0.72, d, 195, 1270, 0.068, -0.39, 1.85)
    wind(t - d * 0.41, d, 420, 3600, 0.047, 0.47, 1.82)


def wood(t):
    wind(t, 0.091, 850, 5800, 0.18, 0.21, 0.25)
    note(t, 54, 0.28, 0.127, -0.21)
    note(t + 0.056, 59, 0.14, 0.079, 0.29)


# 6/8, dos pulsos de tres corcheas. La pausa abre espacio para el crujido.
for i in range(36):
    t = i * 1.2
    if i in (14, 18, 21, 23, 31, 34, 35):
        continue
    root, third = [(50, 4), (47, 3), (43, 4), (45, 4)][i % 4]
    for j, v in enumerate([0, third, 7, 12, 7, third]):
        note(t + 0.2 * j, root + v + 12, 0.4, 0.066, (-1) ** j * 0.42)
    note(t, root - 12, 1.12, 0.128, 0, "pad")
    note(t + 0.6, root - 5, 0.5, 0.086)
    note(t, root + 24 + [7, 0, 12, 7][i % 4], 1.29, 0.051, 0.15, "bell")
    if i < 12 or i >= 24:
        wind(t, 0.105, 5500, 8700, 0.034)
        wind(t + 0.6, 0.105, 5500, 8700, 0.031)
for t in [
    1.26,
    3.63,
    6.52,
    10.64,
    15.24,
    18.14,
    21.45,
    28.96,
    31.99,
    36.44,
    38.06,
    42.68,
]:
    whip(t)
for t in [0, 4.32, 11.75, 25.02, 28.96, 38.06, 42.71]:
    boom(t, 0.234)
for t, d in [(0, 15.2), (25.84, 17.32)]:
    wind(t, d, 74, 420, 0.044, -0.23, 0.33)
for t in np.arange(8, 15, 0.4).tolist() + np.arange(21.52, 25.8, 0.245).tolist():
    note(t, 88 if int(t * 4) % 2 else 82, 0.071, 0.088)
    wind(t, 0.048, 1510, 4070, 0.068)
for t in [17, 42]:
    for j in range(10):
        wind(t + 0.029 * j, 0.041, 520, 6700, 0.225 / (1 + j * 0.32), 0.19)
    wood(t)
wind(19.68, 1.5, 2310, 4120, 0.034)
for i in range(4):
    note(20.84 + i * 0.078, 73 - i * 3, 0.162, 0.055, 0.19, "reed")
for i, note_id in enumerate([62, 66, 69, 74, 78, 81, 86, 90]):
    note(28.8 + i * 0.177, note_id, 2.2, 0.084, 0.6 * np.sin(i), "bell")
for j in range(6):
    wind(29.2 + j * 0.63, 0.75, 210, 1480, 0.06, 0.72 * (-1) ** j)
for i, note_id in enumerate([65, 62, 57]):
    note(42.67 + i * 0.123, note_id, 0.25, 0.13, 0, "reed")
n = len(mix)
voice = np.frombuffer(
    subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(Path(__file__).with_name("voz.mp3")),
            "-ac",
            "1",
            "-ar",
            str(sr),
            "-f",
            "f32le",
            "-",
        ]
    ),
    dtype="<f4",
).astype(float)
assert 43 * sr < len(voice) < n
voice = np.pad(voice, (0, n - len(voice)))
voice = sosfilt(butter(2, 68, fs=sr, btype="highpass", output="sos"), voice)
envelope = maximum_filter1d(abs(voice), int(sr * 0.093))
voice *= np.clip(0.38 / (envelope + 0.0001), 0.36, 1.16) ** 0.57
duck = uniform_filter1d(np.clip(envelope * 10, 0, 1), int(0.24 * sr))
time_axis = np.arange(n) / sr
level = np.interp(
    time_axis, [0, 15, 22, 29, 35, 43, 43.2], [0.41, 0.45, 0.32, 0.52, 0.35, 0.36, 0]
)
mix *= ((1 - 0.55 * duck) * level)[:, None]
mix += voice[:, None] * 1.02
write("pre.wav", sr, mix.astype("float32"))
subprocess.run(
    [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-i",
        "pre.wav",
        "-af",
        "loudnorm=I=-15:TP=-2.8:LRA=9,aresample=44100,alimiter=limit=0.69:level=0:latency=1",
        "-ar",
        "44100",
        "mix.wav",
    ],
    check=True,
)
