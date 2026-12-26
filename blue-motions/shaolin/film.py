"""Cámaras, reparto y trayectorias. El reloj corre en segundos de la toma original."""
from sets import *

cuts = [
    0,
    1.23,
    2.68,
    4.23,
    5.1,
    6.24,
    7.32,
    8.51,
    10,
    10.96,
    12.35,
    14.12,
    15.75,
    17.56,
    18.72,
    20.4,
    21.72,
    22.91,
    24,
    25.75,
    27.16,
    28.28,
    30.43,
    31.83,
    33.15,
    34.59,
    35.93,
    37.39,
    38.84,
    40.54,
    42.15,
    43.24,
    44.31,
    45.48,
    46.61,
    47.94,
    49.84,
    51.54,
    52.96,
    54.49,
    56.708,
]


def sat(x):
    return min(1, max(0, x))


import subprocess

speech = np.frombuffer(
    subprocess.check_output(
        "ffmpeg -v error -i voz.mp3 -ar 24000 -ac 1 -f f32le -".split()
    ),
    "f",
)


def frame(t):
    i = int(np.searchsorted(cuts, t, "right")) - 1
    dt = t - cuts[i]
    u = dt / (cuts[i + 1] - cuts[i])
    c = S.cam
    world(
        (
            pitch
            if i < 11 or i >= 24
            else pond if i == 15 else posts if i in (17, 18) else courtyard
        ),
        t,
    )
    if i < 11 or i >= 24:
        net(max(0, t - 46.79))

    def close(x, y, z, side=1, d=1.12, angle=0):
        c(
            (x + side * (0.39 - 0.5 * u), y - 0.18 + 0.23 * u, z + d * (1 - 0.23 * u)),
            (x, y - 0.104, z),
            1.98,
            angle,
        )

    def talk(a=1):
        if not any(
            l <= t <= r
            for l, r in [
                (12.4, 13.75),
                (28.32, 30.02),
                (31.9, 32.7),
                (52.18, 52.65),
                (53, 55.92),
            ]
        ):
            return 4 if i == 10 else 1
        n = round(t * 24000)
        volume = np.std(speech[n - 450 : n + 560])
        return (
            (1 if a == 2 else a)
            if volume < 0.093
            else (5 if volume < 0.226 else 7 if a == 1 else 2)
        )

    def lineup(shock=False):
        for j in range(-5, 6):
            x = 0.47 + j * 0.685 if j >= 0 else -0.47 + (j + 1) * 0.685
            role = 1 if j == 0 else 3 + j % 4
            actor(
                x,
                -7.65 + 0.22 * cos(j * 3),
                0,
                role,
                "React_Shock" if shock else "Idle",
                (0.31 + t - 45.8) if shock else t + j % 3 * 0.55,
                2 if shock else 1,
                y=max(0, 0.18 * sin((t - 45.65) * 6)) if shock and t < 46.18 else 0,
                size=0.94 + 0.03 * (j % 4),
            )

    if i == 0:
        lineup()
        actor(-0.31, 1.62, pi - 0.15, 0, "Kick", 0.13 + u * 0.85, 1)
        ball(0.024, R, 0.92)
        c(
            (0.69 - u * 0.46, 1.52 - u * 0.91, 4.61 - u * 1.89),
            (-0.13, 1.05 - u * 0.46, -0.12),
            1.52,
            -0.072 + 0.13 * u,
        )
    elif i < 3:
        z = 4.5 - 2.67 * t
        actor(0, z, pi, 1, "Run", t, 1)
        ball(0.29 * cos(t * 8), R + 0.26 * abs(sin(t * 9)), z - 0.63, t)
        for j in (-1, 1):
            actor(j * 1.47, z + 1.2, pi, j + 5, "Run", t + 0.2 * j, 1)
        if i == 1:
            c((4 - u * 2, 3.9, z + 0.98), (0, 0.46, z - 0.7), 1.53, 0.12)
        if i == 2:
            c((-0.89 + 0.67 * u, 1.19, z - 2.2), (0, 1.09, z), 1.61)
    elif i <= 4:
        actor(0, 0, 0, 0, "React_Shock", t - 4.19, 2)
        ball(0, R, 0.7)
        if i == 3:
            c((1.1 - u * 0.73, 0.59, 3.6 - u), (0, 0.97, 0))
        else:
            close(0, 1.67, 0, 1, 1.2, -0.08)
    elif i <= 6 or i in [31, 32, 33, 34]:
        final = i >= 31
        h = t - (43.87 if final else 7.04)
        actor(-0.11, 0, pi, 0, "Kick", min(2.74, 1.19 + h * 1.26), 1 if final else 6)
        f = sat(h / 2.92) if final else max(0, h / 0.84)
        p = (
            0 if final else -5.44 * f,
            R + (0.96 * f + 0.085 * sin(pi * f) if final else 1.75 * f),
            -0.57 - 8.7 * f,
        )
        if final:
            if i >= 32:
                lineup(t > 45.75)
            if i == 34:
                p = (0, 1.12, -8.68 - (t - 46.61) * 4.1)
            for j in range(34):
                a = j * 2.4
                d = (t * 5 + j * 0.23) % 2.7
                if h > 0:
                    B(
                        0.12 * cos(a) * (1 + d),
                        p[1] + 0.1 * sin(a) * (1 + d),
                        p[2] + d,
                        0.019,
                        0.019,
                        0.5,
                        (0.35, -0.89, 1) if j % 2 else glow,
                    )
            if i == 31:
                c((1.45, 0.25 + u * 0.24, -0.97 + u), (0, 0.59, -0.21), 1.23, -0.11)
            if i == 32:
                c(
                    (0.52 - 0.18 * u, p[1] + 0.36, p[2] + 1.17),
                    (0, p[1], p[2] - 0.4),
                    1.47,
                    0.2 - 0.32 * u,
                )
            if i == 33:
                c((-0.16 + 0.32 * u, 1.17, -9.06), (0, 1, -6.2), 1.34, -0.11)
            if i == 34:
                c(
                    (0.67 + 0.8 * u, 1.45, -11.44 - u),
                    (0, 1.1, -9.41),
                    1.46,
                    0.09 * sin(dt * 43) * (1 - u),
                )
                for j in range(54):
                    a = j * 2.4
                    l = sat((dt - 0.16) * 2) * (1 + j % 4 * 0.34)
                    B(
                        l * cos(a),
                        1.12 + l * sin(a),
                        -9.2 - l,
                        0.025,
                        0.23,
                        0.026,
                        white,
                        a=a + t * 9,
                    )
        elif i == 5:
            c((1.64, 0.28 + 0.42 * u, -1.44 + u), (0, 0.61, -0.22), 1.4, 0.09)
        else:
            c(
                (p[0] * 0.82 + 1, 2.3 + u * 2, p[2] + 4.9),
                (p[0] * 0.83, 1, -8),
                1.27,
                -0.17,
            )
        ball(*p, max(0, h))
    elif i <= 10:
        actor(0.02, 0, 0, 1, "Shrug", t - 8.48, 3 if i < 10 else talk(4))
        actor(-1.36, 1.52, pi + 0.59, 0, "React_Shock", t, 5)
        if i == 7:
            c((-1.83 + u * 0.93, 1.57, 3.13), (-0.49, 1.28, 0.5), 1.33)
        if i == 8:
            close(0, 1.66, 0, -1, 1.37)
        if i == 9:
            c((-1.2, 1.3, -0.04 + u * 0.4), (-1.36, 1.5, 1.52), 1.73)
        if i == 10:
            close(0, 1.67, 0, 1, 1.15, -0.085)
    elif i < 15:
        if i < 13:
            z = 5 - 2.6 * (t - 14.12)
            actor(0, z, pi, 0, "Run", t, 1)
            ball(0.21, R + 0.1 * abs(sin(t * 9)), z - 0.68, t)
            if i == 11:
                c((4 - 3 * u, 7 - u * 4, z + 7), (0, 2, z - 4), 1.39, 0.1 - 0.1 * u)
            else:
                c((1.58 - u, 1.2, z - 3.2), (0, 1, z), 1.8)
        else:
            actor(-0.85, 0, -1.4, 0, "React_Shock", t - 19, 2)
            actor(0.84, 0, 1.45, 2, "Kick", min(2.7, 0.12 + t - 17.56), 1)
            ball(
                0.27 - max(0, t - 18.63) * 2.7,
                R + 0.33 * sin(min(pi, max(0, t - 18.63) * 4)),
                0.13 + max(0, t - 18.63) * 3,
                t,
            )
            if i == 13:
                c((0.33, 1 + u, 4 - u * 0.53), (0, 1, 0), 1.34)
            else:
                c(
                    (-1.41, 0.34 + u * 1.05, 2.76 + u),
                    (-0.25, 0.29 + u * 0.95, 0),
                    1.55,
                    -0.1,
                )
    elif i == 15:
        z = 3 - 4.45 * dt
        actor(0, z, pi, 0, "Run", dt * 1.4, 1, y=0.06)
        for j in range(6):
            age = dt - 0.241 * j
            if age < 0:
                continue
            x = (-1) ** j * 0.15
            zz = 3 - j * 1.072 - 0.37
            ring(x, 0.074, zz, 0.12 + age, (0.65, -0.95, 1))
            for k in range(12):
                if age < 0.54:
                    B(
                        x + age * cos(k),
                        0.064 + age * (2.8 - age * 5),
                        zz + age * sin(k),
                        0.04,
                        0.09,
                        0.04,
                        (0.72, -0.96, 1),
                        shape="round",
                    )
        c((2.19 - u * 1.91, 0.21 + u, z - 2.41), (0, 0.8, z), 1.52, 0.11)
    elif i == 16:
        a = sin(dt * 8)
        actor(-0.33 * a, 0, 0, 0, "Shaolin_Balance", 4 + dt, 1, tilt=0.38 * a)
        for j in range(3):
            B(
                0.39 * (-1) ** j,
                1.54,
                2.1 + j * 3 - dt * 7,
                0.34,
                0.25,
                0.34,
                "67596b",
                a=t * 9,
                shape="round",
            )
        c((0.51 - u, 1.04, 2.31), (0, 1.23, 0), 1.72, -0.085 * a)
    elif i < 20:
        actor(0.08, -0.07, 0, 0, "Shaolin_Balance", 4.7 + (t - 22.91) * 0.24, 6, y=2)
        a = (t - 23) * 1.73
        d = 2.96 if i == 17 else 5.2 if i == 18 else 2.4
        c(
            (d * sin(a), [1.65, 6.7 - u * 3, 3.62][i - 17], d * cos(a)),
            (0, 2.83 if i != 19 else 3.44, 0),
            1.66,
        )
    elif i < 24 or i >= 36:
        x = 0.72
        z = 0
        actor(
            -x,
            0.44,
            -1.05,
            0,
            "Shrug" if i == 21 else "React_Shock" if i >= 38 else "Idle",
            t - 28.25,
            talk(2) if i == 21 else 2 if i >= 37 else 0,
        )
        actor(
            x,
            0,
            0.75,
            2,
            "Shrug" if i in [23, 38] else "Idle",
            dt,
            0 if i == 22 else talk(1) if i in (23, 37, 38, 39) else 1,
        )
        if i in (20, 36):
            c((1.47 - u * 1.8, 1.1 + u * 0.55, 4.2 - u), (0.04, 1.15, 0), 1.56)
        if i in (21, 38):
            c((0.69 - u * 0.24, 1.48, 0.97 + u * 0.24), (-x, 1.54, 0.44), 2.24, 0.076)
        if i == 22:
            close(x, 1.65, 0, 1, 1.13)
        if i in (23, 37, 39):
            c(
                (-0.57 + u * 0.54, 1.36 + 0.35 * u, 1.25 - u * 0.51),
                (x, 1.59, 0),
                2.06 if i != 39 else 2.41,
                -0.06,
            )
    elif i < 27:
        actor(0, 0, 0, 0, "Idle", t, 1)
        actor(1.3, 1.24, 2.37, 1, "Shrug", t - 34.36, 4)
        ball(0.31, R, 0.48)
        if i == 24:
            c((-3 + u * 2, 4.5 - u * 3, 5.6 - u * 2), (0, 1, 0), 1.36)
        if i == 25:
            c((0.31, 1.41, -0.33 + u * 0.48), (1.3, 1.44, 1.24), 1.9)
        if i == 26:
            close(0, 1.65, 0, -1, 1.31)
    elif i <= 28 or i == 35:
        lineup(i == 35)
        if i == 27:
            c((5.6 - 10 * u, 1.46, -4.65), (3.6 - 7.2 * u, 1.13, -7.67), 1.71, 0.09)
        elif i == 28:
            c((1 - u * 2, 3 + u * 3, 2.3 + u * 2), (0, 1, -7.62), 1.33)
        else:
            close(0.47, 1.62, -7.43, 1, 1.38)
    else:
        z = 2.77 if i == 29 else 2.77 * (1 - u)
        actor(
            -0.11,
            z,
            pi,
            0,
            "Idle" if i == 29 else "Run",
            t,
            6 if dt < 1 and i == 29 else 1,
        )
        ball(0, R, -0.57)
        if i == 29:
            c((-0.42 + 0.61 * u, 1.53, z - 1.33 + 0.43 * u), (0, 1.6, z), 2.23)
        else:
            c((1.42 - 0.88 * u, 0.29 + u, z - 2.61), (0, 0.87, z), 1.59, -0.09)
    return S.draw(t)


if __name__ == "__main__":
    if test:
        out = Image.new("RGB", (1280, 8 * 284))
        for i, t in enumerate(cuts[:-1]):
            out.paste(
                Image.fromarray(frame(t + (cuts[i + 1] - t) * 0.55)).resize((160, 284)),
                (i % 8 * 160, i // 8 * 284),
            )
        out.crop((0, 0, 1280, 1420)).save("/tmp/contact.jpg", quality=91)
    else:
        for j in range(int(sys.argv[1]), int(sys.argv[2])):
            sys.stdout.buffer.write(frame(j / 24).tobytes())
