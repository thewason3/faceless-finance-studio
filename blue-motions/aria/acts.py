def cabin(g):
    B(0, 2.35, 0, 8, 4.7, 5, "edb578", g, k=6)
    for s in [-1, 1]:
        box(s * 2.2, 5.8, 0, 5.73, 0.4, 6.8, "b03735", g, a=-s * 0.58)
        B(s * 2.19, 2.42, 2.51, 1.86, 1.77, 0.21, glow, g)
        for j in [-1, 0, 1]:
            B(s * 2.19 + j * 0.83, 2.42, 2.68, 0.112, 1.97, 0.18, ink, g)
        B(s * 2.19, 2.42, 2.69, 2, 0.11, 0.17, ink, g)
        B(3.91 * s, 2.45, 2.5, 0.27, 4.91, 0.27, "73232a", g)
    for j in range(6):
        B(0, 4.67 + j * 0.41, 0, 7.6 - j * 1.34, 0.448, 5.28, "994831", g)
    B(0, 1.63, 2.58, 1.86, 3.26, 0.17, "6f352e", g)
    gem(g, 0.53, 1.57, 2.69, 0.19)
    B(2.07, 6.44, -1, 1, 3, 1, steel, g)


def table(g):
    box(0, 1.24, 0, 3.61, 0.23, 1.52, "a14f29", g)
    for s in [-1, 1]:
        for j in [-1, 1]:
            B(1.46 * s, 0.61, 0.54 * j, 0.22, 1.22, 0.22, "612131", g)


def paper(g):
    box(0, 0, 0, 1.54, 1.77, 0.08, cream, g)
    for j in range(5):
        B(-0.09, 0.491 - 0.18 * j, 0.053, 1 - 0.13 * (j % 2), 0.058, 0.014, ink, g)
    gem(g, 0.34, -0.532, 0.084, 0.225, ruby)


path()
mountains()
for s in [-1, 1]:
    for j in range(4):
        cabin(M(9 * s, 0, j * 6 - 9, b=pi * s / 2, s=0.84))
cabin(M(0, 0, -7, s=1.25))
treeX = -3.7
trees(treeX, 0, 1.33)
trees(5, -3, 1.36)
village = reset()
for j in range(-7, 8):
    B(j, -0.1, 0, 0.99, 0.2, 17, "b17b4c" if j % 2 else "b76a43", k=6)
for j in range(4):
    g = M(b=j * pi / 2)
    for k in range(11):
        B(
            0,
            0.34 + k * 0.71,
            -6,
            13,
            0.7,
            0.53,
            "7b3941" if k % 2 else "663337",
            g,
            k=6,
        )
    for s in [-1, 1]:
        B(3 * s, 3, -5.67, 2.5, 2.8, 0.14, glow, g)
        B(3 * s, 3, -5.52, 0.11, 3, 0.27, ink, g)
        B(3 * s, 3, -5.52, 2.6, 0.11, 0.27, ink, g)
        B(1.23 * s, 3.4, -5.6, 0.28, 7, 0.46, ink, g)
        for k in range(4):
            B(s * 4.9, 0.33 + k * 0.5, -4, 0.33, 0.32, 3.31, "c58a47", g, b=1.53)
table(M(-2, 0, -3))
chair(M(2, 1, -3))
shop = reset()


def close(p, side=1, D=3.13):
    x, y, z = p
    cam(
        (x + side * 1.28, y - 0.36, z + D),
        (x - side * 0.53, y + 0.07, z + D * 0.82),
        (x, y - 0.21, z),
        l=1.94,
        r=0.045 * side,
    )


def scene(w, t):
    world(w, t)


