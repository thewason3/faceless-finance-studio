"""Solo. Partitura, ambiente y efectos originales."""

from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d

sr = 44100
mix = np.zeros((56 * sr, 2))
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


for t in [0, 4.1, 8.1, 22.3, 27.3, 32, 36.6, 41, 45, 49, 52]:
    wind(t, 5, 72, 519, 0.036, 0.41 * np.cos(t))
for t in [0.04, 4.07, 22.05, 27.46, 34.59, 37.32, 42.82, 44.94, 46.12, 51.6]:
    boom(t, 0.24)
for t in [1.66, 6.47, 8, 14.07, 17.48, 19, 22, 24, 30.1, 32.6, 34.65, 36.7, 43, 51]:
    whip(t, 0.65)
for i in range(9):
    note(0.42 + i * 0.88, 83, 0.24, 0.037, -0.34, "bell")
for t in [
    0,
    4.3,
    7.7,
    22,
    25,
    28.2,
    31.2,
    34.7,
    37.3,
    40.3,
    42.66,
    44.84,
    46,
    48.7,
    51.6,
]:
    key = [38, 34, 36, 38, 36, 34, 33, 34, 36, 33, 34, 36, 38, 41, 38][
        [
            0,
            4.3,
            7.7,
            22,
            25,
            28.2,
            31.2,
            34.7,
            37.3,
            40.3,
            42.66,
            44.84,
            46,
            48.7,
            51.6,
        ].index(t)
    ]
    for i, d in enumerate([0, 12, 19, 26]):
        note(t, key + d, 3.7, 0.105 / (1 + i * 0.4), 0.48 * (-1) ** i, "pad")
    note(t, key + 31, 2.6, 0.068, 0.33, "bell")
for i in range(24):
    t = 11 + i * 0.445
    note(t, [62, 69, 74, 72, 65, 69, 72, 77][i % 8], 0.48, 0.125, (-1) ** i * 0.37)
    note(t, [38, 34, 41, 36][i // 4 % 4], 0.44, 0.16)
    if i % 2:
        wind(t, 0.16, 950, 4800, 0.067)
    else:
        boom(t, 0.143)
    wind(t + 0.22, 0.065, 3500, 8200, 0.033)
for i in range(8):
    note(14.24 + i * 0.34, 72 + i, 0.39, 0.085, 0.41, "bell")
x = T(1.85)
phase = 2 * np.pi * (72 * x + 47 * x * x)
add(
    17.39,
    (np.sin(phase) + 0.4 * np.sin(3 * phase) + 0.26 * np.sin(5 * phase))
    * 0.16
    * np.sin(np.pi * x / 1.85),
)
wind(17.9, 1.18, 1800, 2900, 0.051)
for i in range(13):
    wood(19.04 + i * 0.19)
wind(19, 3.16, 160, 1240, 0.092)
for t in [26, 26.4, 26.81, 27.36]:
    wind(t, 0.13, 250, 1360, 0.093)
    note(t, 36, 0.24, 0.114)
for t in [28.47, 28.76]:
    note(t, 78, 0.21, 0.086)
for t in [30.1, 31.03, 31.9, 32.74, 33.52, 39.7, 40.68, 41.55]:
    boom(t, 0.19)
    boom(t + 0.2, 0.08)
wind(34.5, 2.32, 75, 360, 0.11)
note(36.55, 78, 0.69, 0.085, 0, "bell")
for i, t in enumerate([37.25, 42.57, 44.82, 45.98, 51.63, 52.39]):
    wind(t, 0.56, 400, 7500, 0.18)
    wind(t, 4, 700, 4800, 0.032)
    note(t, [62, 65, 69, 74, 77, 81][i], 3.4, 0.15, 0.45 * (-1) ** i, "bell")
for i in range(16):
    note(
        42.7 + i * 0.69,
        [62, 65, 69, 74, 76, 77, 81, 79][i % 8],
        1.42,
        0.06,
        0.33 * (-1) ** i,
        "reed",
    )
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
assert 54 * sr < len(voice) < n
voice = np.pad(voice, (0, n - len(voice)))
voice = sosfilt(butter(2, 68, fs=sr, btype="highpass", output="sos"), voice)
envelope = maximum_filter1d(abs(voice), int(sr * 0.093))
voice *= np.clip(0.38 / (envelope + 0.0001), 0.36, 1.16) ** 0.57
duck = uniform_filter1d(np.clip(envelope * 10, 0, 1), int(0.24 * sr))
time_axis = np.arange(n) / sr
level = np.interp(
    time_axis,
    [0, 10, 15, 21, 24, 34, 38, 41, 42, 44, 51, 54.75, 56],
    [0.46, 0.48, 0.39, 0.36, 0.44, 0.39, 0.41, 0.19, 0.14, 0.48, 0.45, 0.54, 0],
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
