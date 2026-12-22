"""Seis arriba. Composición original con motivo reflejado en la segunda plaza."""

from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d

sr = 44100
mix = np.zeros((53 * sr, 2))
rng = np.random.default_rng(620)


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


# El mismo intervalo suena en sentidos opuestos a cada lado de la nube.
for root, start, d in [
    (50, 0, 2.71),
    (45, 2.71, 2.71),
    (47, 5.42, 2.32),
    (43, 7.74, 2.09),
    (50, 9.83, 2),
    (45, 11.83, 2.14),
    (47, 13.97, 2.49),
    (43, 16.46, 1.65),
    (45, 18.11, 1.66),
    (50, 20.78, 1.28),
    (45, 22.06, 1.27),
    (47, 23.33, 1.04),
    (43, 24.37, 0.98),
    (42, 25.35, 1.04),
    (40, 26.39, 1.35),
    (42, 27.74, 1.38),
    (43, 29.12, 1.86),
    (45, 30.98, 1.98),
    (50, 32.96, 2.31),
    (55, 35.27, 1.78),
    (50, 37.05, 1.4),
    (45, 38.45, 1.52),
    (47, 39.97, 2.31),
    (43, 42.28, 2.34),
    (45, 44.62, 2.27),
    (47, 46.89, 1.93),
    (43, 48.82, 1.33),
    (50, 50.15, 2.79),
]:
    minor = root % 12 in (11, 6, 4)
    chord = [0, 7, 15 if minor else 16, 19, 24]
    for i, h in enumerate(chord[:4]):
        note(
            start,
            root + h,
            d * 1.2,
            0.076 if i == 0 else 0.041,
            (-1) ** i * 0.34,
            "pad",
        )
    seq = [0, 1, 2, 3, 4, 3, 2, 1] if start < 32 else [4, 3, 2, 1, 0, 1, 2, 3]
    for j, k in enumerate(seq):
        if start > 39 and j % 2:
            continue
        note(
            start + j * d / 8,
            root + chord[k],
            d * 0.34,
            0.066 if j else 0.103,
            0.35 * (-1) ** j,
        )
    if start < 27 or 35 < start < 40:
        for j in (0, 2, 5):
            x = T(0.17)
            add(
                start + d * j / 8,
                0.134
                * np.sin(2 * np.pi * (66 * x + 2 * (1 - np.exp(-63 * x))))
                * np.exp(-26 * x),
            )
            wind(start + d * (j + 0.5) / 8, 0.08, 4300, 7500, 0.013, 0.38)
for start, ns, step in [
    (0, [74, 76, 78, 81, 86], 0.33),
    (5.46, [81, 78, 76, 74], 0.36),
    (9.83, [74, 78, 81, 86], 0.45),
    (11.81, [76, 73, 69], 0.45),
    (16.61, [76, 74, 71, 69], 0.52),
    (32.96, [86, 81, 78, 76, 74], 0.43),
    (37.1, [83, 81, 78, 76], 0.36),
    (50.15, [74, 81, 86, 90], 0.48),
]:
    for j, n in enumerate(ns):
        note(start + step * j, n, 0.91 * step, 0.055, 0.24, "reed")
for t, v in [
    (0, 0.28),
    (3.62, 0.32),
    (7.72, 0.36),
    (19.89, 0.23),
    (23.29, 0.34),
    (26.33, 0.31),
    (33, 0.35),
    (36.26, 0.47),
    (50.16, 0.39),
]:
    boom(t, v)
for t in (
    1.45,
    3.46,
    5.37,
    7.68,
    9.76,
    19.87,
    23.22,
    26.34,
    27.27,
    28.68,
    29.39,
    31.12,
    32.96,
    35.31,
    36.23,
    40,
    48.91,
    50.1,
):
    whip(t, 0.83 if t in (7.68, 32.96, 50.1) else 0.43)
for t in (6.82, 7.5, 23.68):
    note(t, 66, 2.58, 0.285 if t < 10 else 0.39, 0, "bell")
for j in range(5):
    note(10.44 + j * 0.13, 93 + j % 2 * 5, 0.158, 0.082, -0.31, "bell")
for t in (12.59, 13.27, 18.53):
    wood(t)
    note(t, 81, 0.26, 0.073, 0.35, "bell")
for t in (1.5, 15.29):
    x = T(0.88)
    phi = np.cumsum(
        2 * np.pi * (118 + 37 * np.sin(np.pi * x / 0.88) + 2 * np.sin(27 * x)) / sr
    )
    add(
        t,
        np.sin(np.pi * x / 0.88) ** 0.73
        * (np.sin(phi) + 0.51 * np.sin(2 * phi) + 0.3 * np.sin(3 * phi))
        * 0.112,
        0.41,
    )
for t, d in ((0, 5.43), (7.76, 2.01), (23.26, 9.83), (33.2, 3.37), (49.11, 3.81)):
    for pan in (-0.71, 0.71):
        wind(t, d, 72, 557, 0.035, pan, 0.53)
        wind(t, d, 835, 4920, 0.014, pan)
for j in range(5):
    t = 20.81 + j * 0.43
    boom(t, 0.135)
    wind(t, 0.118, 114, 998, 0.055, -0.23)
for t in (24.35, 25.42, 26.27, 26.319, 26.38, 26.43):
    wood(t)
for j in range(13):
    wind(36.36 + j * 0.256, 0.16, 134, 856, 0.055, (-1) ** j * 0.67, 0.56)
for j in range(3):
    note(50.16 + j * 0.41, 74 + 7 * j, 1.64, 0.105, -0.38 + 0.38 * j, "bell")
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
assert 52 * sr < len(voice) < n
voice = np.pad(voice, (0, n - len(voice)))
voice = sosfilt(butter(2, 68, fs=sr, btype="highpass", output="sos"), voice)
envelope = maximum_filter1d(abs(voice), int(sr * 0.093))
voice *= np.clip(0.38 / (envelope + 0.0001), 0.36, 1.16) ** 0.57
duck = uniform_filter1d(np.clip(envelope * 10, 0, 1), int(0.24 * sr))
time_axis = np.arange(n) / sr
level = np.interp(
    time_axis,
    [
        0,
        3.6,
        9,
        16,
        19.92,
        20.8,
        26.24,
        32.96,
        37,
        40,
        42,
        46.8,
        49.79,
        50.2,
        52.45,
        53,
    ],
    [
        0.37,
        0.4,
        0.37,
        0.33,
        0.14,
        0.4,
        0.38,
        0.41,
        0.35,
        0.22,
        0.19,
        0.29,
        0.15,
        0.49,
        0.39,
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
