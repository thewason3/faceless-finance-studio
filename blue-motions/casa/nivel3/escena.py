"""El umbral. Estudio de personaje y luz, en metros de escena."""

import bpy as b, math, sys, random
from math import sin, cos, pi, sqrt
from mathutils import Vector as V
from pathlib import Path

root = Path(__file__).resolve().parent
test = "preview" in sys.argv
b.ops.wm.read_factory_settings(use_empty=True)
sc = b.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 5 if test else 22
sc.cycles.max_bounces = 5
sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = (396, 704) if test else (1080, 1920)
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.world = b.data.worlds.new("Cielo")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.23, 0.36, 0.66, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.4
random.seed(13)


def mat(name, col, r=0.5, metal=0, grain=0, emit=0):
    m = b.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    color = [(v / 255) ** 2.2 for v in bytes.fromhex(col)] + [1]
    p.inputs["Base Color"].default_value = color
    p.inputs["Roughness"].default_value = r
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = color
        p.inputs["Emission Strength"].default_value = emit
    if grain:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = grain
        n.inputs["Detail"].default_value = 2
        h = nt.nodes.new("ShaderNodeBump")
        h.inputs["Strength"].default_value = 0.24
        h.inputs["Distance"].default_value = 0.004
        nt.links.new(n.outputs["Fac"], h.inputs["Height"])
        nt.links.new(h.outputs[0], p.inputs["Normal"])
    return m


skin = mat("Piel", "c97448", 0.52, grain=175)
skin.node_tree.nodes["Principled BSDF"].inputs[
    "Subsurface Weight"
].default_value = 0.055
skin.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.073
rose = mat("Pómulo", "af5037")
lip = mat("Labio", "913e32")
mouth = mat("Boca", "351419")
black = mat("Pupila", "110b13", 0.23)
hair = mat("Cabello", "271319", 0.41)
tuft = mat("Mechón", "401f1b")
white = mat("Marfil", "fff4dc", 0.28)
honey = mat("Iris", "74351b", 0.27)
spark = mat("Destello", "fffaee", 0.16, emit=2.6)
navy = mat("Sarga azul", "1d3053", 0.68, grain=188)
fold = mat("Ribete", "355076", 0.62, grain=154)
leather = mat("Cuero", "111622", 0.37, grain=91)
gold = mat("Latón", "eda749", 0.27, 0.76)
brass = mat("Relieve", "a65c1d", 0.33, 0.69)
trim = mat("Hilo", "9a9ca7", 0.53, 0.28)
wood = mat("Caoba", "8b3819", 0.38, grain=44)
wood2 = mat("Barniz", "b35b2a", 0.32, grain=52)
teal = mat("Estuco", "10505a", 0.8, grain=76)


def put(o, m, parent=None, rot=(0, 0, 0)):
    if m:
        o.data.materials.append(m)
    o.parent = parent
    o.rotation_euler = rot
    return o


def group(name, pos=(0, 0, 0), rot=(0, 0, 0), p=None):
    o = b.data.objects.new(name, None)
    sc.collection.objects.link(o)
    o.location = pos
    o.empty_display_size = 0.09
    return put(o, None, p, rot)


def obj(name, verts, faces, m, p=None, sub=0):
    d = b.data.meshes.new(name)
    d.from_pydata(verts, [], faces)
    d.update()
    o = b.data.objects.new(name, d)
    sc.collection.objects.link(o)
    put(o, m, p)
    for f in d.polygons:
        f.use_smooth = True
    if sub:
        mod = o.modifiers.new("Suavizado", "SUBSURF")
        mod.levels = mod.render_levels = sub
    return o


def ell(pos, r, m, p=None, rot=(0, 0, 0)):
    b.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=pos)
    o = b.context.object
    o.scale = r
    for f in o.data.polygons:
        f.use_smooth = True
    return put(o, m, p, rot)


def box(pos, d, m, p=None, e=0.015, rot=(0, 0, 0)):
    b.ops.mesh.primitive_cube_add(size=1, location=pos)
    o = b.context.object
    for v in o.data.vertices:
        for j in range(3):
            v.co[j] *= d[j]
    if e:
        mod = o.modifiers.new("Canto", "BEVEL")
        mod.width = e
        mod.segments = 4
        mod.harden_normals = True
        o.modifiers.new("Normal", "WEIGHTED_NORMAL")
    return put(o, m, p, rot)


