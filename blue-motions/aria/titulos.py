from pathlib import Path
import subprocess, re, textwrap
import numpy as np
from scipy.io.wavfile import read

sr, w = read("/tmp/ariavoz.wav")
energy = np.mean(abs(w[: len(w) // 320 * 320].reshape(-1, 320).astype(float)), axis=1)


def stamp(t, srt=True):
    f = 1000 if srt else 100
    v = round(t * f)
    return (
        f"00:{v//(f*60):02}:{v//f%60:02},{v%1000:03}"
        if srt
        else f"0:{v//(f*60):02}:{v//f%60:02}.{v%100:02}"
    )


out = []
lines = [row.split(" ", 1) for row in Path("voz.txt").read_text().splitlines()] + [
    ["707.10", ""]
]
for (a, txt), (b, _) in zip(lines, lines[1:]):
    a, b = float(a), float(b)
    phrases = txt.split("|")
    weights = [len(re.sub("[^a-záéíóúñ]", "", p.lower())) ** 0.82 for p in phrases]
    e = energy[round(a * 100) : round(b * 100)]
    s = np.cumsum(np.where(e > 290, 1.0, 0.16))
    start = a
    for j, p in enumerate(phrases):
        target = np.searchsorted(s, s[-1] * sum(weights[: j + 1]) / sum(weights))
        grid = np.arange(
            max(int(100 * (start - a + 0.5)), target - 48), min(target + 49, len(e))
        )
        end = b
        if j < len(weights) - 1 and len(grid):
            smooth = np.convolve((e > 225).astype(float), np.ones(13) / 13, "same")
            end = (
                a
                + grid[np.argmin(0.63 * smooth[grid] + ((grid - target) / 49) ** 2)]
                / 100
            )
        assert end > start
        words = p.split()
        if len(p) > 43:
            k = min(
                range(1, len(words)),
                key=lambda k: abs(len(" ".join(words[:k])) - len(p) / 2),
            )
            p = " ".join(words[:k]) + "\n" + " ".join(words[k:])
        out.append(f"{len(out)+1}\n{stamp(start)} --> {stamp(end)}\n{p}")
        start = end
Path("Aria.srt").write_text("\n\n".join(out) + "\n")
ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Voz,DejaVu Sans,72,&H00DEF6FF,&H00FFFFFF,&H002B0B18,&H65050000,-1,0,0,0,100,100,1,0,1,6,4,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for a, b, txt in [
    (27.63, 31.21, "TRES DÍAS ANTES"),
    (32.1, 36.1, "BLUE  /  CARPINTERO"),
    (64.98, 69.03, "DEUDA   −900"),
    (72.16, 76.28, "AHORROS   4"),
    (85.34, 88.3, "SE BUSCA UN HÉROE"),
    (89.02, 92.55, "RECOMPENSA   1.000"),
    (129.01, 133.6, "37 DESAPARECIDOS"),
    (144.4, 147.27, "EL BOSQUE ENCANTADO"),
    (164.08, 166.46, "PRECIO   5"),
    (188.2, 192.01, "EL PUENTE DE BRUNO"),
    (213.1, 215.26, "PEAJE   2"),
    (252, 254.41, "184 ESCALONES"),
    (291.71, 294.53, "37 ENCONTRADOS"),
    (381.72, 382.65, "DOMINGO"),
    (445.21, 447.43, "EL CASTILLO"),
    (453.86, 455.81, "+1.000"),
    (492.26, 494.3, "+2.000"),
    (495.14, 496.28, "GRATIS"),
    (597.01, 599.41, "DEUDA   0"),
    (642.93, 645.36, "SEIS MESES DESPUÉS"),
    (658.11, 661.41, "LA POSADA DE BLUE Y ARIA"),
]:
    tag = r"{\an7\pos(90,76)\fad(110,135)\fs59\c&H71DAFF&}"
    ass += f"Dialogue: 0,{stamp(a,False)},{stamp(b,False)},Voz,,0,0,0,,{tag}{txt}\n"
Path("cartelas.ass").write_text(ass)
