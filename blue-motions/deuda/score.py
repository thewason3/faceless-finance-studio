"""Partitura original urbana/suspenso en estéreo para deuda (52 s), masterizada a -14 LUFS."""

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
SECONDS = 52
track = np.zeros((SECONDS * R, 2))
rng = np.random.default_rng(1050)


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
            phi = z * (1 + a) + 0.07 * np.sin(28 * x)
            w += np.sin(phi) + 0.34 * np.sin(2 * phi) + 0.16 * np.sin(3 * phi)
        w *= 0.52 * np.sin(np.pi * u) ** 0.8
    elif style == "bass":
        w = np.sin(z + 7 * (1 - np.exp(-x * 52))) * np.exp(-4.2 * u)
    elif style == "rhodes":
        w = (np.sin(z) + 0.26 * np.sin(2 * z) * np.exp(-4 * u) + 0.08 * np.sin(3 * z) * np.exp(-7 * u)) * np.exp(-2.1 * u)
    else:
        w = sum(np.sin(z * k) * np.exp(-u * (3 + k)) / k**1.42 for k in [1, 2, 3.01, 5.1])
    mix(at, w * np.minimum(1, x * 340) * np.minimum(1, (d - x) * 30), g, p)


def noise(at, d, lo, hi, g, p=0.0, attack=False):
    w = sosfilt(butter(2, [lo, hi], fs=R, btype="band", output="sos"), rng.normal(size=int(d * R)))
    u = np.arange(len(w)) / len(w)
    mix(at, w / max(1e-6, w.std()) * (np.exp(-7 * u) if attack else np.sin(np.pi * u) ** 2), g, p)


def bend(t, a, b, d, g, pan=0.0, wobble=0.0):
    x = np.arange(int(R * d)) / R
    u = x / d
    hz = a * (b / a) ** u * (1 + wobble * np.sin(42 * x))
    q = 2 * np.pi * np.cumsum(hz) / R
    mix(t, (np.sin(q) + 0.22 * np.sin(q * 2.01)) * np.sin(np.pi * u) ** 0.72, g, pan)


# 1. Base musical moderna (lo-fi / misterio urbano en Re menor -> tensión en oficina -> remate épico)
chords = [
    (50, [62, 65, 69, 72]),  # Dm7
    (46, [58, 62, 65, 69]),  # Bbmaj7
    (48, [60, 64, 67, 71]),  # Cmaj7
    (45, [57, 60, 64, 69]),  # Am7
]
bar_len = 1.80
for bar in range(28):
    s = 0.05 + bar * bar_len
    if 35.8 < s < 41.0:
        continue  # pausa dramática para la excusa nerviosa del jefe
    bass_n, ch = chords[bar % len(chords)]
    tense = 22.0 < s < 35.8
    tone(s, bass_n - 12, 0.72, 0.068, 0.0, "bass")
    tone(s + 0.90, bass_n - 5, 0.58, 0.052, 0.0, "bass")
    for beat in [0.0, 0.90]:
        for j, n in enumerate(ch):
            tone(s + beat + j * 0.02, n, 0.55, 0.020 if not tense else 0.024, (j - 1.5) * 0.28, "bow" if tense else "rhodes")
    noise(s + 0.45, 0.06, 4200, 9200, 0.009, 0.25, True)
    noise(s + 1.35, 0.06, 4200, 9200, 0.009, -0.25, True)

# 2. Efectos sincronizados con los giros
# 2.05s: Encendido de $10,000,000 sobre BLUE
for j, n in enumerate([74, 77, 81, 86]):
    tone(2.02 + j * 0.07, n, 0.55, 0.048, -0.2 + j * 0.14)
tone(2.05, 38, 0.55, 0.11, 0.0, "bass")

# 11.2s: Refuerzo del "$10,000,000" en primer plano
tone(11.15, 86, 0.65, 0.065, 0.0)
tone(11.15, 38, 0.45, 0.095, 0.0, "bass")

# 23.0-27.8s: Pulsos ascendentes de radar/brillo al acercarse a la oficina del Jefe
for i, s in enumerate([23.4, 24.4, 25.3, 26.1, 26.8, 27.4]):
    tone(s, 74 + i * 2, 0.28, 0.036 + i * 0.006, 0.0)

# 28.15s: Apertura de puerta + acorde de descubrimiento del proyecto vendido
noise(28.10, 0.45, 220, 1200, 0.045, -0.15)
tone(30.15, 38, 0.85, 0.125, 0.0, "bass")
tone(30.18, 50, 1.4, 0.055, -0.2, "bow")
tone(30.20, 56, 1.4, 0.050, 0.2, "bow")

# 42.38s: ¡KA-CHING! El número sube en vivo de $10,000,000 a $10,000,050
tone(42.38, 86, 0.48, 0.090, 0.18)
tone(42.45, 93, 0.72, 0.095, -0.18)
noise(42.38, 0.08, 3200, 8200, 0.032, 0.0, True)

# 45.4s: Pitido sutil de grabación del teléfono
tone(45.45, 90, 0.14, 0.055, 0.15)

# 50.65s: Golpe final satisfactorio al revelar a todo el edificio mirando
tone(50.65, 38, 0.85, 0.130, 0.0, "bass")
for j, n in enumerate([62, 66, 69, 74]):
    tone(50.68 + j * 0.03, n, 1.15, 0.042, (j - 1.5) * 0.25, "rhodes")

# Whooshes sutiles en cortes de escena
for s in [6.05, 8.85, 12.45, 17.05, 22.45, 34.20, 40.80, 44.95]:
    noise(s - 0.14, 0.28, 340, 2100, 0.028, 0.14)

# Masterizado profesional a -14 LUFS integrados con ducking automático bajo la voz
out_pcm = master_audio_lufs(track, voice, rate=R, target_lufs=-14.0)
write("mix.wav", R, out_pcm)
