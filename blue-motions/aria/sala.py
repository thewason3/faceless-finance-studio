"""Sustitución de las tres órbitas de la sala para el primer montaje."""

import json, subprocess, cv2, sys, os
import numpy as np
from pathlib import Path
from math import ceil

cv2.setNumThreads(1)


def run(s):
    subprocess.run(s.split(), check=True)


def count(file):
    return int(
        subprocess.check_output(
            f"ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 {file}".split()
        )
    )


for tag, fps, w, h, crf in [("hd", 24, 1920, 1080, 18), ("sm", 12, 768, 432, 26)]:
    src = f"/tmp/{tag}inicio.mp4"
    if not Path("/tmp/bak" + tag + ".mp4").exists():
        os.link(src, "/tmp/bak" + tag + ".mp4")
    src = "/tmp/bak" + tag + ".mp4"
    pts = json.loads(
        subprocess.check_output(
            f"ffprobe -v error -select_streams v -show_packets -show_entries packet=pts_time,flags -of json {src}".split()
        )
    )["packets"]
    n = len(pts)
    start = max(
        round(float(p["pts_time"]) * fps)
        for p in pts
        if "K" in p["flags"] and float(p["pts_time"]) < 291.27
    )
    print(tag, n, start, flush=True)
    assert n == 4421 * fps // 12
    run(f"ffmpeg -v error -y -i {src} -frames:v {start} -c:v copy /tmp/head{tag}.mp4")
    assert count(f"/tmp/head{tag}.mp4") == start
    proc = subprocess.Popen(
        f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1024x576 -r {fps} -i - -vf scale={w}:{h}:flags=lanczos,setsar=1 -pix_fmt yuv420p -c:v libx264 -threads 3 -preset veryfast -crf {crf} /tmp/end{tag}.mp4".split(),
        stdin=subprocess.PIPE,
    )
    cap = cv2.VideoCapture("/tmp/aria144.mp4")
    prev = -1
    cap.set(cv2.CAP_PROP_POS_FRAMES, start * 12 // fps - 1728)
    for k in range(start, n):
        j = k * 12 // fps
        if j != prev:
            ok, x = cap.read()
            assert ok
            if Path(f"/tmp/retoma{j:05}.png").exists():
                x = cv2.imread(f"/tmp/retoma{j:05}.png")
            prev = j
        proc.stdin.write(x.tobytes())
    proc.stdin.close()
    assert proc.wait() == 0
    Path("/tmp/salalist").write_text(
        f"file /tmp/head{tag}.mp4\nfile /tmp/end{tag}.mp4\n"
    )
    run(
        f"ffmpeg -y -v error -f concat -safe 0 -i /tmp/salalist -c copy /tmp/correct{tag}.mp4"
    )
    assert count(f"/tmp/correct{tag}.mp4") == n
    os.replace(f"/tmp/correct{tag}.mp4", f"/tmp/{tag}inicio.mp4")
