#!/usr/bin/env python3
"""Generate clean studio SFX WAV assets (whoosh, pop, chip, rise, ambient_bed) with zero external deps."""
import math
import os
import random
import struct
import wave

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "public", "audio")
os.makedirs(OUT_DIR, exist_ok=True)
SR = 44100


def write_wav(filename: str, samples: list[float]) -> None:
    path = os.path.join(OUT_DIR, filename)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for s in samples:
            clamped = max(-0.98, min(0.98, s))
            frames.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(frames))


def gen_whoosh(dur: float = 0.55) -> list[float]:
    n = int(SR * dur)
    rng = random.Random(42)
    lp = 0.0
    out = []
    for i in range(n):
        t = i / n
        env = math.sin(math.pi * t) ** 1.6
        cutoff = 0.03 + 0.25 * math.sin(math.pi * t)
        noise = rng.uniform(-1.0, 1.0)
        lp = lp + cutoff * (noise - lp)
        tone = math.sin(2 * math.pi * (120 + 260 * t) * (i / SR)) * 0.22
        out.append((lp * 0.85 + tone) * env * 0.65)
    return out


def gen_pop(dur: float = 0.16) -> list[float]:
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 28.0)
        freq = 540 * math.exp(-t * 6.5) + 180
        out.append(math.sin(2 * math.pi * freq * t) * env * 0.7)
    return out


def gen_chip(dur: float = 0.24) -> list[float]:
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 22.0)
        s = (
            math.sin(2 * math.pi * 2450 * t) * 0.45
            + math.sin(2 * math.pi * 3820 * t) * 0.35
            + math.sin(2 * math.pi * 5180 * t) * 0.20
        )
        out.append(s * env * 0.55)
    return out


def gen_rise(dur: float = 1.4) -> list[float]:
    n = int(SR * dur)
    out = []
    notes = [261.63, 329.63, 392.00, 523.25]  # C major warm chord swell
    for i in range(n):
        t = i / SR
        env = math.sin(math.pi * (i / n)) ** 1.3
        s = sum(math.sin(2 * math.pi * f * t) for f in notes) / len(notes)
        out.append(s * env * 0.45)
    return out


def gen_ambient_bed(dur: float = 16.5) -> list[float]:
    n = int(SR * dur)
    out = []
    # Subtle warm midnight synth pad (C2 + G2 + D3 + Eb3 minor finance atmosphere)
    freqs = [65.41, 98.00, 146.83, 155.56]
    for i in range(n):
        t = i / SR
        fade_in = min(1.0, t / 1.0)
        fade_out = min(1.0, (dur - t) / 1.2)
        pulse = 0.85 + 0.15 * math.sin(2 * math.pi * 0.5 * t)
        s = sum(math.sin(2 * math.pi * f * t) for f in freqs) / len(freqs)
        out.append(s * fade_in * fade_out * pulse * 0.28)
    return out


if __name__ == "__main__":
    write_wav("whoosh.wav", gen_whoosh())
    write_wav("pop.wav", gen_pop())
    write_wav("chip.wav", gen_chip())
    write_wav("rise.wav", gen_rise())
    write_wav("ambient_bed.wav", gen_ambient_bed())
    print("Generated 5 studio SFX assets in", OUT_DIR)
