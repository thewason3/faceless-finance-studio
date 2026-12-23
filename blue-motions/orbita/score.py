"""Órbita. Partitura y efectos propios."""

from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d

sr = 44100
mix = np.zeros((round(53.4 * sr), 2))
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


def crowd(t, d, v):
    for p in [-0.72, 0.72]:
        wind(t, d, 300, 1060, v, p, 0.55)
        wind(t, d, 1250, 3800, v * 0.38, p, 0.78)
        for j in range(9):
            x = T(d)
            y = np.sin(
                2
                * np.pi
                * np.cumsum(
                    rng.uniform(202, 525)
                    + 43 * np.sin(x * 4 + j)
                    + rng.normal(0, 31, len(x))
                )
                / sr
            )
            add(t, v * 0.176 * y * np.sin(x * np.pi / d), p)


def whistle(t, d):
    x = T(d)
    add(
        t,
        np.sin(2 * np.pi * (2085 * x + 1.7 * np.sin(31 * x) + 12 * x**2))
        * np.sin(x * pi / d)
        * 0.074,
        0.32,
        0.8,
    )


from math import pi


def post(t):
    boom(t, 0.23)
    wind(t, 0.073, 890, 6900, 0.23, 0.2, 0.17)
    x = T(1.44)
    for i, f in enumerate([512, 832, 1522, 2146, 3427]):
        add(
            t,
            0.16 * np.sin(2 * pi * f * x) * np.exp(-(4 + i) * x) / (1 + i * 0.51),
            0.19,
            0.69,
        )


for t in [27.02, 50.63]:
    post(t)
for t in [7.39, 14.38, 25.75, 42.34]:
    boom(t, 0.44)
    wind(t, 0.109, 330, 2740, 0.23, 0.08, 0.29)
    whip(t + 0.19, 0.55)
for t in [
    4.45,
    9.02,
    11.83,
    15.97,
    18.51,
    21,
    23,
    26.56,
    31.65,
    35.46,
    38,
    40.63,
    46.1,
    48.65,
]:
    whip(t, 0.55)
for t in [4.48, 9, 14, 25.95, 29.63, 47.64]:
    wind(t, 4.6, 230, 1370, 0.032)
for t in [8.04, 15.14]:
    crowd(t - 0.16, 1.38, 0.091)
    note(t, 74, 1.12, 0.13, 0, "bell")
    note(t + 0.12, 81, 1.07, 0.095, 0.26, "bell")
    wind(t, 0.21, 810, 3200, 0.076)
whistle(4.42, 0.24)
for i in range(6):
    note(38 + i * 0.44, 76 + i * 2, 0.15, 0.061, (-1) ** i * 0.55)
for t, d in [(18.36, 7.69), (31.45, 4.39), (42.6, 6.54)]:
    wind(t, d, 53, 291, 0.132)
    wind(t, d, 392, 2360, 0.049)
    x = T(d)
    add(t, 0.061 * np.sin(2 * pi * (46 * x + 6 * x * x)) * np.sin(pi * x / d))
for t in [
    0,
    1.6,
    4.53,
    9.03,
    11.47,
    16,
    18.48,
    21.6,
    29.4,
    31.63,
    32.03,
    32.46,
    33,
    35.45,
    38,
    42.55,
    46,
    48.93,
    49.76,
]:
    boom(t, 0.21)
for j, t in enumerate(
    [
        0,
        2.3,
        4.42,
        6.64,
        8.88,
        11.1,
        13.3,
        15.54,
        17.74,
        19.94,
        22.1,
        24.33,
        29.35,
        31.58,
        33.76,
        35.87,
        38.24,
        40.53,
        42.73,
        44.83,
        46.69,
        48.43,
    ]
):
    root = [38, 34, 41, 36, 38, 34, 36, 33][j % 8]
    for k in [0, 12, 19, 26]:
        note(t, root + k, 2.77, 0.083, (-1) ** k * 0.44, "pad")
    for i in range(8):
        a = t + 0.272 * i
        if a < 26.7 or 29.3 < a < 49.44:
            note(
                a,
                root + [24, 31, 36, 31, 27, 31, 34, 31][i],
                0.42,
                0.052,
                0.29 * (-1) ** i,
            )
            if i % 2 == 0 and 4 < t < 35 or 42 < a < 49:
                boom(a, 0.082)
                wind(a + 0.12, 0.068, 3000, 8200, 0.028, 0.21)
for t in [49.04, 49.81, 50.27]:
    boom(t, 0.18)
note(51.68, 46, 0.39, 0.14, 0, "reed")
note(52.23, 39, 0.84, 0.136, 0, "reed")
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
assert 53 * sr < len(voice) < n
voice = np.pad(voice, (0, n - len(voice)))
voice = sosfilt(butter(2, 68, fs=sr, btype="highpass", output="sos"), voice)
envelope = maximum_filter1d(abs(voice), int(sr * 0.093))
voice *= np.clip(0.38 / (envelope + 0.0001), 0.36, 1.16) ** 0.57
duck = uniform_filter1d(np.clip(envelope * 10, 0, 1), int(0.24 * sr))
time_axis = np.arange(n) / sr
level = np.interp(
    time_axis,
    [0, 4, 8, 18, 25, 27, 28, 29, 33, 37, 43, 47, 49, 50.5, 50.63, 51.6, 53.4],
    [
        0.45,
        0.47,
        0.39,
        0.39,
        0.31,
        0.5,
        0.31,
        0.22,
        0.42,
        0.34,
        0.38,
        0.41,
        0.24,
        0.18,
        0.53,
        0.33,
        0.32,
    ],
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