def tube(pts, r, m, p=None, radii=None):
    d = b.data.curves.new("Trazo", "CURVE")
    d.dimensions = "3D"
    d.bevel_depth = r
    d.bevel_resolution = 4
    d.use_fill_caps = True
    d.resolution_u = 10
    s = d.splines.new("BEZIER")
    s.bezier_points.add(len(pts) - 1)
    for i, (v, c) in enumerate(zip(s.bezier_points, pts)):
        v.co = c
        v.handle_left_type = v.handle_right_type = "AUTO"
        if radii:
            v.radius = radii[i]
    o = b.data.objects.new("Detalle", d)
    sc.collection.objects.link(o)
    return put(o, m, p)


def loft(name, rows, m, p=None, power=0.83, sub=2):
    n = 48
    pts = []
    fs = []

    def sp(v):
        return math.copysign(abs(v) ** power, v)

    for i, row in enumerate(rows):
        z, rx, ry, y, x = (*row, 0, 0)[:5]
        for j in range(n):
            a = j * 2 * pi / n
            pts.append((x + rx * sp(cos(a)), y + ry * sp(sin(a)), z))
            if i:
                k = (i - 1) * n + j
                l = (i - 1) * n + (j + 1) % n
                fs.append((k, l, l + n, k + n))
    fs.extend([list(reversed(range(n))), list(range(len(pts) - n, len(pts)))])
    return obj(name, pts, fs, m, p, sub)


def plate(outline, y, m, p, d=0.024):
    v = [(x, y + dy, z) for dy in (0, d) for x, z in outline]
    n = len(outline)
    f = [list(range(n)), list(reversed(range(n, 2 * n)))] + [
        (j, j + n, (j + 1) % n + n, (j + 1) % n) for j in range(n)
    ]
    o = obj("Insignia", v, f, m, p)
    for poly in o.data.polygons:
        poly.use_smooth = False
    mod = o.modifiers.new("Borde", "BEVEL")
    mod.width = 0.008
    mod.segments = 3
    return o


def badge(pos, size, p):
    g = group("Placa", pos, p=p)
    g.scale = (size,) * 3
    for y, rad, m in [(0, 1, gold), (-0.012, 0.82, brass)]:
        plate(
            [
                (x * rad, z * rad)
                for x, z in [
                    (0, 0.15),
                    (-0.066, 0.118),
                    (-0.129, 0.122),
                    (-0.119, -0.016),
                    (-0.088, -0.096),
                    (0, -0.161),
                    (0.088, -0.096),
                    (0.119, -0.016),
                    (0.129, 0.122),
                    (0.066, 0.118),
                ]
            ],
            y,
            m,
            g,
        )
    plate(
        [
            (
                (0.09 if i % 2 == 0 else 0.042) * sin(i * pi / 5),
                (0.09 if i % 2 == 0 else 0.042) * cos(i * pi / 5),
            )
            for i in range(10)
        ],
        -0.028,
        gold,
        g,
    )
    ell((0, -0.04, 0), (0.023, 0.01, 0.023), gold, g)


