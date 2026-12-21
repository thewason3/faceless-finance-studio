"""Postproducción RGB sobre cuadros de montaje. Funciona en tubería y sobre el render de trabajo."""

import cv2
import numpy as np
import sys

cv2.setNumThreads(1)
W, H = 720, 1280
u = np.arange(256) / 255.0


def grade(cold):
    tables = []
    for low, gamma, hi in (
        [(2, 1.1, 255), (6, 1.0, 255), (17, 0.94, 255)]
        if cold
        else [(4, 0.97, 255), (3, 1.0, 252), (13, 1.03, 247)]
    ):
        tables.append(
            np.interp(u**gamma, [0, 0.18, 0.5, 0.85, 1], [low, 35, 129, 226, hi])
        )
    return np.asarray(tables, dtype="uint8").T.reshape(256, 1, 3)


warm, ice = grade(False), grade(True)
Y, X = np.indices((H, W), dtype="f")
dx = X - W * 0.48
dy = Y - H * 0.48
radius = np.hypot(dx, dy) + 0.01


def lens(im, t):
    cold = 19.45 <= t < 38.65 or t < 3.2
    im = cv2.LUT(im, ice if cold else warm)
    # flare streak, only over concentrated peaks away from type
    small = cv2.resize(im, (W // 5, H // 5), interpolation=cv2.INTER_AREA)
    peaks = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
    peaks = cv2.subtract(peaks, 208)
    peaks[:52] = 0
    peaks[172:] = 0
    glow = cv2.GaussianBlur(peaks, (43, 3), 10, sigmaY=0.63)
    glow = cv2.resize(glow, (W, H))
    im = cv2.add(
        im, cv2.merge([glow // 2, glow, glow] if cold else [glow, glow // 2, glow // 4])
    )
    for start in (19.45, 38.65):
        q = (t - start) / 0.51
        if 0 <= q < 1:
            # outward refraction with two narrow edges, fading below captions
            z = radius - 760 * q**0.77
            wave = (
                np.exp(-np.square(z / 31))
                * (1 - q)
                * np.clip((H * 0.71 - Y) / 42, 0, 1)
            )
            scale = wave * 11 / radius
            im = cv2.remap(
                im,
                X + dx * scale,
                Y + dy * scale,
                cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_REFLECT,
            )
            aura = np.uint8(wave * 105)
            im = cv2.add(
                im,
                cv2.merge(
                    [aura // 3, aura, aura]
                    if start < 20
                    else [aura, aura // 2, aura // 4]
                ),
            )
    return im


if __name__ == "__main__":
    cap = cv2.VideoCapture(sys.argv[1]) if len(sys.argv) > 1 else None
    for i in range(48 * 24):
        if cap is None:
            im = np.frombuffer(sys.stdin.buffer.read(W * H * 3), np.uint8).reshape(
                H, W, 3
            )
        else:
            ok, frame = cap.read()
            if not ok:
                raise RuntimeError(f"Falta el cuadro {i}")
            if len(sys.argv) > 2:
                from pathlib import Path

                patch = Path(sys.argv[2]) / f"{i}.png"
                if patch.is_file():
                    frame = cv2.imread(str(patch))
            im = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        sys.stdout.buffer.write(lens(im, i / 24).tobytes())
