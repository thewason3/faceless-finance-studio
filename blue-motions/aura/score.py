from math import sin, cos
from pathlib import Path
import numpy as np, subprocess, re
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt

sr = 48000
audio = np.frombuffer(
    subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            "voz.mp3",
            "-ar",
            str(sr),
            "-ac",
            "1",
            "-f",
            "f32le",
            "-",
        ]
    ),
    np.float32,
)
n = 1422 * 1600
audio = np.pad(audio[:n], (0, max(0, n - len(audio))))
mix = np.zeros((n, 2), "f")
rng = np.random.default_rng(332)


def put(a, s, pan=0):
    i = round(sr * a)
    m = min(len(s), n - i)
    mix[i : i + m] += s[:m, None] * np.array([1 - pan, 1 + pan])


def tone(a, d, hz, v, pan=0, kind="pluck"):
    x = np.arange(round(sr * d)) / sr
    ph = 2 * np.pi * hz * x
    if kind == "drum":
        ph += 12 * (1 - np.exp(-55 * x))
    if kind == "horn":
        ph += 0.17 * np.sin(31 * x)
    wave = (
        np.sin(ph)
        + 0.37 * np.sin(2.002 * ph)
        + 0.18 * np.sin(ph * 3)
        + 0.1 * np.sin(4.006 * ph)
    )
    if kind in ["horn", "string"]:
        env = np.sin(np.pi * x / d) ** 0.63
        wave += 0.21 * np.sin(ph * 1.006) + 0.15 * np.sin(ph * 5)
    else:
        env = (1 - np.exp(-900 * x)) * np.exp(-5 * x / d)
    put(a, v * wave * env, pan)


def noise(a, d, lo, hi, v, pan=0, hit=False):
    x = np.arange(round(sr * d)) / sr
    s = sosfilt(
        butter(2, [lo, hi], fs=sr, btype="band", output="sos"), rng.normal(size=len(x))
    )
    env = np.exp(-7 * x / d) if hit else np.sin(np.pi * x / d) ** 1.7
    put(a, v * env * s / np.std(s), pan)


# Motivo de cinco notas en la subida, tensión en la caída y regreso con cuerdas.
for start, stop, beat, roots in [
    (0, 9.46, 0.292, [50, 55, 47, 45]),
    (9.56, 17.28, 0.24, [47, 43, 46, 42]),
    (18.07, 31, 0.20, [40, 43, 38, 42]),
    (31.06, 38.32, 0.505, [43, 47]),
    (40.89, 46.97, 0.255, [38, 43, 50]),
]:
    for j, a in enumerate(np.arange(start, stop, beat)):
        root = roots[(j // 8) % len(roots)]
        hz = 440 * 2 ** ((root - 69) / 12)
        if j % 8 == 0:
            for k in [1, 1.5, 2.38]:
                tone(
                    a,
                    beat * 8,
                    hz * k,
                    0.019 if start != 31.06 else 0.012,
                    0.19 * sin(2 * k),
                    "string",
                )
        if j % 8 in [0, 3, 4, 6] and start != 31.06:
            tone(a, 0.39, 64, 0.062, 0, "drum")
        if j % 8 in [0, 2, 3, 5, 7]:
            step = [12, 19, 22, 14, 17, 12, 19, 7][j % 8]
            tone(
                a,
                beat * 3.4,
                hz * 2 ** (step / 12),
                0.038 if j % 8 == 0 else 0.025,
                0.32 * (-1) ** j,
            )
for a in [0.04, 3.07, 9.44, 16.31, 18.09, 26.48, 28.79, 31, 39.88, 41.32, 43.57, 45.94]:
    tone(a, 0.99, 55, 0.126, 0, "drum")
    noise(a, 0.28, 81, 422, 0.04, hit=True)
for a in [
    0,
    2.73,
    4.24,
    9.24,
    12.41,
    13.53,
    17.85,
    20.41,
    22.83,
    26,
    28.25,
    30.62,
    32.51,
    38.36,
    40.83,
    42.59,
]:
    noise(a, 0.65, 108, 1680, 0.025, 0.25 * cos(a))
for a in [0.42, 1.28, 2.11, 3.5, 13.2, 15.08, 24.73, 25.15, 40.21, 41.37, 43.52, 45.82]:
    for i in range(3):
        tone(a + 0.095 * i, 0.57, 781 + 243 * i, 0.027, 0.32 * cos(i))
for a in np.arange(4.81, 9.43, 1 / 3.8):
    noise(a, 0.18, 146, 1190, 0.065, 0.17 * sin(a * 11), True)
    tone(a, 0.21, 101, 0.04, kind="drum")
for a in [18.12, 20.48, 23.27, 26.7, 29.1, 39.54]:
    noise(a, 2.74, 150, 730, 0.017, -0.32)
    noise(a, 2.38, 110, 510, 0.016, 0.32)
for a in [25.67, 26.57, 26.76]:
    tone(a, 0.17, 238, 0.049, 0.18)
    noise(a, 0.13, 980, 3690, 0.029, 0.24, True)
for a in [31.32, 34.58, 35.12, 38.44, 40.26]:
    tone(a, 0.51, 73, 0.056, kind="drum")
for i in range(8):
    tone(41.08 + 0.161 * i, 1.92, 183 * 2 ** (i / 5), 0.018, 0.42 * cos(i), "string")
noise(43.53, 0.58, 95, 448, 0.065, hit=True)
mix[-19200:] *= np.linspace(1, 0, 19200)[:, None]
write("/tmp/aura.wav", sr, (audio[:, None] * 0.79 + mix).astype("float32"))