body = group("Agente | eje del torso", (-0.055, 0, 0), (0.106, -0.058, -0.044))
head = group(
    "Cabeza | mirada al suelo", (-0.034, -0.158, 3.745), (0.351, -0.125, -0.188), body
)
loft(
    "Cuello",
    [(2.63, 0.29, 0.26), (2.98, 0.235, 0.238), (3.46, 0.236, 0.23)],
    skin,
    body,
)
loft(
    "Rostro",
    [
        (-0.68, 0.12, 0.15, -0.166),
        (-0.65, 0.268, 0.253, -0.126),
        (-0.535, 0.405, 0.327, -0.074),
        (-0.34, 0.49, 0.407, -0.022),
        (-0.165, 0.546, 0.457),
        (0.034, 0.545, 0.459),
        (0.16, 0.556, 0.468),
        (0.46, 0.546, 0.474, 0.026),
        (0.66, 0.379, 0.352, 0.023),
        (0.718, 0.14, 0.14),
    ],
    skin,
    head,
    0.78,
)
for j in [-1, 1]:
    ell(
        (j * 0.542, 0.005, -0.092),
        (0.127, 0.108, 0.202),
        skin,
        head,
        (0.03, j * 0.21, 0),
    )
    ell((j * 0.572, -0.083, -0.091), (0.065, 0.028, 0.121), rose, head)
    ell((j * 0.559, -0.108, -0.135), (0.046, 0.026, 0.063), skin, head)
    ell((j * 0.504, -0.045, 0.223), (0.079, 0.273, 0.25), hair, head)
    # Ojos con párpado y línea de pestañas
    e = group("Ojo", (0.224 * j, -0.423, 0.014), (0, 0, j * 0.238), head)
    ell((0, 0.009, 0), (0.194, 0.082, 0.157), rose, e)
    ell((0, -0.005, 0.002), (0.18, 0.083, 0.143), white, e)
    for y, rx, rz, m in [
        (-0.082, 0.089, 0.1, hair),
        (-0.088, 0.077, 0.089, honey),
        (-0.096, 0.052, 0.074, black),
    ]:
        ell((-0.022, y + 0.009, -0.031), (rx, 0.019, rz), m, e)
    ell((-0.048, -0.109, 0.011), (0.021, 0.009, 0.023), spark, e)
    ell((0.005, -0.108, -0.061), (0.008, 0.006, 0.009), spark, e)
    tube(
        [
            (-0.181, -0.023, 0),
            (-0.105, -0.057, 0.103),
            (0, -0.046, 0.145),
            (0.113, -0.046, 0.109),
            (0.18, -0.016, 0.012),
        ],
        0.018,
        hair,
        e,
        [0.2, 0.78, 0.72, 0.68, 0.11],
    )
    tube(
        [
            (j * x, y, z)
            for x, y, z in [
                (0.061, -0.478, 0.283),
                (0.152, -0.493, 0.256),
                (0.307, -0.452, 0.212),
                (0.44, -0.36, 0.118),
            ]
        ],
        0.046,
        hair,
        head,
        [0.55, 1.16, 0.95, 0.13],
    )
    tube(
        [
            (j * 0.008, -0.553, -0.194),
            (j * 0.104, -0.535, -0.212),
            (j * 0.211, -0.478, -0.245),
            (j * 0.265, -0.46, -0.285),
        ],
        0.063,
        hair,
        head,
        [0.6, 0.974, 0.64, 0.028],
    )
loft(
    "Nariz",
    [
        (-0.188, 0.049, 0.049, -0.48),
        (-0.155, 0.119, 0.088, -0.493),
        (-0.103, 0.112, 0.117, -0.518),
        (-0.028, 0.079, 0.079, -0.474),
        (0.145, 0.055, 0.038, -0.441),
    ],
    skin,
    head,
    0.93,
)
for j in [-1, 1]:
    ell((j * 0.075, -0.563, -0.153), (0.029, 0.018, 0.014), lip, head)
ell((0.37, -0.412, -0.174), (0.019, 0.015, 0.02), hair, head)
tube(
    [
        (-0.168, -0.429, -0.371),
        (-0.052, -0.462, -0.348),
        (0.047, -0.461, -0.337),
        (0.162, -0.433, -0.355),
    ],
    0.051,
    lip,
    head,
    [0.12, 1, 0.96, 0.1],
)
tube(
    [
        (-0.155, -0.44, -0.369),
        (-0.047, -0.491, -0.343),
        (0.053, -0.49, -0.334),
        (0.153, -0.444, -0.354),
    ],
    0.033,
    mouth,
    head,
    [0.11, 1, 0.95, 0.06],
)
tube(
    [(-0.111, -0.49, -0.337), (-0.007, -0.513, -0.322), (0.1, -0.482, -0.324)],
    0.011,
    white,
    head,
    [0.1, 1, 0.08],
)
for j in range(6):
    x = -0.408 + j * 0.154
    ell(
        (x, -0.371 + 0.43 * x * x, 0.432 + 0.042 * sin(4 * j)),
        (0.152, 0.111, 0.147),
        hair,
        head,
        (0, -0.54, 0),
    )
