import numpy as n
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt

R = 44100
out = n.zeros(22 * R)
n.random.seed(7)


def fx(at, d, f, end, vol, kind=0, dec=4):
    if at >= 22:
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


for i in range(110):
    t = i * 0.2
    if 10.95 < t < 13.98 or 16.8 < t < 18.2:
        continue
    b = 55 * 2 ** ([0, -2, -5, -4][i // 8 % 4] / 12)
    if i % 2 == 0:
        fx(t, 0.29, 185, 46, 0.53, 3, 5)
        fx(t + 0.056, 0.33, b, b, 0.175, 1, 2)
    if i % 4 == 2:
        fx(t, 0.19, 950, 9500, 0.12, 2, 6)
        fx(t, 0.14, 280, 170, 0.19)
    fx(t, 0.09, 7000, 15000, 0.056, 2, 5)
    if i % 8 in [0, 2, 3, 5, 6]:
        h = b * 4 * 2 ** ([0, 7, 12, 15, 12, 7, 12, 0][i % 8] / 12)
        for delay, g in [(0, 0.12), (0.296, 0.04)]:
            fx(t + delay, 0.25, h, h * 0.994, g, 1, 5)
for t in [0.44, 3.35, 4.75, 11, 14.44, 16.85, 18.25, 20.55]:
    fx(t, 0.88, 240, 37, 0.82, 3, 5)
    fx(t, 0.32, 120, 2100, 0.32, 2, 9)
    fx(t - 0.38, 0.49, 320, 3000, 0.09, 2, 0)
for t in [0.5, 14.5]:
    fx(t, 1.5, 760, 55, 0.16, 0, 0)
    fx(t, 1.65, 70, 790, 0.25, 2, 0)
for i, t in enumerate([5, 7, 7.8, 8.6, 9.4, 10.2]):
    for j in range(3):
        h = 392 * 2 ** ((i * 2 + j * 4) / 12)
        fx(t + j * 0.084, 0.35, h, h, 0.22)
        fx(t + j * 0.084, 0.21, h * 2, h * 2, 0.06)
    fx(t, 0.5, 70, 560, 0.14, 2, 0)
for h in [110, 164.8, 220, 261.6, 329.6, 493.9, 659.2]:
    fx(10.95, 3.1, h, h * 1.01, 0.097, 0, 0)
for t in [11.9, 12.65, 17.45, 17.72]:
    fx(t, 0.38, 115, 48, 0.6, 3)
for h in [55, 55.45, 82, 110, 164]:
    fx(18.05, 3.94, h, h * 0.55, 0.25, 1, 0)
out[-4200:] *= n.linspace(1, 0, 4200)
write("mix.wav", R, (n.tanh(out * 1.55) * 29300).astype("int16"))
