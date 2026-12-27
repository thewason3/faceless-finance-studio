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
] + [(38.55, "")]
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
                r"rey|monedas|princesa|ogro|encantado|lava|dragón|silla|otro|37|común|comer|roncaba|enamoré|recompensa|dos mil|ejército|persiguiendo",
                phrase.lower(),
            )
            else ""
        )
        tag = r"{\pos(512,1360)\fscx91\fscy91\t(0,70,\fscx101\fscy100)" + color + "}"
        if 14 < l < 15.81 or 31.47 < l < 36.1:
            tag = tag.replace("1360", "1525")
        ass += f"Dialogue: 0,{timecode(l)},{timecode(r)},Voz,,0,0,0,,{tag}{phrase.upper()}\n"
        i = j
Path("guion.srt").write_text(out.rstrip() + "\n")
Path("palabras.ass").write_text(ass)


# Rótulos de situación y acentos de animación dibujados con libass.
def cue(a, b, tags, txt):
    global ass
    ass += f"Dialogue: 1,{timecode(a)},{timecode(b)},Voz,,0,0,0,,{{{tags}}}{txt}\n"


for a, b, s in [
    (1.03, 2.29, "+1.000"),
    (17.34, 18.67, "×37"),
    (34.53, 35.99, "+2.000"),
]:
    cue(
        a,
        b,
        r"\pos(530,315)\fs132\bord10\frz5\c&H40DEFF&\fad(44,92)\fscx69\fscy69\t(0,110,\fscx108\fscy108)\t(110,188,\fscx100\fscy100)",
        s,
    )
for a, b in [(11.07, 11.18), (14.42, 14.51)]:
    cue(
        a,
        b,
        r"\an7\pos(0,0)\p1\bord0\shad0\alpha&HA4&\fad(5,86)",
        "m 0 0 l 1080 0 1080 1920 0 1920",
    )
Path("palabras.ass").write_text(ass)