hat = group("Gorra", (0, 0, 0.421), (-0.06, 0, 0), head)
loft(
    "Gorra de plato",
    [
        (0, 0.58, 0.526),
        (0.11, 0.607, 0.546),
        (0.17, 0.62, 0.56),
        (0.246, 0.715, 0.655),
        (0.368, 0.727, 0.658),
        (0.418, 0.633, 0.602),
        (0.46, 0.446, 0.414),
        (0.467, 0.07, 0.07),
    ],
    navy,
    hat,
)
loft(
    "Banda",
    [
        (0.008, 0.595, 0.535),
        (0.023, 0.604, 0.543),
        (0.151, 0.626, 0.57),
        (0.16, 0.62, 0.568),
    ],
    leather,
    hat,
)
ell((0, -0.45, 0.025), (0.6, 0.387, 0.058), leather, hat, (0.104, 0, 0))
tube(
    [
        (0.604 * sin(v), -0.553 * cos(v) - 0.012, 0.074)
        for v in [i * 0.15 for i in range(-9, 10)]
    ],
    0.013,
    gold,
    hat,
)
badge((0, -0.675, 0.267), 0.966, hat)
for j in [-1, 1]:
    ell((j * 0.565, -0.282, 0.085), (0.045, 0.038, 0.046), gold, hat)
loft(
    "Uniforme",
    [
        (1.19, 0.49, 0.319),
        (1.46, 0.499, 0.332),
        (1.56, 0.544, 0.365),
        (1.607, 0.507, 0.328),
        (1.705, 0.531, 0.338),
        (2.126, 0.588, 0.365),
        (2.38, 0.683, 0.411),
        (2.66, 0.766, 0.373),
        (2.748, 0.696, 0.329),
        (2.857, 0.462, 0.266),
        (2.91, 0.29, 0.219),
    ],
    navy,
    body,
    0.76,
)
loft(
    "Pantalón",
    [(0.87, 0.479, 0.29), (1.24, 0.557, 0.338), (1.48, 0.516, 0.344)],
    navy,
    body,
)
for j in [-1, 1]:
    loft(
        "Pierna",
        [
            (-0.03, 0.228, 0.225, -0.07, 0.342 * j),
            (0.31, 0.211, 0.244, -0.091, 0.31 * j),
            (0.79, 0.263, 0.311, -0.023, 0.288 * j),
            (1.15, 0.282, 0.321, 0, 0.265 * j),
            (1.33, 0.239, 0.285, 0, 0.267 * j),
        ],
        navy,
        body,
        0.81,
    )
loft(
    "Cinturón",
    [
        (1.327, 0.539, 0.36),
        (1.345, 0.558, 0.37),
        (1.504, 0.551, 0.36),
        (1.51, 0.53, 0.355),
    ],
    leather,
    body,
    0.76,
)
box((0, -0.392, 1.424), (0.268, 0.064, 0.161), gold, body, 0.023)
box((0, -0.43, 1.424), (0.181, 0.013, 0.089), leather, body)
for j in [-1, 1]:
    box(
        (j * 0.414, -0.288, 1.39),
        (0.244, 0.165, 0.302),
        leather,
        body,
        0.039,
        (0, 0, j * 0.47),
    )
    plate(
        [(j * 0.029, 2.679), (j * 0.242, 2.48), (j * 0.351, 2.768), (j * 0.23, 2.871)],
        -0.395,
        fold,
        body,
        0.097,
    )
    sleeve = group("Manga", (0.68 * j, 0, 2.682), (-0.18, -0.24 * j, 0), body)
    loft(
        "Sarga",
        [
            (-0.667, 0.237, 0.253),
            (-0.578, 0.236, 0.257),
            (-0.181, 0.249, 0.263),
            (0.011, 0.197, 0.24),
            (0.081, 0.083, 0.131),
        ],
        navy,
        sleeve,
        0.92,
    )
    loft(
        "Dobladillo",
        [
            (-0.69, 0.241, 0.26),
            (-0.67, 0.249, 0.269),
            (-0.627, 0.246, 0.269),
            (-0.613, 0.241, 0.262),
        ],
        fold,
        sleeve,
    )
    box(
        (j * 0.454, -0.062, 2.862),
        (0.472, 0.176, 0.059),
        navy,
        body,
        0.026,
        (0, j * 0.21, 0),
    )
    ell((j * 0.335, -0.063, 2.928), (0.047, 0.047, 0.018), gold, body)
    pocket = group("Bolsillo", (j * 0.327, -0.368, 2.138), (0, 0, j * 0.24), body)
    box((0, 0, 0), (0.371, 0.065, 0.31), navy, pocket, 0.027)
    box((0, -0.034, 0.122), (0.38, 0.041, 0.112), fold, pocket, 0.018)
    tube(
        [
            (-0.156, -0.036, 0.07),
            (-0.15, -0.036, -0.127),
            (0.152, -0.036, -0.128),
            (0.156, -0.036, 0.07),
        ],
        0.0036,
        fold,
        pocket,
    )
    ell((0, -0.062, 0.121), (0.026, 0.013, 0.026), leather, pocket)
