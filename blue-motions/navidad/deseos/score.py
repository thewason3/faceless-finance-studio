"""Noche de deseos. Cajas de música, rugido, nieve, pasos y sollozo."""

from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d

sr = 44100
mix = np.zeros((round(48.4 * sr), 2))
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


def rex(start, d, f, v, sob=False):
    x = T(d)
    phase = (
        2
        * np.pi
        * np.cumsum(
            f
            * (1 + 0.34 * np.sin(x * np.pi / d) + 0.051 * np.sin(x * 41) - 0.46 * x / d)
        )
        / sr
    )
    y = sum(np.sin(i * phase) * (0.77**i) for i in range(1, 9))
    add(start, y * v * np.sin(np.pi * x / d) ** 0.67, 0.16, 0.78)
    if not sob:
        wind(start, d, 70, 390, v * 0.72)


def chime(t, seq, dx=0.16):
    for i, key in enumerate(seq):
        note(t + i * dx, key, 1.08, 0.088, (-1) ** i * 0.52, "bell")
        wind(t + i * dx, 0.1, 5400, 8000, 0.019)


for i, t in enumerate(
    [
        0,
        2.61,
        5.65,
        7.36,
        9.05,
        10.75,
        12.45,
        14.26,
        16.02,
        17.72,
        19.42,
        21.16,
        26.04,
        28.42,
        30.86,
        33.31,
        35.78,
        38.09,
        40.42,
        43,
        45.4,
    ]
):
    f = [
        38,
        34,
        43,
        38,
        35,
        31,
        33,
        35,
        32,
        35,
        32,
        33,
        43,
        38,
        40,
        35,
        36,
        38,
        43,
        38,
        35,
    ][i]
    for n in [0, 12, 19, 26]:
        note(t, f + n, 2.62, 0.072, (-1) ** n * 0.3, "pad")
    if 1 < i < 11:
        for j in range(4):
            note(t + 0.407 * j, f + [24, 28, 31, 36][j], 0.58, 0.081, 0.32 * (-1) ** j)
chime(0.02, [86, 81, 78])
chime(5.78, [79, 83, 86, 91])
chime(9.08, [90, 86, 83, 79, 74])
chime(12.21, [79, 83, 86])
chime(27.55, [76, 79, 83], 0.39)
chime(31.42, [83, 78], 0.45)
chime(40.63, [71, 74, 78, 81, 83, 86, 90, 93], 0.21)
for t in [0.26, 1.12, 3.31, 15.46, 21, 43.46, 45.18, 47.14]:
    boom(t, 0.31)
for i in range(16):
    wind(0.29 + i * 0.068, 0.16, 1300, 4700, 0.059, (-1) ** i * 0.62)
    wood(0.32 + i * 0.052)
rex(0.56, 1.52, 62, 0.12)
rex(3.5, 1.76, 76, 0.131)
rex(25.5, 0.46, 254, 0.117, True)
rex(26.91, 0.47, 329, 0.096, True)
rex(43.5, 1.51, 49, 0.123)
rex(47.65, 0.44, 277, 0.131, True)
for t in [
    3.19,
    5.73,
    9.01,
    11.67,
    15.27,
    19.57,
    25.86,
    30.32,
    32.69,
    40.1,
    42.84,
    46.05,
]:
    whip(t, 0.52)
wind(5.98, 3.05, 220, 1440, 0.076)
for i in range(25):
    t = 6 + i * 0.116
    note(t, 54 + i % 8 * 3, 0.15, 0.076, 0.27 * (-1) ** i)
    wind(t, 0.15, 900, 2000, 0.03)
wind(9, 2.75, 350, 2200, 0.046)
for i in range(9):
    boom(15.38 + i * 0.52, 0.21)
    wood(15.48 + i * 0.52)
    wood(15.74 + i * 0.52)
for t in [21.81, 22.64, 23.42, 24.21]:
    boom(t, 0.127)
for t in [26.35, 27.22]:
    note(t, 86, 0.47, 0.056, 0.3, "bell")
for i in range(5):
    note(46.88 + i * 0.19, [48, 55, 59, 62, 67][i], 0.49, 0.12, 0, "reed")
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
assert 48 * sr < len(voice) < n
voice = np.pad(voice, (0, n - len(voice)))
voice = sosfilt(butter(2, 68, fs=sr, btype="highpass", output="sos"), voice)
envelope = maximum_filter1d(abs(voice), int(sr * 0.093))
voice *= np.clip(0.38 / (envelope + 0.0001), 0.36, 1.16) ** 0.57
duck = uniform_filter1d(np.clip(envelope * 10, 0, 1), int(0.24 * sr))
time_axis = np.arange(n) / sr
level = np.interp(
    time_axis,
    [0, 3, 6, 10, 15, 20, 22, 24.5, 25.5, 27, 31, 38, 42, 44, 47.98, 48.4],
    [
        0.38,
        0.36,
        0.42,
        0.46,
        0.36,
        0.33,
        0.2,
        0.13,
        0.41,
        0.35,
        0.32,
        0.29,
        0.51,
        0.44,
        0.36,
        0,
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
