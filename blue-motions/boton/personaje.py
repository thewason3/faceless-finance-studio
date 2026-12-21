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
):
    """Rig oficial v2 estilo Roblox R15 joven adulto con vida constante, dedos articulados, ojeras y párpados."""
    B = studio.box
    skin, shirt, hair, accent, pants = palette
    white, black = "f8faff", "12101f"
    glow_eye = (1.0, -0.96, 0.85)
    neon_cyan = (0.30, -0.95, 1.0)

    breath = sin(t * 2.9 + phase)
    walk_bob = 0.085 * abs(run) if not sitting else 0.0
    dyn_stretch = stretch * (1.0 + 0.014 * breath)
    inv = 1.0 / sqrt(max(0.65, dyn_stretch))
    S = G @ M(0, walk_bob, 0, sx=inv, sy=dyn_stretch, sz=inv)

    hip = 1.32
    for i in [-1, 1]:
        if sitting:
            L1 = S @ M(i * 0.28, hip, 0, r=-1.45, b=i * 0.18)
            B(0, -0.32, 0, 0.42, 0.64, 0.44, pants, g=L1, rough=0.65, tex=3)
            L2 = L1 @ M(0, -0.60, 0, r=0.45)
            B(0, -0.30, 0, 0.40, 0.60, 0.42, pants, g=L2, rough=0.65, tex=3)
            B(
                0,
                -0.60,
                0.08,
                0.43,
                0.23,
                0.70,
                shirt if is_blue else accent,
                g=L2,
                rough=0.32,
            )
            B(0, -0.69, 0.08, 0.44, 0.08, 0.72, white, g=L2, rough=0.25)
        else:
            leg_ang = run * i
            knee_ang = max(0.08, -leg_ang * 0.85) if abs(run) > 0.05 else 0.04
            L1 = S @ M(i * 0.25, hip, 0, r=leg_ang)
            B(0, -0.32, 0, 0.42, 0.64, 0.44, pants, g=L1, rough=0.65, tex=3)
            L2 = L1 @ M(0, -0.62, 0, r=knee_ang)
            B(0, -0.31, 0, 0.40, 0.60, 0.42, pants, g=L2, rough=0.65, tex=3)
            B(
                0,
                -0.62,
                0.08,
                0.43,
                0.23,
                0.70,
                shirt if is_blue else accent,
                g=L2,
                rough=0.32,
            )
            B(0, -0.71, 0.08, 0.44, 0.08, 0.72, white, g=L2, rough=0.25)

    T_lean = lean + (0.10 * abs(run) if not sitting else 0.0) + 0.015 * breath
    T = S @ M(0, hip, 0, r=T_lean, b=torso_yaw + 0.03 * sin(t * 1.9 + phase))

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
            A(0.124 * j, 0.91, 0.43, 0.042, 0.42, 0.047, white)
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
    la, ra = arms
    le, re = elbows
    idle_arm = 0.05 * sin(t * 2.5 + phase)
    for i, ang, elb in [(-1, la + idle_arm, le), (1, ra - idle_arm, re)]:
        U = T @ M(i * 0.74, chest_rel + 0.44, 0, r=ang, a=i * (0.09 + 0.02 * breath))
        B(0, -0.25, 0, 0.32, 0.52, 0.34, shirt, g=U, rough=0.62, tex=3)
        if is_blue:
            B(i * 0.125, -0.25, 0.166, 0.052, 0.49, 0.027, white, g=U)
            B(0, -0.396, 0, 0.33, 0.062, 0.351, white, g=U)
        F = U @ M(0, -0.49, 0, r=elb)
        B(
            0,
            -0.23,
            0,
            0.29,
            0.46,
            0.30,
            "1448d6" if is_blue else shirt,
            g=F,
            rough=0.62,
            tex=3,
        )
        # Palma + 4 dedos articulados + pulgar
        B(0, -0.45, 0.01, 0.25, 0.17, 0.18, skin, g=F, rough=0.44)
        for fi in range(4):
            fx = (fi - 1.5) * 0.062
            B(fx, -0.57, 0.03, 0.048, 0.13, 0.06, skin, g=F, rough=0.44)
        B(-i * 0.14, -0.46, 0.09, 0.075, 0.11, 0.07, skin, g=F, rough=0.44)

    HG = T @ M(0, neck_rel + 0.56, 0, r=tilt + 0.02 * sin(t * 2.2 + phase), b=yaw)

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
                    r=-0.22,
                    a=-0.19 + 0.18 * sin(j),
                ),
            )
        for j in [-1, 1]:
            H(j * 0.513, 0.16, 0.291, 0.131, 0.37, 0.24, hair)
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
                int(not is_blue),
                rough=0.10,
            )
            ex = i * 0.23 + 0.055 * look
            H(
                ex,
                -0.02,
                0.56,
                0.155,
                0.23 * eff_blink,
                0.08,
                black,
                int(not is_blue),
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
                int(not is_blue),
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