tube(
    [(0, -0.358, 1.55), (0, -0.388, 2.07), (0, -0.414, 2.457), (0, -0.37, 2.695)],
    0.016,
    fold,
    body,
)
for i in range(5):
    ell(
        (0, -0.381 - 0.042 * sin(i * 0.74), 1.651 + 0.239 * i),
        (0.033, 0.018, 0.033),
        leather,
        body,
    )
badge((0.318, -0.429, 2.511), 1.01, body)
radio = group("Radio", (-0.423, -0.406, 2.546), (-0.145, -0.247, -0.24), body)
box((0, 0, 0), (0.24, 0.138, 0.302), leather, radio, 0.041)
for i in range(6):
    box((0, -0.071, 0.073 - i * 0.025), (0.164, 0.012, 0.011), fold, radio, 0.004)
ell((0.073, -0.071, 0.119), (0.012, 0.011, 0.011), spark, radio)
tube(
    [
        (
            -0.43 - 0.087 * sin(i * 0.097) + 0.019 * sin(i * 1.05),
            -0.444 + 0.019 * cos(i * 1.05),
            2.411 - i * 0.013,
        )
        for i in range(78)
    ],
    0.013,
    leather,
    body,
)
# Brazo izquierdo relajado y derecho flexionado hacia la cerradura
loft(
    "Brazo libre",
    [
        (1.023, 0.112, 0.119, -0.406, -0.997),
        (1.24, 0.134, 0.139, -0.36, -0.983),
        (1.684, 0.193, 0.182, -0.198, -0.948),
        (1.886, 0.169, 0.167, -0.136, -0.909),
        (2.169, 0.201, 0.19, -0.11, -0.806),
    ],
    skin,
    body,
    1,
)
ell((-0.998, -0.444, 0.903), (0.149, 0.111, 0.233), skin, body)
for i in range(4):
    x = -1.108 + i * 0.069
    tube(
        [
            (x, -0.459, 0.839),
            (x, -0.51, 0.701),
            (x + 0.025, -0.56, 0.642 + 0.022 * abs(i - 1)),
        ],
        0.038,
        skin,
        body,
        [1.1, 1, 0.68],
    )
ell((-0.862, -0.526, 0.883), (0.069, 0.077, 0.134), skin, body)
# Pomo y dedos definidos en el mismo espacio de coordenadas
grip = group("Agarre", (0.742, -0.93, 1.78))
tube(
    [
        (0.779, -0.037, 2.238),
        (0.861, -0.117, 1.897),
        (0.808, -0.472, 1.766),
        (0.696, -0.892, 1.788),
    ],
    0.185,
    skin,
    None,
    [1.02, 0.98, 0.95, 0.64],
)
ell((-0.065, 0.01, 0), (0.148, 0.16, 0.208), skin, grip)
ell((0.159, -0.093, 0), (0.183, 0.166, 0.164), gold, grip)
tube([(0.081, -0.088, 0), (0.466, -0.088, 0)], 0.068, brass, grip)
ell((0.441, -0.088, 0), (0.038, 0.194, 0.196), gold, grip)
for i in range(4):
    z = 0.09 - i * 0.067
    radius = 0.177 - 0.013 * abs(i - 1)
    pts = [
        (-0.137, -0.052, z),
        (-0.105, -0.168, z - 0.008),
        (-0.031, -0.237, z - 0.016),
        (0.063 - 0.014 * abs(i - 1), -0.098 - radius, z - 0.006),
    ]
    tube(pts, 0.039, skin, grip, [1.24, 1.14, 1, 0.94])
    ell(pts[-1], (0.037, 0.039, 0.036), skin, grip)