def rest(t, n):
    s = (-1) ** i
    wave = sin(t * 4)
    p = (0, 3, 0)
    q = (0, 2, 0)
    if n in (
        "home",
        "house",
        "move",
        "door",
        "guards",
        "lost",
        "horn",
        "notice",
        "ad",
        "think",
        "bed",
        "standing",
    ):
        world(village, t)
        if n in ("notice", "ad"):
            S.plain = True
            actor(2, t, -2.45, 0.37, 1.33, arms=(-1.17, -1.77 + 0.47 * wave), sz=0.76)
            paper(M(-3.67, 2.1, 0.726, s=1.2))
            if n == "notice":
                cam((1.32, 2, 6), (-2, 2.17, 4), (-2.74, 1.66, 0), (-3.1, 2, 0.42))
            else:
                cam((-3, 2.61, 4), (-3.9, 1.98, 2.49), (-3.68, 2.14, 0.74))
            return
        if n == "guards":
            for j in [-1, 1]:
                guard(M(1.74 * j, 0, -3 + d * 1.54), t * 8)
        if n == "horn":
            S.plain = True
            actor(2, t, 1.85, -0.42, mood=0.38, sz=0.77, arms=(-1.38, -1.43))
            B(1.85, 2.11, 0.6, 0.21, 0.21, 1.24, gold, shape="tube")
            B(1.85, 2.11, 1.19, 0.74, 0.74, 0.23, gold, shape="tube")
        if n == "bed":
            table(M(1.48, 0, -0.61))
            box(1.48, 1.51, -0.61, 3.52, 0.31, 1.57, cream)
        z = -1.98 + 1.41 * d if n in ("home", "guards", "move") else 0
        actor(
            0,
            t,
            0,
            z,
            dist=z if z else None,
            mood=-0.97 if n in ("lost", "guards", "horn", "move") else 0.76,
            arms=(-0.25, -0.98 + 0.52 * wave),
            yaw=0.32 * sin(t * 2),
        )
        if n in ("standing", "think", "lost"):
            close(p, s)
        elif n == "house":
            cam((5, 6, 11), (-3, 3, 8), (0, 2.8, -3))
        else:
            cam((3 * s, 1.51, 6.52 + z), (-1 * s, 2.54, 5 + z), (0, 1.97, z))
    elif n in (
        "fix",
        "father",
        "sad",
        "debt",
        "tax",
        "cash",
        "button",
        "coin",
        "sign",
        "desk",
        "hammer",
    ):
        world(shop if n not in ("sign", "coin") else court, t)
        table(M(0, 0, 0.97))
        a = 0.68 * sin(12 * t)
        actor(
            0,
            t,
            0,
            -0.16,
            arms=(-0.69, -1.13 + a * 0.75),
            mood=-0.8 if n in ("sad", "debt", "button", "tax") else 0.6,
            tilt=0.25,
            yaw=0.26 * sin(t),
        )
        if n in ("fix", "hammer", "father"):
            box(0, 1.51, 0.96, 2.16, 0.27, 0.48, "f9bb68")
            g = M(0.81, 1.98 + 0.24 * a, 0.91, r=1 + a * 0.69)
            B(0, 0, 0, 0.13, 1.42, 0.141, "803522", g)
            box(0, 0.62, 0, 0.69, 0.38, 0.375, steel, g)
        if n in ("debt", "tax", "sign", "desk"):
            paper(M(0, 1.61, 1.12, r=-1.31))
        if n in ("cash", "button", "coin", "sad"):
            for j in range(4):
                coin(M(-1 + j * 0.518, 1.46, 1, r=-1.28, b=0.14))
            B(0.53, 1.48, 1.42, 0.42, 0.42, 0.11, ruby, r=1.57, shape="tube")
            B(1.21, 1.61, 1, 0.97, 0.457, 0.571, "eb9744", shape="rock")
            if n == "coin":
                coin(M(0, 2.11 + 0.44 * sin(u * pi), 1.45, s=1.52, b=t * 6))
        if n in ("tax", "button", "sign", "cash"):
            cam((0.71, 4, 3.37), (-0.27, 3.22, 2.42), (0, 1.56, 1.19), l=2.03)
        elif n in ("sad", "father"):
            close(p, -1)
        else:
            cam((2.95 * s, 2.88, 5), (0.56 * s, 1.94, 4.14), (0, 2.12, 0.4))
    elif n in ("queue", "castle", "armor", "empty", "left", "horses"):
        world(road, t)
        if n == "castle":
            cam((7, 4, 11), (-2, 9, 6), (0, 6, -11), l=1.32)
            return
        for j in range(9):
            if n != "empty":
                guard(
                    M(
                        (j % 3 - 1) * 2.2,
                        0,
                        -j // 3 * 2 + (d * 5 if n == "left" else 0),
                    ),
                    t * 8 if n == "left" else 0.34,
                )
        if n in ("horses", "empty"):
            horse(M(2.32, 0, 1, b=0.81), t * 0.32)
        if n in ("queue", "empty"):
            actor(0, t, -2.1, 1.94, mood=-1, yaw=-0.5)
        cam(
            (4.63, 3.6, 7),
            (-3.27, 1.41, 6.38),
            (0, 1.86, 0),
            l=2 if n == "armor" else 1.38,
        )
    elif n in (
        "king",
        "ask",
        "pact",
        "portraits",
        "wall",
        "blue",
        "shrug",
        "silent",
        "worry",
        "quote",
    ):
        world(court, t)
        if n in ("portraits", "wall"):
            for j in range(37):
                g = M((j % 10 - 4.5) * 1.61, 0.94 + (j // 10) * 1.92, -2)
                box(0, 0, 0, 1.55, 1.86, 0.24, gold, g)
                box(0, 0, 0.14, 1.34, 1.67, 0.17, navy, g)
                guard(g @ M(0, -0.671, 0.32, s=0.41))
                for k in [-1, 1]:
                    B(0, 0, 0.85, 0.113, 1.56, 0.055, "ff1432", g, a=0.71 * k)
            if n == "wall":
                cam((-3.34, 3, 1.24), (3.15, 3.8, 1.18), (-3, 3, -2), (3, 3.8, -2))
            else:
                cam((2, 3, 5), (0, 4, 9), (0, 3.5, -2))
            return
        S.voice = 2 if n in ("king", "ask", "quote") else 0 if n == "blue" else -1
        actor(
            2,
            t,
            -1.531,
            0,
            -0.44,
            mood=-0.63 if n == "silent" else 0.84,
            arms=(-0.34, -1.18 + 0.34 * wave),
        )
        actor(
            0,
            t,
            1.3,
            0,
            0.56,
            mood=-0.87 if n != "blue" else 0.52,
            arms=(-0.84 + 0.43 * wave, -0.6),
            look=-1,
        )
        if n in ("blue", "worry"):
            close((1.3, 3, 0), -1)
        elif n in ("king", "ask", "silent", "quote"):
            close((-1.53, 2.83, 0), 1)
        else:
            cam((2.33, 2.67, 6.51), (-2, 1.74, 5.27), (0, 2, 0))
    else:
        later(t, n)


def fire(x, z, t, y=0, s=1):
    for j in range(16):
        a = j * 2.4
        h = (t * 2 + j * 0.77) % 1
        cone(
            x + 0.39 * s * cos(a),
            y + 0.11 * s + h * 0.78 * s,
            z + 0.34 * s * sin(a),
            0.59 * s * (1 - h * 0.78),
            (0.65 + 0.5 * cos(j + t * 6)) * s,
            (1, -0.25 - 0.58 * h, 0.043),
            I,
            0.16 * sin(a + t * 6),
        )


def bruno(t, g=I, fall=0):
    # Aplica la transformación completa a Bruno
    last = [len(v) for v in S.objs]
    dragon(t, fall)
    for l, rows in zip(last, S.objs):
        for j in range(l, len(rows)):
            a = rows[j]
            rows[j] = (*(g @ np.array(a[:16]).reshape(4, 4).T).T.flat, *a[16:])


def fallchair(t, factor):
    chair(
        M(
            0.21 + factor * 2.4,
            3.05 - factor * 2.23,
            0.79 + 2.39 * (1 - factor),
            s=0.82,
            r=2.48 + factor * 5,
            a=t * 3,
        )
    )


def later(t, n):
    wave = sin(t * 5)
    s = (-1) ** i
    if n in (
        "forest",
        "map",
        "oak",
        "flower",
        "fungus",
        "pop",
        "loop",
        "tree",
        "treepay",
        "asktree",
        "branch",
        "laugh",
        "helm",
        "lost2",
        "wood",
    ):
        world(forest, t)
        if n in ("forest", "map", "loop", "wood"):
            z = d * 1.9 - 3.43
            actor(
                0,
                t,
                0,
                z,
                dist=z,
                mood=0.65 if n == "forest" else -0.83,
                yaw=0.54 * sin(t * 3),
                arms=(-0.91, -0.72),
            )
            if n == "map":
                paper(M(0, 1.98, z + 1.08, s=0.68, r=-0.34))
                cam((1.68, 3.57, z + 1.88), (1, 2.1, z + 3), (0, 2.56, z + 0.34))
            else:
                a = -1.27 * s + 1.93 * s * f
                S.cam(
                    (sin(a) * 4.42, 1.8 + 1.39 * f, z + cos(a) * 4.42),
                    (0, 1.98, z),
                    1.57,
                )
            return
        if n in ("flower", "fungus", "pop"):
            actor(
                0,
                t,
                1.27,
                0,
                0.57,
                mood=-1,
                y=1.16 * sin(u * pi) if n == "pop" else 0,
                arms=(-f * 2, -f * 2),
            )
            cyl(0, 0.44, 0, 0.367, 0.9, cream)
            cone(0, 0.86, 0, 1.56, 0.57, "ff2266")
            if n == "flower":
                B(0, 2.4, 0, 1.54, 1.74, 1.4, ruby, shape="rock")
                box(0, 2.4, 0.67, 1.07, 0.42 + 0.21 * wave, 0.162, ink)
                for j in range(5):
                    cone(
                        -0.42 + j * 0.21, 2.61 + 0.11 * wave, 0.77, 0.144, -0.33, cream
                    )
            if n == "pop":
                burst(M(0, 1, 0), d * 0.82, 54)
            cam(
                (-0.52, 0.73, 2.55),
                (1.37, 1.7, 5.72),
                (0, 1.28 if n != "flower" else 2, 0),
                (0.5, 2, 0),
                r=0.052 * wave,
            )
            return
        trees(-1.53, 0, 1.22)
        for j in [-1, 1]:
            box(-1.53 + j * 0.246, 2.94, 0.6, 0.313, 0.433, 0.191, cream)
            box(-1.47 + j * 0.246, 2.914, 0.695, 0.136, 0.251, 0.084, ink)
            box(-1.53 + j * 0.251, 3.24, 0.611, 0.43, 0.094, 0.19, ink, a=j * 0.28)
        box(-1.53, 2.44, 0.62, 0.625, 0.16 + 0.137 * wave, 0.151, ink)
        actor(
            0,
            t,
            1.01,
            0,
            1,
            mood=-0.86 if n != "branch" else 0.9,
            arms=(-1.1, -0.61),
            yaw=-0.23,
        )
        if n == "branch":
            B(-0.16, 2.83, 0, 2.2, 0.311, 0.292, "6b3423", a=0.12)
            for j in range(4):
                B(-0.24 + j * 0.111, 2.82, 0, 0.108, 0.392, 0.399, cream, a=0.12)
        if n == "treepay":
            for j in range(5):
                coin(
                    M(
                        -2.4 + 0.56 * j,
                        1.86 + 0.19 * sin(j + t * 4),
                        1.32,
                        b=0.48 * sin(t * 4 + j),
                    )
                )
        if n in ("laugh", "helm", "treepay"):
            close((-1.55, 2.77, 0.54), 1, 3.44)
        elif n in ("asktree", "lost2"):
            close((1.07, 3, 0.02), -1)
        else:
            cam((-1.52, 1.86, 6), (2.1, 2.24, 5), (-0.25, 2.26, 0))
    elif n in (
        "river",
        "tower",
        "steps",
        "quake",
        "roar",
        "fang",
        "brave",
        "fee",
        "two",
        "bruno",
        "yell",
        "tail",
        "horns",
        "fly",
        "smash",
        "down",
        "jefa",
        "who",
    ):
        world(lava, t)
        if n in ("river", "tower", "steps", "quake"):
            z = -5 + d * 1.49
            actor(0, t, 0, z, dist=z, mood=-0.96, tilt=-0.11)
            if n == "river":
                cam((9, 8, z + 6), (5, 2, z + 5), (0, 0.53, z))
            if n == "tower":
                cam((1, 2, z - 3), (2, 5, z - 6), (0, 3, 15), (0, 9, 17))
            if n == "steps":
                cam(
                    (1, 0.37, z + 1.51),
                    (0.17, 1.71, z + 2.79),
                    (0, 0.43, z),
                    (0, 1.78, z),
                )
            if n == "quake":
                cam(
                    (1.06, 1.71, z + 4.5),
                    (0.03, 2.41, z + 2.29),
                    (0, 2.58, z),
                    (0, 3, z),
                    r=0.068 * sin(26 * t),
                )
            return
        if n in ("fly", "horns", "smash"):
            v = sin(t * 6)
            g = M(1.66 * v, 2.24 + sin(5 * t), 0, a=v * 0.29)
            bruno(t, g)
            actor(
                0,
                t,
                0.92,
                4.71,
                g=g,
                y=4.81,
                sz=0.71,
                roll=v * 0.68,
                mood=-1,
                arms=(-2.43, -2.2),
            )
            if n == "smash":
                B(6 - 5 * f, 2, 5, 7, 12, 8, "74334b", shape="rock")
                burst(M(1, 4.21, 4), max(0, d - 0.58), 48)
            cam((-6, 7, 1), (2.51, 7, -3), (0, 6, 5), l=1.21, r=0.15 * v)
            return
        flip = n in ("down", "jefa", "who")
        bruno(t, M(0, 1 if flip else 0, 0), 0.81 if flip else 0)
        actor(
            0,
            t,
            0,
            0.11,
            pi - 0.48 if n not in ("brave", "two", "who") else 0.07,
            y=1.51 * sin(u * pi) if n == "tail" else 0,
            mood=-0.99,
            arms=(-0.64, -1.04),
            shut=0.96 if n == "brave" else 0,
        )
        if n in ("fee", "two"):
            for j in [-1, 1]:
                coin(
                    M(
                        0.64 * j,
                        2.71 + 0.24 * sin(t * 5 + j),
                        2.49,
                        s=1.73,
                        b=0.45 * wave,
                    )
                )
        if n == "tail":
            B(0, 0.67, 1.47 - 3 * u, 7, 0.63, 0.54, ruby, a=0.19)
        if n in ("fang", "yell", "fee"):
            cam(
                (1.42, 3.71, 0.91),
                (-0.72, 3.48, 1.99),
                (0, 3.53, 4.8),
                l=1.48,
                r=0.093 * wave if n == "yell" else 0,
            )
        elif n in ("brave", "two", "who"):
            close((0, 3, 0), -1, 2.26)
        else:
            cam((3.82, 1.4, -3.92), (4.21, 3.67, 0.36), (0, 2.39, 2.88), l=1.28)
    elif n in (
        "stair",
        "grin",
        "enter",
        "throw",
        "hit",
        "again",
        "second",
        "wait",
        "why",
        "inside",
        "swords",
        "wealth",
        "mend",
        "strange",
        "listen",
        "hall",
        "cook",
        "cards",
        "wash",
        "dead",
        "toilet",
        "reject",
        "window",
        "roomtalk",
        "plan",
        "deal",
        "terms",
        "accept",
        "second2",
    ):
        world(room, t)
        if n in ("hall", "cook", "cards", "wash", "toilet"):
            if n == "hall" and t > 305:
                guard(M(0, 0, 0, s=1.18), 0.33 * sin(3 * t))
                for j in [-1, 1]:
                    guard(M(j * 2.42, 0, -0.8, b=0.42 * j), wave)
                if t < 330:
                    cyl(-0.88, 0.47, 1.04, 0.89, 0.91, steel)
                    cyl(-0.88, 0.95, 1.04, 0.79, 0.061, ice)
                    B(-1.21, 1.73, 0.99, 0.097, 2.42, 0.11, "864329", a=0.22)
                    box(-1.48, 2.94, 0.99, 0.76, 0.24, 0.26, cream, a=0.22)
                    cam(
                        (-2, 0.87, 3.99),
                        (1.21, 2.71, 4.06),
                        (-0.64, 1.23, 0.21),
                        (0, 2.9, 0),
                    )
                else:
                    paper(M(-0.68, 2 + 0.26 * wave, 1.06, s=0.67, a=0.23 * wave))
                    cam((-2.81, 2.41, 4.32), (0.87, 3, 3.26), (0, 2.52, 0.12))
                return
            for j in range(37 if n == "hall" else 4):
                guard(
                    M(
                        (j % 7 - 3 if n == "hall" else j - 1.5) * 1.35,
                        0.04 * sin(t * 3 + j),
                        1.67 - 1.22 * (j // 7),
                        s=0.65 if n == "hall" else 0.72,
                        b=0.26 * sin(t * 2 + j),
                    )
                )
            if n != "hall":
                table(M(0, 0, 0.97))
                for j in [-1, 0, 1]:
                    if n == "cards":
                        paper(M(j, 0.1 + 1.35, 1, s=0.39, r=-1.57, b=j * 0.44))
                    else:
                        cyl(j, 1.48, 1, 0.871, 0.241 if n == "cook" else 0.094, cream)
                if n == "cook":
                    fire(-1, 1, t, 1.66, 0.49)
                cam((2.69, 2, 4.63), (-1.46, 2.44, 4.21), (0, 1.82, 0.41))
            else:
                cam((0.92, 2.34, 5.21), (-1.14, 6.37, 5.88), (0, 1.07, 0), l=1.37)
            return
        if n in ("inside", "swords", "wealth"):
            table(M(-2.7, 0, -3))
            chair(M(-1.18, 1, -1))
            box(2.57, 0.63, -3, 3.9, 1.21, 4.91, "ab1456")
            box(2.57, 1.43, -4, 3.32, 0.48, 1.27, cream)
            for j in range(7):
                box(-4 + j * 0.49, 2.7, -5, 0.162, 2, 0.167, steel)
                B(-4 + j * 0.49, 1.85, -5, 0.43, 0.134, 0.16, gold)
            actor(0, t, 1, 1, 1.27, mood=-1)
            cam((-4.2, 3, 4.83), (3.64, 2.63, 4.51), (0, 1.86, -2.15), l=1.19)
            return
        if n == "stair":
            for j in range(14):
                B(0, j * 0.25 - 2, 4 - j * 0.6, 4, 3, 0.62, "b46341")
            actor(0, t, 0, 4 - 6 * f, pi, y=-0.5 + 2.5 * f, dist=6 * f)
            cam((3, 2, 4), (3, 3, 0), (0, 1, 4 - 6 * f), (0, 3.3, 4 - 6 * f))
            return
        if n in ("enter", "hit", "grin", "wait", "dead", "accept", "listen", "mend"):
            a = ease(d / 0.47) if n == "hit" else 0
            S.voice = 0 if n in ("wait", "enter", "dead") else -1
            actor(
                0,
                t,
                0,
                0,
                mood=1 if n == "grin" else -0.84,
                arms=(-1.2, -1.19),
                tilt=0.27 if n == "mend" else 0,
                lean=-0.31 * a,
                y=-0.97 * a,
            )
            if n == "hit":
                fallchair(t, a)
                burst(M(0, 2.91, 0.7), d, 33)
            if n == "mend":
                chair(M(0.43, 1, 1.3, b=0.47))
                B(0.11, 1.48 + 0.24 * wave, 0.92, 0.73, 0.261, 0.253, steel)
            if n in ("grin", "wait", "dead", "accept"):
                close((0, 3, 0), s)
            else:
                cam(
                    (1.64, 2.21, 5.11),
                    (-1.33, 2.39, 4.72),
                    (0, 2, 0.53),
                    r=0.1 * wave * a,
                )
            return
        S.voice = 1 if n in ("again", "terms", "why", "reject") else -1
        hold = n in ("second", "throw", "second2")
        actor(
            1,
            t,
            mood=-0.72 if hold or n == "again" else 0.45,
            arms=(-2.71, -2.71) if hold else (-1.07, -0.46),
            tilt=0.128 * wave,
        )
        if hold:
            chair(
                M(
                    0.02,
                    3.81,
                    0.22 + (3.7 * f if n == "throw" else 0),
                    s=0.78,
                    r=3 * f if n == "throw" else 0.22,
                    a=0.18 * wave,
                )
            )
        if n in ("window", "deal", "roomtalk", "plan"):
            actor(0, t, -2.36, 0.21, -1.06, mood=-0.61)
        if n in ("again", "why", "strange", "terms", "reject"):
            close((0, 2.66, 0), s)
        else:
            cam((1, 2.45, 6), (-1.74, 2.63, 4.68), (-0.52, 2.19, 0), l=1.33)
    elif n in ("view", "poor", "shelter", "help", "coins"):
        world(village, t)
        for j in range(6):
            actor(
                j % 2,
                t,
                (j % 3 - 1) * 2.18,
                -2.46 * (j // 3),
                sz=0.65 + j % 2 * 0.14,
                mood=-0.84 if n == "poor" else 0.65,
                yaw=0.36 * sin(t + j),
            )
        if n == "coins":
            sack(M(0.27, 2.33, 2.32, s=1.62))
        cam((4, 8 if n == "view" else 2, 9), (-3.5, 3, 6.4), (0, 1.62, 0), l=1.48)
    else:
        third(t, n)


def burger(g):
    for j, c in enumerate(["df781d", "703232", "3db23f", "ffad23", "7d2624", "ff9e36"]):
        box(0, 0.096 * j, 0, 0.74, 0.137, 0.656, c, g)
    for j in range(9):
        B(0.218 * cos(j), 0.56, 0.214 * sin(13 * j), 0.054, 0.025, 0.054, cream, g)


def innset():
    for j in range(-9, 10):
        B(j, -0.119, 0, 0.99, 0.23, 24, "bd6e47" if j % 2 else "ac563a", k=6)
    for s in [-1, 1]:
        for j in range(-3, 4):
            x = j * 2.53
            B(x, 3.5, s * 9, 2.49, 7, 0.56, "74313a")
            B(x, 3.61, s * 8.67, 1.82, 2.35, 0.152, glow)
            B(x, 3.61, s * 8.5, 0.111, 2.35, 0.169, ink)
            B(x, 3.61, s * 8.49, 1.88, 0.14, 0.11, ink)
            B(x, 5.97, s * 8.36, 2.53, 0.28, 0.19, gold)
        for j in range(3):
            g = M(s * 5.94, 0, j * 5 - 5, b=0.09)
            table(g)
            chair(g @ M(0, 1, -1.62))
            burger(g @ M(0.73, 1.39, 0))
            cyl(-0.83, 1.76, 0, 0.45, 0.71, cream, g)
        for j in [-1, 1]:
            B(s * 4.68, 4, j * 7, 0.53, 8, 0.53, ink)
    B(0, 2.5, -6.69, 5, 5, 1.6, "a14129", k=9)
    B(0, 1.8, -5.83, 3.66, 3.6, 0.2, ink)
    for i in range(9):
        box(
            1.88 * cos(i * pi / 8),
            1.71 + 1.88 * sin(i * pi / 8),
            -5.47,
            0.778,
            0.751,
            0.59,
            "e08154",
            a=i * pi / 8,
        )


innset()
for a in [-1, 1]:
    B(9 * a, 4, 0, 0.39, 8.31, 20, "5a2431")
B(0, 8.06, 0, 19, 0.29, 20, "733237")
inn = reset()


def third(t, n):
    s = (-1) ** i
    wave = sin(t * 4)
    if n in (
        "pair",
        "eat",
        "seven",
        "river2",
        "bath",
        "day",
        "snore",
        "bear",
        "friends",
        "night",
        "dream",
        "fire",
        "cook2",
        "stare",
        "love",
        "hand",
        "burn",
        "panic",
        "closeA",
        "closeB",
    ):
        night = t > 382.47
        world(forest, t, night)
        if n == "pair":
            z = -2 + d * 1.82
            for k in range(2):
                actor(
                    k,
                    t,
                    (k - 0.5) * 2.26,
                    z,
                    dist=z,
                    yaw=(2 * k - 1) * 0.39,
                    tilt=k * -0.16,
                )
            cam((-4.07, 2.53, z + 3.45), (1.51, 2.17, z + 5.4), (0, 2, z))
            return
        if n in ("eat", "seven", "cook2"):
            table(M(0, 0, 1))
            for j in range(7 if n != "eat" else 2):
                burger(
                    M((j % 4 - 1.5) * 0.86 + (j // 4) * 0.43, 1.38 + 0.61 * (j // 4), 1)
                )
            actor(
                int(n != "eat"),
                t,
                arms=(-1.17, -1.4),
                tilt=0.21 + 0.14 * sin(9 * t),
                shut=max(0, wave) ** 4,
            )
            cam((2, 2.21, 4.57), (-0.67, 2.38, 3.56), (0, 2, 0.58))
            return
        if n in ("river2", "bath", "day"):
            B(0, 0.16, 2.61, 18, 0.32, 3.4, "34b8da", k=4)
            for j in range(32):
                B(
                    4 * sin(j * 17 + t * 0.71),
                    0.334,
                    2.7 + 1.32 * cos(j),
                    0.54,
                    0.012,
                    0.061,
                    ice,
                )
        if night:
            fire(0, 1.06, t, s=1.03)
            for j in range(9):
                B(
                    0.76 * sin(j * 0.698),
                    0.13,
                    1.06 + 0.76 * cos(j * 0.698),
                    0.44,
                    0.31,
                    0.43,
                    steel,
                    shape="rock",
                )
        if n == "bear":
            g = M(0, 0, 0.18)
            box(0, 1.62, 0, 1.91, 2.8, 1.41, "703220", g)
            box(0, 3.34, 0, 1.96, 1.57, 1.55, "7a3721", g)
            for a in [-1, 1]:
                box(0.79 * a, 4.14, 0, 0.51, 0.48, 0.49, "592737")
                box(0.41 * a, 3.52, 0.81, 0.173, 0.184, 0.125, ink)
                box(0.41 * a, 3.74, 0.81, 0.43, 0.077, 0.14, ink, a=0.33 * a)
            box(0, 3.06, 0.84, 1.16, 0.69, 0.37, "b66936")
            box(0, 3.21, 1.04, 0.47, 0.28, 0.156, ink)
            box(0.028, 2.76, 1.33, 0.325, 1.63, 0.31, "7d3822", a=0.11 * wave)
            close((0, 3.24, 0.86), 1, 3.86)
            return
        x = 0.996 if n == "hand" else 1.39
        if n in ("closeA", "bath", "day", "burn"):
            S.voice = 1
        if n in ("closeB", "panic"):
            S.voice = 0
        actor(
            0,
            t,
            -x,
            0,
            -0.61,
            arms=(-0.32, -1.17 + 0.21 * wave),
            mood=-1 if n in ("day", "snore", "panic", "burn") else 0.89,
            tilt=-0.16 * wave,
            look=1,
            y=0.48 * abs(wave) if n == "panic" else 0,
        )
        actor(
            1,
            t,
            x,
            0,
            0.58,
            arms=(-1.21, -0.29),
            mood=-1 if n in ("bath", "snore", "burn") else 0.91,
            shut=1 if n == "snore" else 0,
            tilt=-0.35 if n == "snore" else -0.13,
            look=-1,
        )
        if n in ("burn", "panic"):
            fire(-1.55, 0.39, t, s=0.91)
        if n == "love":
            for j in range(6):
                heart(
                    -x + sin(j * 2.39),
                    3.6 + (d + j * 0.29) % 1.68,
                    0.86,
                    0.29,
                    0.12 * wave,
                )
        if n in ("closeA", "bath", "snore", "dream"):
            close((x, 2.69, 0.08), -1, 3.13)
        elif n in ("closeB", "love", "day", "friends"):
            close((-x, 3, 0.13), 1, 3.36)
        elif n == "burn":
            cam(
                (0.3, 2.66, 4.41),
                (-0.53, 0.82, 2.21),
                (0.7, 2.45, 0.1),
                (-1.46, 0.72, 0.16),
            )
        else:
            cam((s * 3.7, 2.42, 5.91), (-s * 1.26, 1.65, 5.64), (0, 1.96, 0.29), l=1.43)
    elif n in (
        "reward",
        "bag",
        "escort",
        "axel",
        "flee",
        "catch",
        "offer",
        "free",
        "cat",
        "calc",
        "launch",
        "crash",
        "kingbath",
        "doc",
        "locked",
        "troops",
        "jump",
        "fruit",
        "stable",
        "arrow",
        "ouch",
        "choice",
        "save",
        "whistle",
        "wing",
        "landing",
        "plaza",
        "page",
        "axelread",
        "decree",
        "payroll",
        "chase",
        "inn",
        "new",
        "oven",
        "chef",
        "fireball",
        "dad",
        "join",
        "bench",
        "muscle",
        "no",
        "tease",
        "whyme",
        "kind",
        "smile",
        "nearly",
        "oops",
        "goodbye",
        "refuse",
        "celebrate",
        "village2",
        "mend2",
    ):
        ending(t, n)
    else:
        raise ValueError(n)


def ending(t, n):
    s = (-1) ** i
    wave = sin(4 * t)
    if n in (
        "cat",
        "calc",
        "launch",
        "crash",
        "offer",
        "free",
        "catch",
        "flee",
        "escort",
        "celebrate",
        "fruit",
        "stable",
        "axel",
        "refuse",
        "ouch",
        "arrow",
        "choice",
        "jump",
        "troops",
        "chase",
    ):
        world(road, t)
        if n in ("cat", "calc", "launch", "crash"):
            siege(
                M(0, 0, 0, s=1.27),
                0.16 if n != "launch" else 0.12 + 1.7 * ease(d / 0.49),
            )
            if n == "launch":
                z = -1 - 7 * f
                y = 3 + 4 * sin(u * 2.29)
                actor(0, t, 0, z, pi, y=y, mood=-1, lean=u * 4, arms=(-2, -2))
                cam((6, 2, 3), (4, 6, -4), (0, 3, -1), (0, 6, -8))
            elif n == "crash":
                actor(0, t, 1, -8, pi, y=4.51 - u * 2, mood=-1, roll=1.32)
                burst(M(0.82, 5, -8), d, 47)
                cam((2, 4, -3), (-0.9, 3, -4), (1, 4.38, -8))
            else:
                actor(0, t, 2.38, 0, 1, mood=0.32, arms=(-1.13, -0.87))
                (
                    cam((7, 2, 6), (-3, 4.8, 5), (0, 2, -0.74))
                    if n == "cat"
                    else close((2.38, 3, 0), -1)
                )
        elif n in ("offer", "free", "catch", "flee"):
            if n == "offer":
                S.voice = 1
                actor(1, t, 0, -7.7, arms=(-2.21, -1.29), y=3.55, tilt=0.26)
                S.voice = 1
                B(0, 3.72, -7, 5.36, 0.8, 2.46, "d19a77")
                B(0, 4.32, -5.82, 5.51, 0.18, 0.24, gold)
                cam(
                    (2.7, 2.87, -0.42),
                    (-1.1, 5.27, -3.8),
                    (0, 6.05, -7.7),
                    l=1.85 if t > 491.49 else 1.46,
                )
            else:
                if n == "free":
                    S.voice = 0
                actor(
                    0,
                    t,
                    0,
                    0,
                    tilt=-0.27,
                    mood=1 if n == "free" else -0.66,
                    arms=(-1.24 if n == "free" else -0.3, -0.55),
                )
                if n == "catch":
                    sack(M(1.05, 0.7 + 4 * (1 - ease(d / 0.91)), 0.76, a=0.6 * wave))
                if n == "free":
                    close((0, 3, 0), s)
                else:
                    cam((3.41, 3, 5), (-1.95, 1, 4.29), (0, 1.67, 0.12))
        elif n in ("troops", "celebrate", "chase"):
            for j in range(28):
                guard(
                    M(
                        (j % 7 - 3) * 1.83,
                        0.091 * abs(sin(11 * t + j)),
                        -6 + 2.01 * (j // 7) + (d * 3.39 if n == "chase" else 0),
                        s=0.77,
                    ),
                    11 * t + j,
                )
            if n == "chase":
                actor(
                    2,
                    t,
                    0,
                    1.55 + d * 3.49,
                    dist=d * 3.49,
                    mood=-1,
                    fast=1,
                    arms=(-2, -2),
                )
            if n == "celebrate":
                for j in range(74):
                    B(
                        5 * sin(j * 4.2),
                        (j * 0.42 - t * 2) % 7,
                        3 * cos(j),
                        0.11,
                        0.17,
                        0.046,
                        [ruby, gold, ice][j % 3],
                        r=j + t * 6,
                    )
            z = d * 3.49 if n == "chase" else 0
            cam(
                (4.14 * s, 5.29, z + 8.14),
                (-3.29 * s, 1.86, z + 5.93),
                (0, 1.78, z),
                l=1.53,
            )
        elif n in ("arrow", "choice"):
            z = d * 4 - 3.4
            team(t, M(0, 0, z))
            B(0, 4 + 1.12 * sin(d * 4), z + (d * 6 % 8) - 4, 0.072, 0.096, 1.72, cream)
            cam((3.44, 3.55, z + 1.47), (2.65, 3.97, z - 0.2), (0, 3.53, z), l=1.84)
        elif n in ("fruit", "jump", "stable"):
            z = 2.53 * d - 4
            if n == "fruit":
                table(M(0, 0, 0.68))
                for j in range(51):
                    a = ease(d / 1.2)
                    B(
                        (1.36 + a) * sin(j),
                        1.56 + abs(sin(a * pi)) * 2 * (j % 5) / 5,
                        0.71 + 0.37 * cos(j) + a * 2,
                        0.38,
                        0.38,
                        0.38,
                        [ruby, gold, "6fc021"][j % 3],
                        shape="rock",
                    )
            if n == "stable":
                horse(M(-2.59, 0, 1, b=-0.93), t)
            for k in range(2):
                actor(
                    k,
                    t,
                    (k - 0.5) * 2.01,
                    z,
                    dist=z,
                    fast=1,
                    mood=-0.84,
                    y=(
                        2.24 * sin(pi * u)
                        if n == "fruit"
                        else (2.88 * (1 - f) if n == "jump" else 0)
                    ),
                )
            cam((4, 2, z + 5), (1.81, 1.87, z + 5.62), (0, 2, z))
        else:
            guard(M(0, 0, 0, b=pi if n == "ouch" else 0.19, s=1.13), t * 6)
            if n == "ouch":
                B(
                    0,
                    1.43,
                    1.12 + 3 * (1 - ease(d / 0.67)),
                    0.075,
                    0.089,
                    1.64,
                    cream,
                    r=-0.18,
                )
                burst(M(0, 1.54, 0.68), d - 0.66)
            elif n == "escort":
                actor(1, t, 1.61, 0, mood=-1)
                guard(M(3.2, 0, 0), t)
            else:
                actor(0, t, -2.21, 0.09, -1.06, mood=-0.74)
            if n == "refuse":
                close((0, 2.96, 0), 1)
            else:
                cam(
                    (1.8, 1.94, 6.2),
                    (-1.8, 2.76, 5.62),
                    ((1.36 if n == "escort" else -0.55), 2, 0),
                )
    elif n in ("save", "wing", "whistle", "landing"):
        world(cliff, t)
        y = -8 + sin(t * 3) * 0.55
        g = M(0, y, 10, b=pi)
        bruno(t, g @ M(0, -3.48, -6.31))
        team(
            t, M(0, y - 0.42 + max(0, (0.61 - d) * 5 if n == "save" else 0), 10, b=0.39)
        )
        if n == "whistle":
            S.cam((-4, y + 2.81, 10.37), (-0.33, y + 2.21, 9.42), 1.99)
        else:
            cam((11 * s, y + 4, 17), (6 * s, y + 2.7, 21), (0, y, 10), l=1.63)
    elif n in (
        "kingbath",
        "doc",
        "locked",
        "bag",
        "reward",
        "plaza",
        "page",
        "axelread",
        "decree",
        "dad",
        "payroll",
    ):
        world(room if n in ("kingbath", "doc", "locked") else court, t)
        if n == "kingbath":
            actor(2, t, mood=-1, arms=(-2, -2))
            for j in range(13):
                cyl(
                    0,
                    0.1 + 0.135 * j,
                    0.26,
                    3.1,
                    0.146,
                    steel if j in (1, 11) else "9f4a2a",
                )
            cyl(0, 1.81, 0.26, 3.07, 0.092, ice)
            for j in range(36):
                B(
                    sin(j) * 1.3,
                    1.88 + 0.39 * ((j * 0.93 + t) % 1),
                    0.94 + 0.69 * cos(j),
                    0.27,
                    0.27,
                    0.27,
                    cream,
                    shape="round",
                )
            cam((2, 4.22, 5.9), (0.24, 2.57, 4.46), (0, 2.45, 0))
        elif n in ("reward", "bag"):
            actor(2, t, -1.41, 0, -1.01, arms=(0.14, -1.33))
            actor(
                0,
                t,
                1.26,
                0.11,
                1.07,
                mood=0.98 if t < 458 else -0.94,
                arms=(-1.1, -0.93),
            )
            sack(M(0.3 + 0.16 * wave, 2.04, 0.82))
            if n == "bag":
                close((1.31, 2.93, 0.07), -1, 3.58)
            else:
                cam((-3, 2.6, 5.63), (2.43, 1.84, 4.21), (0, 2.19, 0.24))
        elif n in ("axelread", "payroll"):
            for j in [-1, 0, 1]:
                guard(M(2 * j, 0, -abs(j), b=j * 0.27), wave)
            paper(M(0, 1.8, 0.82, s=0.71, r=-0.19))
            cam((2.14, 1.4, 5.61), (-0.43, 2.83, 3.37), (0, 2.11, 0))
        elif n == "locked":
            actor(1, t, arms=(-1.53, -1.11))
            line((-0.78, 2.09, 0.93), (-0.52, 2.74, 1), 0.034, gold)
            close((0, 2.49, 0), s)
        else:
            actor(1, t, 1.17, 0, 0.41, arms=(-1.48, -0.78), mood=-0.38)
            actor(0, t, -1.15, 0, -0.33, arms=(-0.42, -1.03), mood=-1, tilt=0.21)
            paper(M(0.04, 2.07, 0.94, s=0.79, b=0.2 * wave))
            if n in ("plaza", "decree"):
                for j in range(14):
                    guard(M((j % 7 - 3) * 1.65, 0, -2 - 1.8 * (j // 7), s=0.74), wave)
            if n == "page":
                close((0, 2.34, 0.95), s, 2.18)
            elif n == "dad":
                close((-1.19, 3, 0), 1)
            else:
                cam(
                    (-2.96, 2.31, 6),
                    (1.91, 3.22, 4.69),
                    (0, 2.19, 0.16),
                    l=1.19 if n == "plaza" else 1.67,
                )
    elif n == "village2":
        world(village, t)
        cam((-5, 7, 8), (3, 2, 7), (0, 2, -2))
        for j in range(4):
            actor(j % 2, t, j * 2 - 3, 0, dist=t, sz=0.74)
    else:
        world(inn, t)
        if n in ("oven", "chef", "fireball", "oops", "goodbye"):
            bruno(t, M(0, -0.11, -0.83, s=0.69, b=pi) @ M(0, 0, -2.81))
            fire(0, -4.64, t, s=1.49)
            table(M(0, 0, 0.68))
            for j in range(3):
                burger(M(j - 1, 1.41, 0.67))
            if n in ("fireball", "oops", "goodbye"):
                for j in [-1, 0, 1]:
                    fire(1.21 * j, 1, t, 1.28, 2.4 if n != "goodbye" else 1.08)
                burst(M(0, 2, 0.38), d, 43)
            cam((4, 2.7, 6.17), (-1.68, 1.95, 5.3), (0, 2.01, 0))
            return
        if n in ("inn", "new"):
            for j in range(5):
                guard(M((j - 2) * 1.68, 0, -4, s=0.61), wave)
            table(M(0, 0, -2.4))
            chair(M(-2, 1, -1.26))
            fire(0, -4.88, t)
        x = 0.59 if n == "nearly" else 1.16
        S.voice = (
            1 if n in ("no", "tease", "kind") else 0 if n in ("muscle", "smile") else -1
        )
        actor(
            0,
            t,
            -x,
            0,
            -1.24 if n == "nearly" else -0.48,
            arms=(-2.11, -2.1) if n == "muscle" else (-0.33, -1.07),
            shut=0.99 if n == "nearly" else 0,
            mood=0.91 if n != "join" else -0.5,
            tilt=0.12 * wave,
            look=1,
        )
        actor(
            1,
            t,
            x,
            0,
            1.31 if n == "nearly" else 0.68,
            arms=(-1.24, -0.29),
            mood=0.92,
            yaw=0.34 * sin(t * 9) if n == "no" else 0,
            tilt=-0.15,
            look=-1,
        )
        if n in ("mend2", "join"):
            chair(M(0.12, 1, 1.7, b=0.94))
        if n in ("no", "tease", "whyme", "kind"):
            close((x, 2.71, 0.1), -1)
        elif n in ("smile", "muscle"):
            close((-x, 3, 0.08), 1, 4 if n == "muscle" else 3.31)
        elif n == "nearly":
            cam((0.126, 2.39, 3.31), (-0.24, 3, 2.36), (0, 2.78, 0))
        elif n in ("inn", "new"):
            cam((3, 4.42, 8.33), (-2, 1.76, 6), (0, 2.1, -1), l=1.19)
        else:
            cam((-2.23, 2.11, 5.53), (1.83, 3, 4.91), (0, 2.11, 0.16))
