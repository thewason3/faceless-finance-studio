import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write

r = 48000
m = np.zeros((5 * r, 2))
rng = np.random.default_rng(403)


def fx(t, d, h, z, a, pan=0, noise=False, hit=False):
    x = np.arange(round(d * r)) / r
    y = np.sin(2 * np.pi * (h * x + (z - h) * x * x / (2 * d)))
    if noise:
        y = sosfilt(
            butter(2, [h, z], fs=r, btype="band", output="sos"), rng.normal(size=len(x))
        )
        y = y / np.std(y)
    y *= a * (np.exp(-9 * x / d) if hit else np.sin(np.pi * x / d) ** 1.8)
    i = int(t * r)
    m[i : i + len(x)] += y[:, None] * [1 - pan, 1 + pan]


fx(0, 5, 138, 830, 0.012, 0, True)
for j in range(3):
    fx(0.03 + j * 0.113, 0.094, 1900, 3100, 0.026, 0.44)
for a in [0.6, 1.7, 2.35, 2.84, 3.21, 4.3]:
    fx(a, 0.43, 230, 2000, 0.049, -0.3 if a < 2 else 0.32, True)
fx(0.92, 0.46, 770, 344, 0.082, 0.17)
fx(1.84, 0.43, 213, 51, 0.31, 0, False, True)
for i in range(4):
    fx(2.14 + i * 0.09, 0.51, 390 + i * 127, 672 + i * 155, 0.044, -0.21)
fx(2.88, 0.82, 166, 996, 0.109, 0.17)
fx(3.84, 0.38, 186, 46, 0.51, 0, False, True)
fx(3.84, 0.29, 530, 8800, 0.142, 0.25, True, True)
fx(3.86, 0.75, 1253, 1202, 0.095, 0.25, False, True)
fx(4.21, 0.66, 960, 203, 0.07, -0.37)
fx(4.68, 0.21, 520, 4900, 0.033, -0.52, True)
write("/tmp/papel.wav", r, (np.tanh(m * 1.65) * 30000).astype("int16"))
