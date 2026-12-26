from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt
import numpy as np

sr = 48000
rng = np.random.default_rng(9)
out = np.zeros((8 * sr, 2))


def time(d):
    return np.arange(int(d * sr)) / sr


def noise(t, lo, hi):
    s = sosfilt(
        butter(2, [lo, hi], fs=sr, btype="bandpass", output="sos"),
        rng.normal(size=len(t)),
    )
    return s / s.std()


def add(start, y, pan=0):
    i = int(start * sr)
    n = min(len(out) - i, len(y))
    if n > 0:
        out[i : i + n] += y[:n, None] * np.sqrt([1 - pan, 1 + pan])


for sign in [-1, 1]:
    t = time(8)
    add(0, 0.013 * noise(t, 120, 720) * (0.71 + 0.24 * np.sin(t * 3 + sign)), sign)


def bounce(start, F, V, pan):
    t = time(0.42)
    hit = np.sin(6.283 * (F * t + 2.1 * (1 - np.exp(-48 * t)))) * np.exp(-21 * t)
    y = V * (
        hit
        + 0.39 * noise(t, 150, 1100) * np.exp(-29 * t)
        + 0.36 * noise(t, 900, 5600) * np.exp(-75 * t)
    )
    add(start, y, pan)
    add(start + 0.098, y * 0.14, -pan)


for i in range(1, 12):
    t = time(0.14)
    add(i / 2.65 - 0.085, 0.019 * np.sin(22.44 * t) * noise(t, 720, 4100))
    bounce(i / 2.65, 82 if i < 5 else 118, 0.17 + 0.045 * (i % 2), 0.24 * (-1) ** i)
bounce(4.95, 148, 0.132, 0.15)
for at, d, v in [
    (4.19, 0.69, 0.031),
    (5.08, 0.48, 0.031),
    (6.53, 0.35, 0.106),
    (6.82, 0.91, 0.13),
    (7.78, 0.21, 0.122),
]:
    t = time(d)
    add(at, v * np.sin(t * np.pi / d) ** 2 * noise(t, 168, 1560), 0.31)
bounce(6.8, 63, 0.56, 0.25)
bounce(7.77, 104, 0.27, -0.07)
out[-800:] *= np.linspace(1, 0, 800)[:, None]
write("/tmp/pista360.wav", sr, np.int16(np.clip(out, -0.97, 0.97) * 32767))
