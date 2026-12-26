import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt

sr = 48000
rng = np.random.default_rng(26)
m = np.zeros((sr * 5, 2))


def cue(t, d, a, h, z, noise=False, pan=0, decay=False):
    x = np.arange(round(sr * d)) / sr
    y = np.sin(2 * np.pi * (h * x + (z - h) * x * x / (2 * d)))
    if noise:
        y = sosfilt(
            butter(2, [h, z], fs=sr, btype="band", output="sos"),
            rng.normal(size=len(x)),
        )
        y /= y.std()
    y *= a * (np.exp(-7 * x / d) if decay else np.sin(np.pi * x / d) ** 1.65)
    i = round(t * sr)
    m[i : i + len(x)] += y[:, None] * [1 - pan, 1 + pan]


cue(0, 5, 0.012, 100, 1240, True)
for t in [0.08, 0.41, 0.71]:
    cue(t, 0.13, 0.091, 720, 730, pan=0.41)
cue(0.72, 0.47, 0.14, 175, 1330, True, 0.21)
cue(0.83, 0.33, 0.064, 210, 950)
cue(1.20, 0.55, 0.54, 115, 28, decay=True)
cue(1.2, 0.36, 0.19, 85, 5010, True, decay=True)
cue(1.21, 0.71, 0.15, 53, 38)
cue(1.26, 0.6, 0.07, 110, 790, True, -0.4)
for i in range(8):
    cue(
        1.36 + 0.047 * i,
        0.22,
        0.056,
        1100 - 90 * i,
        1761 - i * 121,
        True,
        0.31 * (-1) ** i,
        True,
    )
cue(1.65, 0.46, 0.055, 860, 78)
cue(1.99, 0.18, 0.12, 110, 1870, True, 0.3, True)
cue(2.17, 0.40, 0.08, 145, 1200, pan=0.33)
cue(2.5, 0.37, 0.06, 237, 650, True)
for i in range(3):
    cue(
        2.61 + i * 0.044,
        0.42,
        0.083,
        1431 - i * 170,
        1420 - i * 175,
        pan=0.3,
        decay=True,
    )
cue(3.37, 0.21, 0.044, 156, 1200, True)
cue(3.54, 0.19, 0.052, 384, 683)
for i in range(3):
    cue(4.38 + i * 0.18, 0.19, 0.042, 185, 1230, True)
write("/tmp/nube.wav", sr, (np.tanh(m * 1.47) * 31000).astype("int16"))
