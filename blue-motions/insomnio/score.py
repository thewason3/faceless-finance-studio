"""Partitura original evolutiva para insomnio (57 s): suspenso nocturno -> sirena dron -> amanecer cálido (-14 LUFS)."""

import sys
from pathlib import Path
import numpy as np
from scipy.signal import sosfilt, butter
from scipy.io.wavfile import read, write

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from motor_v2 import master_audio_lufs

R = 44100
rate, voice = read("voice.wav")
assert rate == R and voice.ndim == 1
SECONDS = 57
track = np.zeros((SECONDS * R, 2))
rng = np.random.default_rng(2049)


def mix(at, w, gain, pan=0.0):
    i = round(at * R)
    if i < 0 or i >= len(track):
        return
    x = w[: len(track) - i] * gain
    track[i : i + len(x)] += x[:, None] * np.sqrt([1 - pan, 1 + pan])


def tone(at, m, d, g, p=0.0, style="bell"):
    f = 440 * 2 ** ((m - 69) / 12)
    x = np.arange(int(R * d)) / R
    u = x / d
    z = x * f * 2 * np.pi
    if style == "bow":
        w = 0
        for a in [-0.002, 0.002]:
            phi = z * (1 + a) + 0.07 * np.sin(24 * x)
            w += np.sin(phi) + 0.34 * np.sin(2 * phi) + 0.16 * np.sin(3 * phi)
        w *= 0.52 * np.sin(np.pi * u) ** 0.8
    elif style == "bass":
        w = np.sin(z + 6 * (1 - np.exp(-x * 45))) * np.exp(-4.0 * u)
    elif style == "rhodes":
        w = (np.sin(z) + 0.25 * np.sin(2 * z) * np.exp(-4 * u)) * np.exp(-1.8 * u)
    else:
        w = sum(np.sin(z * k) * np.exp(-u * (2.6 + k)) / k**1.42 for k in [1, 2, 3.01, 5.1])
    mix(at, w * np.minimum(1, x * 300) * np.minimum(1, (d - x) * 28), g, p)


def noise(at, d, lo, hi, g, p=0.0, attack=False):
    w = sosfilt(butter(2, [lo, hi], fs=R, btype="band", output="sos"), rng.normal(size=int(d * R)))
    u = np.arange(len(w)) / len(w)
    mix(at, w / max(1e-6, w.std()) * (np.exp(-7 * u) if attack else np.sin(np.pi * u) ** 2), g, p)


def bend(t, a, b, d, g, pan=0.0, wobble=0.0):
    x = np.arange(int(R * d)) / R
    u = x / d
    hz = a * (b / a) ** u * (1 + wobble * np.sin(38 * x))
    q = 2 * np.pi * np.cumsum(hz) / R
    mix(t, (np.sin(q) + 0.20 * np.sin(q * 2.01)) * np.sin(np.pi * u) ** 0.72, g, pan)


# Acto 1 y 2 (0 - 37.5 s): Pulso nocturno tenso en Do menor (ciudad artificial)
dark_prog = [(48, [60, 63, 67]), (44, [56, 60, 63]), (46, [58, 62, 65]), (43, [55, 58, 62])]
for bar in range(19):
    s = 0.05 + bar * 1.90
    if 32.0 < s < 35.0:
        continue
    bn, ch = dark_prog[bar % 4]
    tone(s, bn - 12, 0.85, 0.068, 0.0, "bass")
    tone(s + 0.95, bn - 12, 0.65, 0.048, 0.0, "bass")
    for j, n in enumerate(ch):
        tone(s + 0.05 + j * 0.03, n, 1.45, 0.020, (j - 1) * 0.30, "bow")
    # Pulso de reloj insomne
    noise(s + 0.48, 0.04, 4800, 9500, 0.010, 0.25, True)
    noise(s + 1.42, 0.04, 4800, 9500, 0.010, -0.25, True)

# Acto 3 (39.0 - 56.8 s): Amanecer cálido y esperanzador en Sol mayor (piano/campanas + cuerdas suaves)
dawn_prog = [(55, [67, 71, 74, 78]), (52, [64, 67, 71, 74]), (48, [60, 64, 67, 71]), (50, [62, 66, 69, 74])]
for bar in range(9):
    s = 39.1 + bar * 1.95
    bn, ch = dawn_prog[bar % 4]
    tone(s, bn - 12, 1.4, 0.048, 0.0, "bass")
    for j, n in enumerate(ch):
        tone(s + j * 0.22, n, 1.2, 0.024, (j - 1.5) * 0.25, "rhodes")
    tone(s + 0.1, ch[0] + 12, 1.6, 0.018, 0.0, "bow")

# Efectos cinematográficos sincronizados
# Zumbido de dron en 10.6 - 14.0 s + destello de desaparición en 13.0 s + taza cayendo en 14.18 s
bend(10.6, 160, 290, 2.2, 0.045, 0.15, 0.06)
bend(12.6, 320, 980, 1.1, 0.075, 0.0, 0.08)
noise(12.7, 1.2, 900, 5200, 0.035)
# Impacto y salpicadura de la taza en el suelo (14.18 s)
noise(14.18, 0.22, 650, 3800, 0.065, 0.1, True)
tone(14.18, 42, 0.22, 0.075, 0.0, "bass")

# Pasos corriendo hacia la azotea (27.2 - 30.2 s)
for s in np.arange(27.2, 30.2, 0.32):
    noise(s, 0.08, 280, 1600, 0.038, 0.15 * np.sin(s * 9), True)

# Sirena del dron encima de BLUE dormido (34.5 - 38.6 s) + transición luminosa al amanecer
bend(34.5, 420, 740, 1.1, 0.065, 0.0, 0.05)
bend(35.8, 440, 820, 1.1, 0.072, 0.0, 0.05)
bend(37.1, 480, 1180, 1.5, 0.080, 0.0, 0.04)
noise(38.3, 1.1, 400, 2800, 0.040)

# Brisa suave de mañana y pájaros sutiles en el valle (40.5 - 56.5 s)
noise(40.0, 16.0, 350, 1400, 0.012)
for s in [41.5, 44.2, 55.6]:
    bend(s, 2100, 2850, 0.12, 0.018, 0.35)
    bend(s + 0.16, 2600, 2200, 0.14, 0.016, 0.35)

# Masterizado a -14 LUFS con ducking automático bajo la voz oficial blueoficial
out_pcm = master_audio_lufs(track, voice, rate=R, target_lufs=-14.0)
write("mix.wav", R, out_pcm)
