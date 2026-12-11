#!/usr/bin/env python3
"""Convert white-background editorial portraits into authentic torn-edge paper collage PNG cutouts + generate paper SFX."""
import math
import os
import random
import struct
import wave
from collections import deque

from PIL import Image, ImageFilter, ImageChops

ART_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/3f6a1450-76b2-4ab6-aee0-138cdb2bade0"
OUT_DIR = "/home/antigravity/faceless-finance-studio/public/collage"
SFX_DIR = os.path.join(OUT_DIR, "audio")
os.makedirs(SFX_DIR, exist_ok=True)


def make_torn_cutout(src_path: str, dst_path: str, border_px: int = 16, max_dim: int = 900) -> None:
    im = Image.open(src_path).convert("RGBA")
    im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    w, h = im.size
    px = im.load()

    # Flood-fill near-white background from all 4 edges (preserves interior white hair/shirts!)
    visited = bytearray(w * h)
    bg = bytearray(w * h)
    q = deque()

    def is_bg_white(r: int, g: int, b: int) -> bool:
        return r > 236 and g > 236 and b > 236 and (max(r, g, b) - min(r, g, b)) < 18

    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if is_bg_white(r, g, b):
                idx = y * w + x
                visited[idx] = 1
                bg[idx] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            idx = y * w + x
            if not visited[idx] and is_bg_white(r, g, b):
                visited[idx] = 1
                bg[idx] = 1
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not visited[nidx]:
                    r, g, b, _ = px[nx, ny]
                    if is_bg_white(r, g, b):
                        visited[nidx] = 1
                        bg[nidx] = 1
                        q.append((nx, ny))

    # Build clean foreground mask
    fg_mask = Image.new("L", (w, h), 0)
    fg_px = fg_mask.load()
    for y in range(h):
        row = y * w
        for x in range(w):
            if not bg[row + x]:
                fg_px[x, y] = 255

    # Pad canvas so torn border never clips
    pad = border_px + 20
    pw, ph = w + pad * 2, h + pad * 2
    padded_im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    padded_im.paste(im, (pad, pad), fg_mask)

    padded_mask = Image.new("L", (pw, ph), 0)
    padded_mask.paste(fg_mask, (pad, pad))

    # Dilate mask to create white paper margin
    dilated = padded_mask
    steps = max(1, border_px // 3)
    for _ in range(steps):
        dilated = dilated.filter(ImageFilter.MaxFilter(7))

    # Add organic torn-paper roughness to the outer edge
    rng = random.Random(1337)
    noise = Image.new("L", (pw // 6 + 1, ph // 6 + 1), 128)
    npx = noise.load()
    for ny in range(noise.size[1]):
        for nx in range(noise.size[0]):
            npx[nx, ny] = rng.randint(60, 210)
    noise = noise.resize((pw, ph), Image.Resampling.BILINEAR)

    blurred_dil = dilated.filter(ImageFilter.GaussianBlur(radius=4.0))
    torn_mask = Image.new("L", (pw, ph), 0)
    bd_px = blurred_dil.load()
    ns_px = noise.load()
    tm_px = torn_mask.load()
    for y in range(ph):
        for x in range(pw):
            val = bd_px[x, y] + (ns_px[x, y] - 128) * 0.55
            tm_px[x, y] = 255 if val > 118 else 0

    # Ensure original subject is always 100% inside torn paper
    torn_mask = ImageChops.lighter(torn_mask, padded_mask)

    # Composite off-white paper backing + subject photo on top
    paper_color = Image.new("RGBA", (pw, ph), (250, 245, 234, 255))
    result = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    result.paste(paper_color, (0, 0), torn_mask)
    result.alpha_composite(padded_im)

    # Crop tightly around torn mask
    bbox = torn_mask.getbbox()
    if bbox:
        result = result.crop(bbox)
    result.save(dst_path, "PNG")
    print(f"Saved torn cutout: {dst_path} ({result.size})")


def write_wav(path: str, samples: list[float], sr: int = 44100) -> None:
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        buf = bytearray()
        for s in samples:
            s = max(-0.98, min(0.98, s))
            buf.extend(struct.pack("<h", int(s * 32767)))
        wf.writeframes(bytes(buf))


def generate_paper_sfx() -> None:
    sr = 44100
    rng = random.Random(77)

    # 1. Paper rip / crinkle
    n = int(sr * 0.34)
    rip = []
    prev = 0.0
    for i in range(n):
        t = i / n
        env = math.sin(math.pi * t) ** 0.9 * (0.65 + 0.35 * math.sin(t * 48))
        raw = rng.uniform(-1, 1)
        hp = raw - prev * 0.65
        prev = raw
        rip.append(hp * env * 0.52)
    write_wav(os.path.join(SFX_DIR, "paper_rip.wav"), rip)

    # 2. Tape snap / stick
    n = int(sr * 0.14)
    tape = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 34)
        tape.append((rng.uniform(-1, 1) * 0.55 + math.sin(2 * math.pi * 620 * t) * 0.35) * env * 0.6)
    write_wav(os.path.join(SFX_DIR, "tape_snap.wav"), tape)

    # 3. Rubber stamp thud
    n = int(sr * 0.22)
    thud = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 22)
        freq = 155 * math.exp(-t * 14) + 52
        thud.append((math.sin(2 * math.pi * freq * t) * 0.85 + rng.uniform(-0.2, 0.2) * math.exp(-t * 60)) * env * 0.85)
    write_wav(os.path.join(SFX_DIR, "stamp_thud.wav"), thud)

    print("Generated paper collage SFX in", SFX_DIR)


if __name__ == "__main__":
    import shutil
    shutil.copy2(os.path.join(ART_DIR, "collage_paper_bg_1796960305395.jpg"), os.path.join(OUT_DIR, "paper_bg.jpg"))
    make_torn_cutout(os.path.join(ART_DIR, "cutout_young_man_1796960308576.jpg"), os.path.join(OUT_DIR, "young_man.png"), border_px=14)
    make_torn_cutout(os.path.join(ART_DIR, "cutout_old_man_1796960307027.jpg"), os.path.join(OUT_DIR, "old_man.png"), border_px=14)
    make_torn_cutout(os.path.join(ART_DIR, "cutout_watch_bills_1796960314627.jpg"), os.path.join(OUT_DIR, "watch_bills.png"), border_px=12)
    generate_paper_sfx()
