from math import *
from motor_v2 import M, BLUE_V2_PALETTE, viseme_from_char


def draw_character_v2(
    studio,
    G,
    palette=BLUE_V2_PALETTE,
    is_blue=True,
    mood=0.35,
    run=0.0,
    arms=(0.0, 0.0),
    elbows=(-0.20, -0.20),
    look=0.0,
    tilt=0.0,
    yaw=0.0,
    stretch=1.0,
    blink=1.0,
    viseme=None,
    sweat=False,
    t=0.0,
    lean=0.0,
    torso_yaw=0.0,
    phase=0.0,
    tired=0.0,
    shut=0.0,
    sitting=False,
    gait=None,
    arm_curl=0.0,
):
    """Rig oficial v2 estilo Roblox R15 joven adulto con vida constante, dedos articulados, ojeras y párpados."""
    B = studio.box
    skin, shirt, hair, accent, pants = palette
    white, black = "f8faff", "12101f"
    glow_eye = (1.0, -0.96, 0.85)
    neon_cyan = (0.30, -0.95, 1.0)

    breath = sin(t * 2.9 + phase)
    # Ciclo por distancia recorrida. Durante el apoyo, el pie retrocede
    # exactamente lo que avanza la cadera. El vuelo retorna en una curva suave.
    phase_step, weight, side, direction, sprint = gait or (0, 0, 0, 1, 0)
    phi = phase_step * 2 * pi
    sway = 0.049 * sin(phi) * weight * (1 - side)
    bob = weight * (0.055 + 0.035 * sprint) * cos(phi * 2)
    hip = (
        1.236 - getattr(studio, "squash", 0) + bob * (1 - side * 0.71) + 0.014 * breath
    )
    S = G @ M(sway, 0, 0)
    for i in [-1, 1]:
        u = (phase_step + (i + 1) * 0.25) % 1
        v = max(0, 2 * u - 1)
        reach = (
            (0.25 - u + v * v * (3 - 2 * v))
            * (1.44 - 0.7 * side + 0.4 * sprint)
            * weight
            * direction
        )
        lift = sin(pi * v) ** 2 * weight * (0.255 + 0.16 * sprint)
        # Dos huesos, rodilla orientada hacia delante incluso al salir de lado.
        wind = getattr(studio, "wind", 0)
        lift += wind * (0.21 + 0.156 * i * sin(6 * t))
        reach += wind * 0.4 * i * cos(t * 6)
        kick = getattr(studio, "kick", 0)
        if i == 1:
            reach += 0.86 * kick
            lift += 0.54 * kick
        elif kick:
            reach -= 0.34 * kick
        ankle = 0.129 + lift
        if sitting:
            ankle = 0.50
            reach = 0.63
            lateral = 0
        delta = hip - ankle
        forward = reach * (1 - side)
        lateral = (0.61 * i if sitting else reach * side) - sway + 0.13 * wind * i
        dist = sqrt(delta**2 + forward**2 + lateral**2)
        bend = sqrt(max(0, 0.62**2 - (dist * 0.5) ** 2))
        angle = atan2(forward, delta)
        knee = (
            i * 0.25 + lateral / 2 + (0.25 * i if sitting else 0),
            (hip + ankle) / 2 + sin(angle) * bend,
            forward / 2 + cos(angle) * bend,
        )
        foot = (i * 0.25 + lateral, ankle, forward)
        for start, end in [((i * 0.25, hip, 0), knee), (knee, foot)]:
            x, y, z = start
            dx, dy, dz = [e - w for w, e in zip(start, end)]
            bone = S @ M(x, y, z, a=atan2(dx, -dy)) @ M(r=-atan2(dz, hypot(dx, dy)))
            length = hypot(dx, dy, dz)
            B(0, -length / 2, 0, 0.404, length + 0.075, 0.414, pants, g=bone, tex=3)
        shoe = S @ M(*foot, r=lift * 0.7 * cos(v * pi))
        if i == 1:
            studio.shoe = shoe
        if getattr(studio, "bare", False):
            B(0, 0, 0.09, 0.43, 0.24, 0.68, skin, g=shoe)
            for toe in range(4):
                B(-0.15 + 0.10 * toe, -0.035, 0.437, 0.094, 0.135, 0.114, skin, g=shoe)
            continue
        B(0, 0, 0.085, 0.43, 0.227, 0.705, shirt if is_blue else accent, g=shoe)
        B(0, -0.09, 0.085, 0.45, 0.078, 0.731, white, g=shoe)
        B(0, 0.098, 0.19, 0.33, 0.042, 0.12, white, g=shoe)
    twist = 0.157 * cos(phi) * weight * (1 - side)
    T_lean = lean + (0.075 + 0.14 * sprint) * weight * (1 - side) + 0.019 * breath
    T = S @ M(
        0,
        hip,
        0,
        r=T_lean,
        b=torso_yaw + twist + 0.03 * sin(t * 1.9 + phase),
        a=-sway * 0.86,
    )

    def A(*a, **kw):
        B(*a, g=T, **kw)

    chest_rel = 0.64
    neck_rel = 1.26

    A(0, chest_rel, 0, 1.12, 1.22, 0.62, shirt, rough=0.62, tex=3)
    A(
        0,
        chest_rel - 0.54,
        0,
        1.14,
        0.14,
        0.64,
        "1138a8" if is_blue else pants,
        rough=0.58,
        tex=3,
    )

    if is_blue:
        A(0, chest_rel - 0.34, 0.32, 0.62, 0.24, 0.06, "1448d6", rough=0.62, tex=3)
        A(0, chest_rel + 0.10, 0.33, 0.14, 0.36, 0.05, white, rough=0.25)
        A(-0.08, chest_rel + 0.22, 0.33, 0.14, 0.10, 0.05, white, rough=0.25)
        A(0, chest_rel - 0.05, 0.33, 0.28, 0.08, 0.05, white, rough=0.25)
        A(0, 0.65, 0.36, 0.49, 1.16, 0.08, "ffb400", tex=3)
        A(0, 1.16, -0.32, 1.28, 0.39, 0.64, "ffb300", tex=3)
        for j in [-1, 1]:
            A(0.267 * j, 0.65, 0.38, 0.047, 1.14, 0.055, white)
            A(0.124 * j, 0.685, 0.439, 0.061, 0.081, 0.06, "15142c")
            A(
                0.124 * j + getattr(studio, "wind", 0) * sin(t * 12) * 0.047,
                0.91,
                0.43,
                0.042,
                0.42,
                0.047,
                white,
            )
            B(
                0,
                0,
                0,
                0.61,
                0.17,
                0.2,
                "ffb500",
                g=T @ M(j * 0.252, 1.148, 0.367, a=j * 0.29),
            )
        A(0, neck_rel - 0.08, 0.0, 0.96, 0.20, 0.68, "ffb500", rough=0.60, tex=3)
        for i in [-1, 1]:
            A(i * 0.24, neck_rel - 0.22, 0.33, 0.045, 0.22, 0.04, white, rough=0.30)

    # Brazos articulados + manos con 4 dedos separados y pulgar (estilo La isla)
    studio.chest = T
    studio.hands = []
    la, ra = arms
    if weight and side < 0.5:
        amp = (0.47 + 0.24 * sprint) * cos(phi) * weight
        la, ra = la + amp, ra - amp
    le, re = elbows
    le -= (0.16 + 0.48 * sprint) * weight * (1 - side)
    re -= (0.16 + 0.48 * sprint) * weight * (1 - side)
    idle_arm = 0.05 * sin(t * 2.5 + phase)
    for i, ang, elb in [(-1, la + idle_arm, le), (1, ra - idle_arm, re)]:
        U = T @ M(i * 0.74, chest_rel + 0.44, 0, r=ang, a=i * (0.09 + 0.02 * breath))
        B(
            0,
            -0.25,
            0,
            0.39 if is_blue else 0.34,
            0.55,
            0.39,
            shirt,
            g=U,
            rough=0.62,
            tex=3,
        )
        if is_blue:
            B(i * 0.125, -0.25, 0.195, 0.052, 0.49, 0.027, white, g=U)
            B(0, -0.396, 0, 0.396, 0.062, 0.403, white, g=U)
        F = U @ M(0, -0.49, 0, r=elb)
        if arm_curl and i == 1:
            F = F @ M(a=-arm_curl)
        B(
            0,
            -0.23,
            0,
            0.36 if is_blue else 0.31,
            0.49,
            0.30,
            "1448d6" if is_blue else shirt,
            g=F,
            rough=0.62,
            tex=3,
        )
        studio.hands.append(F @ M(0, -0.52, 0.05))
        # Palma + 4 dedos articulados + pulgar
        B(0, -0.45, 0.01, 0.25, 0.17, 0.18, skin, g=F, rough=0.44)
        for fi in range(4):
            fx = (fi - 1.5) * 0.062
            B(fx, -0.57, 0.03, 0.048, 0.13, 0.06, skin, g=F, rough=0.44)
        B(-i * 0.14, -0.46, 0.09, 0.075, 0.11, 0.07, skin, g=F, rough=0.44)

    HG = T @ M(
        0,
        neck_rel + 0.56,
        0,
        r=tilt + 0.02 * sin(t * 2.2 + phase),
        b=yaw,
        a=0.036 * sin(3 * t + phase),
    )

    studio.head = HG

    def H(*a, **kw):
        B(*a, g=HG, **kw)

    H(0, 0, 0, 1.06, 1.04, 1.02, skin, rough=0.42)
    H(0, 0.46, -0.06, 1.15, 0.26, 1.12, hair, rough=0.52)
    H(0, 0.06, -0.44, 1.14, 0.80, 0.26, hair, rough=0.52)
    for i in [-1, 1]:
        H(0.55 * i, -0.08, -0.02, 0.13, 0.24, 0.24, skin, rough=0.42)
        H(0.54 * i, 0.18, -0.05, 0.10, 0.44, 0.94, hair, rough=0.52)

    if is_blue:
        H(0, 0.672, -0.041, 1.25, 0.355, 1.15, "ec0818", tex=3)
        H(0, 0.844, -0.05, 1.09, 0.082, 1.01, "c70719", tex=3)
        H(0, 0.535, -0.68, 1.34, 0.094, 1.01, "d80d19", tex=3)
        H(0, 0.632, 0.532, 0.57, 0.243, 0.067, hair)
        H(0, 0.557, 0.58, 0.566, 0.097, 0.043, white)
        for j in range(-2, 3):
            H(j * 0.086, 0.557, 0.606, 0.032, 0.035, 0.018, "817688")
            B(
                0,
                0,
                0,
                0.208,
                0.18 + 0.09 * (j % 2),
                0.235,
                hair,
                g=HG
                @ M(
                    j * 0.215,
                    0.403 + 0.036 * sin(j * 8),
                    0.49,
                    r=-0.22 + getattr(studio, "wind", 0) * sin(t * 13 + j) * 0.45,
                    a=-0.19 + 0.18 * sin(j),
                ),
            )
        for j in [-1, 1]:
            H(j * 0.513, 0.16, 0.291, 0.131, 0.37, 0.24, hair)
    if is_blue:
        for j in (-1, 1):
            H(j * 0.58, 0.7, 0.17, 0.026, 0.017, 0.72, "ff5643")
            H(j * 0.55, 0.61, 0.503, 0.018, 0.14, 0.04, "ff4928")
            H(j * 0.525, 0.287, 0.415, 0.147, 0.23, 0.166, hair, tex=3)
    auto_blink = 1.0 - exp(
        -(((t - (1.2 + phase + 3.3 * round((t - 1.2 - phase) / 3.3))) / 0.06) ** 2)
    )
    eff_blink = max(0.0, min(blink, auto_blink) * (1.0 - shut))
    lift = max(0.0, -mood)
    for i in [-1, 1]:
        if eff_blink > 0.15:
            H(
                i * 0.24,
                -0.02,
                0.51,
                0.28,
                0.30 * eff_blink * (1 + 0.12 * lift),
                0.10,
                white,
                0,
                rough=0.10,
            )
            ex = i * 0.23 + 0.055 * look
            if is_blue:
                H(
                    ex,
                    -0.013,
                    0.561,
                    0.179,
                    0.255 * eff_blink,
                    0.083,
                    "632514",
                    rough=0.22,
                )
                H(
                    ex + 0.037,
                    -0.071 * eff_blink,
                    0.606,
                    0.03,
                    0.03 * eff_blink,
                    0.017,
                    "ffd598",
                    1,
                )
            H(
                ex,
                -0.02,
                0.56,
                0.155,
                0.23 * eff_blink,
                0.08,
                black,
                0,
                rough=0.06,
            )
            H(
                ex - 0.024,
                0.03 * eff_blink,
                0.60,
                0.060,
                0.065 * eff_blink,
                0.03,
                glow_eye,
                0,
            )
        else:
            H(i * 0.24, -0.04, 0.52, 0.28, 0.045, 0.05, black)
        # Ojeras visibles cuando tired > 0 (4 días sin dormir)
        if tired > 0.1:
            H(i * 0.24, -0.17, 0.518, 0.26, 0.065 * tired, 0.025, "634c75", rough=0.7)
        B(
            0,
            0,
            0,
            0.30,
            0.058,
            0.048,
            hair,
            g=HG
            @ M(
                0.24 * i,
                0.17 + 0.06 * lift - 0.06 * shut,
                0.575,
                a=i * (-0.16 * mood + -0.49 * lift),
            ),
            rough=0.5,
        )
        H(0.39 * i, -0.20, 0.51, 0.14, 0.045, 0.02, "e6725c", rough=0.6)

    if viseme is not None:
        h, w = viseme_from_char(viseme)
    else:
        h = 0.026 + 0.14 * lift + 0.048 * max(mood, 0.0)
        w = 0.32 + 0.11 * mood
    for j in range(-9, 10):
        u = j / 9.3
        x = w * u / 2
        y = -0.28 + 0.06 * mood * u * u - 0.22 * h
        d = h * sqrt(max(0.0, 1 - u * u))
        H(x, y, 0.525, w / 18, d + 0.005, 0.022, "2e0d22", rough=0.4)
        if h > 0.072 and abs(u) < 0.8:
            H(x, y + 0.28 * d, 0.542, w / 18, 0.24 * d, 0.012, white, rough=0.14)
        if h > 0.12 and abs(u) < 0.62:
            H(x, y - 0.28 * d, 0.541, w / 18, 0.24 * d, 0.012, "f25c7a", rough=0.25)

    if sweat:
        H(
            0.46,
            0.12 - 0.34 * ((t * 1.6 + phase) % 1),
            0.56,
            0.09,
            0.16,
            0.08,
            neon_cyan,
            1,
        )
