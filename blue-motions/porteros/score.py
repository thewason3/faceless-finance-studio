"""Once tiros. Música de percusión, silbato y ambiente de estadio sintetizado."""

from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d

sr = 44100
mix = np.zeros((38 * sr, 2))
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

# Gradas, red y grito
crowd(0, 3.37, 0.059)
crowd(4.16, 16, 0.017)
crowd(8.75, 1.74, 0.047)
crowd(14.89, 3.07, 0.048)
crowd(18, 5.79, 0.056)
crowd(27.85, 2.29, 0.051)
whistle(3.04, 0.29)
whistle(7.28, 0.26)
for i, root in enumerate([40, 36, 43, 38, 40, 36, 43, 38, 40, 36, 43, 38, 40, 36, 35]):
    t = i * 1.566
    note(t, root + 12, 1.84, 0.064, 0.13, "pad")
    for j, h in enumerate([0, 7, 12, 7, 0, 12, 19, 7]):
        u = t + 0.19575 * j
        note(u, root + h, 0.312, 0.125 if j % 2 == 0 else 0.053, (-1) ** j * 0.21)
        wind(u, 0.07, 4800, 9850, 0.018, 0.44)
        if j in (0, 3, 4):
            boom(u, 0.145)
        if j in (2, 6):
            wind(u, 0.126, 725, 4150, 0.068, -0.14, 0.36)
            wind(u + 0.038, 0.091, 340, 1650, 0.058, 0.17)
    if i % 2 == 0:
        for j, note_id in enumerate([12, 19, 24, 27, 26]):
            note(t + 0.265 * j, root + note_id, 0.34, 0.049, -0.23, "reed")
for t in (
    0.45,
    2.24,
    5.75,
    7.51,
    9.81,
    12.28,
    13.17,
    14.06,
    15.13,
    17.91,
    19.94,
    22,
    24.75,
    28.02,
    29.96,
    31.8,
):
    whip(t, 0.42)
for j, t in enumerate(
    [8.77, 9.8, 11.61, 12.31, 13.2, 14.05, 15.93, 16.26, 18.42, 18.7, 18.94, 19.96]
):
    note(t, 60 + j * 2, 0.393, 0.129, -0.2, "bell")
    note(t + 0.068, 67 + j * 2, 0.23, 0.099, 0.34, "bell")
for t in (
    0,
    2.25,
    7.74,
    11.72,
    12.4,
    13.32,
    15.1,
    16.47,
    17.92,
    19.96,
    27.94,
    30.42,
    33.435,
):
    boom(t, 0.354 if t < 30 else 0.185)
    wind(t, 0.123, 105, 943, 0.12, 0.25, 0.26)
for i in range(13):
    wood(17.931 + 0.005 * i * i)
for t in [22.05, 22.57, 23, 23.44, 24.01, 24.43]:
    note(t, 41, 0.27, 0.145)
    note(t + 0.119, 38, 0.21, 0.115)
for i in range(42):
    t = 27.93 + 0.045 * i
    wind(t, 0.16, 88, 665, 0.056, (-1) ** i * 0.68, 0.3)
wind(30.48, 2.93, 168, 679, 0.034)
for j in range(6):
    note(30.69 + j * 0.43, 72 - 2 * j, 0.198, 0.068, 0.26, "pluck")
wind(33.43, 0.176, 414, 3700, 0.099, 0, 0.29)
for i, note_id in enumerate([64, 67, 71, 76]):
    note(34.08 + 0.141 * i, note_id, 0.35, 0.086, -0.29, "reed")
# El remate se oye a capela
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
assert 37 * sr < len(voice) < n
voice = np.pad(voice, (0, n - len(voice)))
voice = sosfilt(butter(2, 68, fs=sr, btype="highpass", output="sos"), voice)
envelope = maximum_filter1d(abs(voice), int(sr * 0.093))
voice *= np.clip(0.38 / (envelope + 0.0001), 0.36, 1.16) ** 0.57
duck = uniform_filter1d(np.clip(envelope * 10, 0, 1), int(0.24 * sr))
time_axis = np.arange(n) / sr
level = np.interp(
    time_axis,
    [0, 3, 10, 17, 20, 23, 24.7, 27.77, 28, 30.2, 33.2, 33.45, 35.25, 35.56, 38],
    [0.4, 0.37, 0.38, 0.33, 0.39, 0.34, 0.19, 0.18, 0.48, 0.39, 0.39, 0.58, 0.29, 0, 0],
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
