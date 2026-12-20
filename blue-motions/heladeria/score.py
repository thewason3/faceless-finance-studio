"""Partitura original en estéreo para la heladería (46 s). Sincronizada con voz.mp3."""

import numpy as np
from scipy.signal import sosfilt, butter
from scipy.io.wavfile import read, write

R = 44100
rate, voice = read("voice.wav")
assert rate == R and voice.ndim == 1
SECONDS = 46
track = np.zeros((SECONDS * R, 2))
rng = np.random.default_rng(714)


def mix(at, w, gain, pan=0):
    i = round(at * R)
    if i < 0 or i >= len(track):
        return
    x = w[: len(track) - i] * gain
    track[i : i + len(x)] += x[:, None] * np.sqrt([1 - pan, 1 + pan])


def tone(at, m, d, g, p=0, style="bell"):
    f = 440 * 2 ** ((m - 69) / 12)
    x = np.arange(int(R * d)) / R
    u = x / d
    z = x * f * 2 * np.pi
    if style == "bow":
        w = 0
        for a in [-0.002, 0.002]:
            phi = z * (1 + a) + 0.09 * np.sin(31 * x)
            w += (
                np.sin(phi)
                + 0.34 * np.sin(2 * phi)
                + 0.19 * np.sin(3 * phi)
                + 0.096 * np.sin(4 * phi)
            )
        w *= 0.52 * np.sin(np.pi * u) ** 0.8
    elif style == "bass":
        w = np.sin(z + 8 * (1 - np.exp(-x * 55))) * np.exp(-5 * u)
    else:
        w = sum(
            np.sin(z * k) * np.exp(-u * (3 + k)) / k**1.44 for k in [1, 2, 3.01, 5.16]
        )
    mix(at, w * np.minimum(1, x * 350) * np.minimum(1, (d - x) * 35), g, p)


def noise(at, d, lo, hi, g, p=0, attack=False):
    w = sosfilt(
        butter(2, [lo, hi], fs=R, btype="band", output="sos"),
        rng.normal(size=int(d * R)),
    )
    u = np.arange(len(w)) / len(w)
    mix(at, w / w.std() * (np.exp(-7 * u) if attack else np.sin(np.pi * u) ** 2), g, p)


def bend(t, a, b, d, g, pan=0, wobble=0):
    x = np.arange(int(R * d)) / R
    u = x / d
    hz = a * (b / a) ** u * (1 + wobble * np.sin(48 * x))
    q = 2 * np.pi * np.cumsum(hz) / R
    mix(t, (np.sin(q) + 0.19 * np.sin(q * 2.02)) * np.sin(np.pi * u) ** 0.76, g, pan)


def ding_register(t):
    # Campanilla clásica de caja registradora
    tone(t, 88, 0.55, 0.085, 0.22)
    tone(t + 0.03, 95, 0.65, 0.070, 0.25)
    noise(t, 0.06, 2600, 7500, 0.025, 0.15, True)


def shrink_ray(t, d=0.90, hi=960, lo=190):
    # Sonido cómico descendente de encogimiento + brillo mágico
    bend(t, hi, lo, d, 0.085, 0.0, 0.08)
    noise(t, d * 0.75, 1200, 5200, 0.020, -0.18)
    tone(t + d * 0.82, 45, 0.28, 0.090, 0.0, "bass")


# 1. Tema musical veraniego retro en Fa mayor (bossa-marimba ligera)
# Se detiene brevemente para el remate de Doña Clara y el brócoli (39.6 - 41.2)
progression = [
    (53, [65, 69, 72]),  # F
    (50, [62, 65, 69]),  # Dm
    (55, [67, 70, 74]),  # Gm
    (48, [64, 67, 70]),  # C7
]
step = 1.50
for bar in range(26):
    s = 0.04 + bar * step
    if 39.2 < s < 41.0:
        continue
    bass_n, chord = progression[bar % len(progression)]
    # Bajo saltado alegre
    tone(s, bass_n - 12, 0.50, 0.062, 0.0, "bass")
    tone(s + 0.75, bass_n - 5, 0.45, 0.052, 0.0, "bass")
    # Acorde de marimba / campana pastel
    for beat in [0.38, 1.12]:
        for j, note in enumerate(chord):
            tone(s + beat + j * 0.02, note, 0.30, 0.026, (j - 1) * 0.35)
        noise(s + beat, 0.08, 3200, 7200, 0.009, 0.22, True)
    # Melodía juguetona cada 2 compases
    if bar % 2 == 0 and s < 35.0:
        mel = [77, 81, 79, 74] if (bar // 2) % 2 == 0 else [79, 81, 84, 77]
        for j, mn in enumerate(mel):
            tone(s + j * 0.36, mn, 0.34, 0.028, -0.28)

# 2. Efectos sincronizados con la acción
# 0-4s: Caja registradora + encogimiento de Mateo (#23)
ding_register(1.18)
shrink_ray(1.32, 1.10, 880, 210)

# 4-7.9s: Pasos alegres de Mateo con su cono
for s in [4.35, 4.85, 5.35, 5.85, 6.35, 6.85, 7.35]:
    noise(s, 0.09, 250, 1400, 0.028, -0.2, True)

# 7.9-11.8s: Brillo mágico de la Copa Galaxia
for j, n in enumerate([77, 81, 84, 89, 93]):
    tone(8.15 + j * 0.14, n, 0.65, 0.036, -0.25 + j * 0.12)

# 15.8-19.6s: BLUE se para de puntitas
bend(16.10, 220, 460, 0.55, 0.045, 0.0)

# 20.65s: Doña Clara aprieta el botón rojo
ding_register(20.68)

# 22.15s, 25.15s, 28.25s: Tres cobros consecutivos cada vez más agudos/dramáticos
ding_register(22.05)
shrink_ray(22.15, 0.88, 920, 240)

ding_register(25.05)
shrink_ray(25.15, 0.82, 1080, 310)

ding_register(28.15)
shrink_ray(28.25, 0.90, 1280, 420)

# 31.65s: Golpe gigante cuando baja la Copa Galaxia como un edificio
tone(31.65, 36, 0.72, 0.145, 0.0, "bass")
noise(31.65, 0.35, 60, 420, 0.095, 0.0, True)

# 41.15s: Revelación cómica de la montaña de brócoli (acorde de suspenso + descenso cómico)
tone(41.15, 50, 1.8, 0.075, -0.2, "bow")
tone(41.18, 56, 1.8, 0.068, 0.2, "bow")
tone(41.22, 61, 1.8, 0.055, 0.0, "bow")
# Remate final cómico (43.85s - 45.6s)
bend(43.88, 520, 165, 0.75, 0.072, 0.0, 0.06)
tone(44.55, 41, 0.65, 0.085, 0.0, "bass")

# Whooshes sutiles en cortes de escena
for s in [4.05, 7.90, 11.80, 15.75, 19.75, 30.90, 37.80, 40.90]:
    noise(s - 0.16, 0.32, 320, 2100, 0.032, 0.15)

# Mezcla de la voz limpia al frente (sin recortar ni acelerar)
v = voice.astype(float) / 32768
v /= max(1e-6, np.sqrt(np.mean(v**2))) * 5.2
track[: len(v)] += v[:, None] * 0.88

# Limitación suave y normalización segura por debajo de -1 dBTP (~ -14 LUFS)
peak_val = np.max(np.abs(track))
if peak_val > 0.88:
    track *= 0.88 / peak_val

write("mix.wav", R, np.int16(np.clip(track, -0.95, 0.95) * 32767))
