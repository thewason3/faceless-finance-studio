from pathlib import Path
import numpy as np, subprocess, re

sr = 48000
audio = np.frombuffer(
    subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            "voz.mp3",
            "-ar",
            str(sr),
            "-ac",
            "1",
            "-f",
            "f32le",
            "-",
        ]
    ),
    np.float32,
)


def timecode(t, srt=False):
    s = round(t * 1000 if srt else t * 100)
    m, r = divmod(s, 60000 if srt else 6000)
    return (
        f"00:{m:02}:{r // 1000:02},{r % 1000:03}"
        if srt
        else f"0:{m:02}:{r // 100:02}.{r % 100:02}"
    )


ass = r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Voz,DejaVu Sans,86,&H00FFFFFF,&H00FFFFFF,&H0014090F,&H76050000,-1,0,0,0,103,100,0,0,1,8,4,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
out = ""
idx = 0
from PIL import ImageFont

font = ImageFont.truetype("DejaVuSans-Bold.ttf", 76)
lines = [
    (float(a), b)
    for a, b in (row.split(" ", 1) for row in Path("voz.txt").read_text().splitlines())
] + [(56.29, "")]
for (a, txt), (end, _) in zip(lines, lines[1:]):
    rms = np.abs(audio[int(a * sr) : int(end * sr)])
    active = np.nonzero(rms > 0.041)[0]
    b = min(end, a + active[-1] / sr + 0.076) if len(active) else end
    words = txt.split()
    wt = np.array([len(re.sub(r"\W", "", word)) ** 0.72 + 0.34 for word in words])
    starts = a + (b - a) * np.cumsum(np.r_[0, wt]) / wt.sum()
    i = 0
    while i < len(words):
        j = min(i + 5, len(words))
        while j > i + 1 and (
            font.getlength(" ".join(words[i:j]).upper()) > 863
            or (len(words) - j == 1 and j - i == 3)
        ):
            j -= 1
        l = starts[i]
        r = starts[j]
        phrase = " ".join(words[i:j])
        idx += 1
        out += f"{idx}\n{timecode(l, True)} --> {timecode(r, True)}\n{phrase}\n\n"
        color = (
            r"\c&H45E5FF&"
            if re.search(
                r"fútbol|ciudad|menos|portero|axel|china|shaolin|agua|piedras|postes|tres|listo|11|disparé|red|silencio|blue|10 %|fuerza",
                phrase.lower(),
            )
            else ""
        )
        tag = r"{\pos(512,1360)\fscx91\fscy91\t(0,70,\fscx101\fscy100)" + color + "}"
        if l < 1.2 or 6.25 < l < 8.5 or 43.2 < l < 47.89:
            tag = tag.replace("1360", "1525")
        ass += f"Dialogue: 0,{timecode(l)},{timecode(r)},Voz,,0,0,0,,{tag}{phrase.upper()}\n"
        i = j
Path("guion.srt").write_text(out.rstrip() + "\n")
Path("palabras.ass").write_text(ass)


# Rótulos de situación y acentos de animación dibujados con libass.
def cue(a, b, tags, txt):
    global ass
    ass += f"Dialogue: 1,{timecode(a)},{timecode(b)},Voz,,0,0,0,,{{{tags}}}{txt}\n"


cue(
    0,
    1.23,
    r"\pos(525,345)\fs112\frz4\bord11\shad9\fscx93\fscy93\t(0,150,\fscx109\fscy109)\t(150,300,\fscx98\fscy98)",
    r"¿1 CONTRA {\c&H2FD9FF&}11?",
)
cue(
    14.18,
    15.72,
    r"\move(375,304,516,304,0,178)\fs68\fad(98,100)\c&H49DDFF&",
    "DENGFENG · CHINA",
)
cue(38.87, 40.43, r"\pos(509,302)\fs96\fad(90,100)\frz-3", "1  VS  11")
cue(
    54.43,
    56.36,
    r"\pos(506,332)\fs166\bord13\shad10\frz6\c&H34E9FF&\fscx41\fscy41\t(0,105,\fscx108\fscy108)\t(106,205,\fscx98\fscy98)",
    "¿10 %?",
)
from math import cos, sin, pi

for a, d in [
    (7.04, 0.21),
    (18.64, 0.17),
    (43.87, 0.43),
    (44.32, 1.13),
    (46.79, 0.5),
    (54.43, 0.24),
]:
    for j in range(36):
        theta = j * pi / 18
        x, y = 655 * cos(theta), 1180 * sin(theta)
        z = 0.52 + (j * 47 % 17) * 0.019
        shape = f"m {int(540+x)} {int(960+y)} l {int(540+x*z)} {int(960+y*z)} {int(540+x-32*sin(theta))} {int(960+y+32*cos(theta))}"
        cue(a, a + d, r"\an7\pos(0,0)\p1\bord0\shad0\alpha&H62&\fad(25,130)", shape)
Path("palabras.ass").write_text(ass)
