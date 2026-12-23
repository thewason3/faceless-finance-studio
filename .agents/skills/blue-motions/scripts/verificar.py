"""Verifica un MP4 vertical y sus tiempos SRT. No modifica los archivos."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess


def require(valid, message):
    if not valid:
        raise SystemExit(f"ERROR — {message}")


def stamp(value):
    require(
        re.fullmatch(r"\d{2}:[0-5]\d:[0-5]\d,\d{3}", value),
        f"Tiempo SRT inválido {value}",
    )
    h, m, s, ms = map(int, re.split("[:,]", value))
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("srt", type=Path)
    p.add_argument("segundos", type=Fraction)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--size", default="1080x1920")
    args = p.parse_args()
    require(args.video.is_file() and args.srt.is_file(), "Falta el MP4 o el SRT")
    src = str(args.video.resolve())
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", src]
        )
    )["streams"]
    require(
        [s["codec_type"] for s in streams] == ["video", "audio"],
        "Se espera una pista de video y otra de audio",
    )
    v, a = streams
    require(
        (v["codec_name"], v["pix_fmt"], a["codec_name"], a["channels"])
        == ("h264", "yuv420p", "aac", 2),
        "Se espera H.264 yuv420p y AAC estéreo",
    )
    require(f"{v['width']}x{v['height']}" == args.size, "Resolución inesperada")
    require(
        Fraction(v["avg_frame_rate"]) == args.fps
        and int(v["nb_frames"]) == args.segundos * args.fps,
        "Revisar fps y fotogramas",
    )
    require(
        all(abs(float(s["duration"]) - args.segundos) <= 0.05 for s in streams),
        "Revisar duración de audio y video",
    )
    cues = re.split(r"\n\s*\n", args.srt.read_text(encoding="utf-8-sig").strip())
    prev = 0
    for i, cue in enumerate(cues, 1):
        lines = cue.splitlines()
        require(
            len(lines) >= 3
            and lines[0] == str(i)
            and " --> " in lines[1]
            and any(s.strip() for s in lines[2:]),
            f"Bloque SRT {i} inválido",
        )
        start, end = map(stamp, lines[1].split(" --> ", 1))
        require(prev <= start < end <= args.segundos * 1000, f"Revisar tiempos SRT {i}")
        prev = end
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            src,
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    print(
        f"OK · {args.size} · {v['nb_frames']} cuadros · {len(cues)} subtítulos · "
        f"{args.video.stat().st_size / 2**20:.1f} MiB. Falta la revisión creativa."
    )


if __name__ == "__main__":
    main()
