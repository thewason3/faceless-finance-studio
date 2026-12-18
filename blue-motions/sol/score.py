import numpy as n
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt

R = 44100
out = n.zeros(53 * R)
n.random.seed(7)


def fx(at, d, f, end, vol, kind=0, dec=4):
    if at >= 53:
        return
    t = n.arange(int(R * d)) / R
    u = t / d
    a = n.sin(6.28318 * t * (f + (end - f) * u * 0.5))
    if kind == 1:
        a = n.tanh(2.6 * a)
    if kind == 2:
        a = sosfilt(
            butter(2, [f, end], fs=R, btype="bandpass", output="sos"),
            n.random.randn(len(t)),
        )
        a /= a.std()
    if kind == 3:
        a = n.sin(6.28318 * (end * t + (f - end) * 0.025 * (1 - n.exp(-40 * t))))
    a *= (
        vol
        * n.minimum(1, t * 250)
        * n.minimum(1, (d - t) * 45)
        * (n.exp(-u * dec) if dec else n.sin(n.pi * u) ** 2)
    )
    i = int(at * R)
    out[i : i + len(t)] += a[: len(out) - i]


from scipy.io.wavfile import read

V = read("voice.wav")[1].astype(float) / 32768
voice = n.zeros_like(out)
points = [
    (0, 0),
    (3.3, 0.7),
    (7.7, 1.2),
    (10.96, 1.7),
    (15.81, 2.5),
    (21.57, 3),
    (25.88, 3.5),
    (31.91, 4),
    (37.32, 7),
    (42.1, 7),
]
for (a, b), (e, _) in zip(points, points[1:]):
    y = V[int(a * R) : int(e * R)].copy()
    y[:350] *= n.linspace(0, 1, 350)
    y[-350:] *= n.linspace(1, 0, 350)
    j = round((a + b) * R)
    voice[j : j + len(y)] = y


def note(start, d, midi, vol, style=0):
    f = 440 * 2 ** ((midi - 69) / 12)
    t = n.arange(int(R * d)) / R
    u = t / d
    if style == 0:
        a = sum(
            n.sin(t * f * 6.28318 * k + 0.12 * k) * n.exp(-u * k * 4) / k**1.8
            for k in range(1, 7)
        )
        a *= n.minimum(t * 140, 1)
    else:
        a = 0
        for delta in [-0.003, 0.003]:
            x = 6.28318 * f * t * (1 + delta) + 0.085 * n.sin(t * 32 + midi)
            a += (
                n.sin(x)
                + 0.39 * n.sin(x * 2)
                + 0.21 * n.sin(x * 3)
                + 0.13 * n.sin(x * 4)
                + 0.08 * n.sin(x * 5)
            )
        a *= 0.53 * n.sin(n.pi * u) ** 0.82
    a *= vol * n.minimum(1, (d - t) * 15)
    j = round(start * R)
    out[j : j + len(a)] += a[: len(out) - j]


def hit(t, g):
    fx(t, 1.32, 163, 37, g, 3, 6)
    fx(t, 0.68, 58, 670, g * 0.41, 2, 8)
    fx(t, 0.18, 700, 6500, g * 0.22, 2, 8)


chords = [
    [38, 45, 53, 57, 64],
    [34, 41, 50, 57, 60],
    [41, 48, 53, 57, 65],
    [36, 43, 52, 55, 62],
]
for i in range(18):
    t = i * 1.5
    ch = chords[[0, 0, 1, 1, 0, 0, 1, 1, 0, 1, 0, 3, 0, 1, 2, 3, 1, 0][i]]
    for k, h in enumerate(ch):
        note(t, 2.23, h, 0.028 if k < 2 else 0.013, 1)
    if t < 3.1 or 12 <= t < 24.5:
        for j in range(8):
            note(
                t + j * 0.1875,
                0.29,
                ch[[0, 1, 2, 1, 3, 1, 4, 1][j]] + 12,
                0.036 if j % 2 == 0 else 0.022,
            )
        hit(t, 0.129)
        hit(t + 0.94, 0.083)
    else:
        for j in range(3):
            note(t + 0.375 * j, 2, ch[j + 2] + 12, 0.032)
for i, h in enumerate([62, 69, 65, 64, 62, 57, 60, 65, 64, 62, 69, 65, 64]):
    note(26 + i * 1.05, 3.25, h, 0.052)
for t in [
    27.75,
    29.08,
    30.42,
    31.64,
    32.65,
    33.58,
    34.41,
    35.16,
    35.86,
    38.95,
    39.72,
    40.48,
]:
    for dt in [0, 0.17]:
        fx(t + dt, 0.36, 115, 47, 0.18 if not dt else 0.105, 3, 5)
for i, ch in enumerate(
    [chords[1], chords[2], chords[3], [38, 45, 50, 57, 65], chords[1], chords[2]]
):
    for k, h in enumerate(ch):
        note(40.24 + i * 1.64, 3.1, h, 0.045 if i < 3 else 0.021, 1)
        if k > 1:
            note(41.1 + i * 1.64 + k * 0.089, 2.5, h + 12, 0.044)
for t, h in [(49.45, 72), (50, 69), (50.56, 65), (51.3, 77)]:
    note(t, 2.6, h, 0.05)
for t in [
    1.56,
    3.84,
    8.94,
    12.75,
    16.07,
    17.95,
    19.27,
    22,
    24.84,
    28.66,
    32.5,
    35.94,
    38.32,
    41.38,
    44.51,
    46.87,
    49.1,
]:
    fx(t - 0.39, 0.62, 125, 760 + int(t * 179) % 2000, 0.015 if t < 32 else 0.006, 2, 0)
    if t in [3.84, 17.95, 24.84, 41.38]:
        fx(t - 0.49, 0.77, 110, 430, 0.025, 0, 0)
for t in [1.56, 18.29, 24.39, 41.38]:
    hit(t, 0.38)
    fx(t, 1.88, 30, 244, 0.12, 2, 5)
for t in [0, 19.3, 21.3, 23.2]:
    fx(t, 1.94, 72, 210, 0.049, 1, 0)
    fx(t, 1.87, 225, 97, 0.035, 0, 0)
for t in [0, 4, 14, 19, 24.86, 29, 33, 38, 44]:
    fx(t, 5, 125, 654, 0.013, 2, 0)
for t in [9.52, 9.67, 10.59]:
    fx(t, 0.19, 1200, 6000, 0.037, 2, 8)
    note(t, 0.49, 91, 0.052)
for t in [
    13,
    13.45,
    14.19,
    16.1,
    16.55,
    17,
    17.45,
    20,
    20.53,
    21.54,
    22.14,
    23.22,
    24.02,
]:
    fx(t, 0.25, 1150, 210, 0.032, 0, 4)
for t in [46.5, 47, 47.17, 51, 51.34]:
    fx(t, 0.17, 2700, 3370, 0.012, 0, 0)
for delay, g in [(0.11, 0.15), (0.19, 0.11), (0.43, 0.08)]:
    j = int(delay * R)
    out[j:] += out[:-j] * g
out *= 1 - 0.42 * sosfilt(
    butter(1, 6, fs=R, output="sos"), n.minimum(abs(voice) * 45, 1)
)
out[-R:] *= n.linspace(1, 0, R)
write("mix.wav", R, (n.tanh(voice * 2.34 + out * 1.27) * 30300).astype(n.int16))
