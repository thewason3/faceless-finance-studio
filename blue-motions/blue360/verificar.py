from accion import action, ball, impact, H, R, KICK, Z
from motor_v2 import M
import numpy as np
import json, subprocess

for i in range(960):
    t = i / 120
    p, s, k, f = action(t)
    for leg in p.legs:
        for a, b in [(leg.hip, leg.knee), (leg.knee, leg.ankle)]:
            assert abs(np.linalg.norm(a - b) - 0.83) < 1e-6
        for x in np.linspace(-0.16, 0.29, 15):
            v = leg.sole(x)
            floor = np.clip(np.floor((v[0] + 0.41) / 0.82), 0, 4) * 0.29
            assert v[1] > floor - 1e-6, (t, v, floor)
    if 4.95 <= t <= 6.03:
        chest = M(*p.root, a=-p.lean, b=-0.121 * p.swing + 0.22 * k - 0.47 * f)
        for side in (-1, 1):
            shoulder = (chest @ np.array([0, 0.859, 0.461 * side, 1]))[:3]
            assert np.linalg.norm(ball(t) + side * Z * (R + 0.061) - shoulder) <= 1.33
assert np.allclose(impact(), ball(KICK))
assert ball(7.7)[0] > 17.7 and H + R < ball(7.7)[1] < H + 3.8 - R
print("Apoyos, huesos, alcance y trayectoria comprobados")
for file, width in [("Blue360.mp4", 1080), ("movil.mp4", 540)]:
    v, a = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_frames",
                "-show_streams",
                "-of",
                "json",
                file,
            ]
        )
    )["streams"]
    assert (
        v["width"] == width
        and v["height"] == width * 16 // 9
        and v["nb_read_frames"] == "240"
    )
    assert a["channels"] == 2 and abs(float(a["duration"]) - 8) < 0.03
    print(file, v["duration"], a["duration"])