tube(
    [
        (-0.113, 0.015, 0.096),
        (-0.057, -0.08, 0.183),
        (0.052, -0.166, 0.164),
        (0.153, -0.197, 0.121),
    ],
    0.054,
    skin,
    grip,
    [1.51, 1.22, 1, 0.95],
)
ell((0.153, -0.197, 0.121), (0.05, 0.052, 0.052), skin, grip)
door = group("Puerta", (1.14, -0.646, 0), (0, 0, 0.42))
box((0.119, -0.15, 2.45), (0.26, 1.84, 5.42), wood, door, 0.027)
for z in [1.02, 3.51]:
    box((-0.032, -0.51, z), (0.082, 0.94, 1.86), wood2, door, 0.031)
    box((-0.066, -0.51, z), (0.029, 0.812, 1.695), wood, door, 0.023)
box((-0.055, -0.36, 1.739), (0.054, 0.426, 0.638), brass, door, 0.026)
for z in [1.502, 1.989]:
    ell((-0.086, -0.36, z), (0.019, 0.026, 0.026), gold, door)
box((-2.251, 0.29, 2.6), (2.19, 0.39, 6.2), teal)
box((-1.125, 0.026, 2.56), (0.201, 0.287, 5.69), wood2)
box((-1.226, -0.094, 2.56), (0.111, 0.131, 5.69), wood)
box((0, 0, -0.1), (24, 22, 0.15), wood2)
# Exterior desenfocado
sky = mat("Cielo melocotón", "ffd39d", 0.8, emit=1.6)
leaves = mat("Jardín", "467950")
mint = mat("Hojas", "9bb049")
box((0, 10, 4), (34, 0.12, 24), sky)
for i in range(35):
    x = random.uniform(-8, 8)
    ell(
        (x, random.uniform(4, 8), random.uniform(0.3, 2.36)),
        (0.91, 0.81, 0.78),
        leaves if i % 2 else mint,
    )
for i in range(36):
    box((i * 0.34 - 6, 3, 0.837), (0.266, 0.082, 1.71), white)
box((0, 3.092, 1.32), (14, 0.16, 0.11), white)
for x in [-3.9, 1.14]:
    tube(
        [(x + 0.43, 5, 0), (x, 5, 3.21), (x + 0.31, 5, 5.81)],
        0.14,
        wood,
        None,
        [1.31, 0.976, 0.635],
    )
    for j in range(18):
        a = j * 2.4
        d = random.uniform(1.6, 3.14)
        tube(
            [
                (x + 0.31, 5, 5.76),
                (x + 0.31 + d * 0.51 * cos(a), 5 + 0.51 * d * sin(a), 6.32),
                (x + 0.31 + d * cos(a), 5 + d * sin(a), random.uniform(2.6, 5.98)),
            ],
            0.185,
            leaves if j % 2 else mint,
            None,
            [0.169, 1, 0.02],
        )
# Hombro del dueño en primer término
mostaza = mat("Punto mostaza", "bd771a", 0.79, grain=135)
ell((-1.11, -3.24, 0.996), (0.59, 0.491, 0.479), mostaza)
for j in range(105):
    x = random.uniform(-1.46, 1.4)
    ell((x, random.uniform(-0.22, 2.48), random.uniform(1, 5)), (0.005,) * 3, spark)


def light(name, pos, target, w, color, size):
    d = b.data.lights.new(name, "AREA")
    d.energy = w
    d.color = color
    d.shape = "DISK"
    d.size = size
    o = b.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (V(target) - V(pos)).to_track_quat("-Z", "Y").to_euler()


light("Ventana", (-3, -3, 5), (0, 0, 3), 268, (1, 0.666, 0.403), 2.05)
light("Rebote", (1, -4, 2.5), (0, 0, 2.82), 85, (0.48, 0.63, 1), 2.6)
light("Sol", (1.58, 1.6, 4.58), (0, 0, 3.23), 2160, (1, 0.48, 0.111), 1.08)
light("Canto", (-2.52, 1.91, 4), (0, 0, 2), 490, (0.54, 0.71, 1), 1.41)
b.ops.object.camera_add(location=(-1.39, -6.86, 2.12))
cam = sc.camera = b.context.object
cam.rotation_euler = (
    (V((0.021, -0.24, 2.645)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
cam.data.lens = 49
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = 6.17
cam.data.dof.aperture_fstop = 0.41
sc.render.filepath = "/tmp/boceto.png" if test else str(root / "umbral.png")
if not test:
    sc.render.filepath = "//umbral.png"
    b.ops.wm.save_as_mainfile(filepath=str(root / "umbral.blend"), compress=True)
b.ops.render.render(write_still=True)
