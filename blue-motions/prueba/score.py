"""Lluvia, corte del ambiente, pulsos del reloj y retorno del impacto."""

import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt

rate = 44100
t = np.arange(6 * rate) / rate
env = np.interp(t, [0, 0.12, 1.41, 1.66, 4.9, 5, 5.72, 6], [0, 1, 1, 0, 0, 1, 1, 0])
noise = np.random.default_rng(74).standard_normal(t.size)
rain = sosfilt(butter(2, 3000, "high", fs=rate, output="sos"), noise)
mix = env * (0.042 * rain + 0.14 * np.sin(2 * np.pi * (58 * t + 2 * t * t)))
for at, hz in [(1.17, 49), (1.46, 63), (2, 1370), (3, 1120), (4, 1370), (5, 47)]:
    u = np.maximum(0, t - at)
    decay = 5 if hz < 100 else 55
    mix += np.exp(-decay * u) * (
        0.36 * np.sin(2 * np.pi * (hz * u + 0.88 * (1 - np.exp(-80 * u))))
        + 0.09 * noise * (u > 0)
    )
for hz in [220, 330, 440, 554]:
    mix += (
        0.053
        * np.sin(t * 2 * np.pi * hz)
        * np.sin(np.pi * np.clip((t - 1.55) / 3.5, 0, 1))
    )
write("mix.wav", rate, (np.tanh(mix) * 31700).astype("int16"))
