import subprocess, numpy as np
from scipy.signal import butter, sosfilt, resample
from scipy.io.wavfile import write

sr = 48000
a = np.frombuffer(
    subprocess.check_output(
        "ffmpeg -v error -i voz.mp3 -ar 48000 -ac 1 -f f32le -".split()
    ),
    np.float32,
)


def segment(i, j):
    b = a[round(i * sr) : round(j * sr)]
    return b * np.clip(
        np.minimum(np.arange(len(b)), np.arange(len(b))[::-1]) / 185, 0, 1
    )


def put(y, t, b):
    i = round(sr * t)
    y[i : i + len(b)] += b[: len(y) - i]


voice = np.zeros(round(35.3 * sr))
put(voice, 0.4, a)
for t, k in [(0.008, 0.93), (0.295, 1.055)]:
    for off, clip, vol in [
        (0, segment(8.018, 8.084), 1.27),
        (0.046, segment(29.516, 29.619), 0.85),
        (0.145, segment(29.836, 29.928), 3.85),
    ]:
        put(voice, t + off * k, resample(clip, round(len(clip) * k)) * vol)


def save(name, b):
    write(name + ".wav", sr, np.int16(np.clip(b, -0.99, 0.99) * 32767))


save("huzz", voice[: int(0.58 * sr)])
save("narracion", voice)
