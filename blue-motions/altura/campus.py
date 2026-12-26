import bpy as b, math, random
from mathutils import Vector

b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 4
s.cycles.use_denoising = False
s.render.resolution_x = 2000
s.render.resolution_y = 1750
s.render.resolution_percentage = 100
s.view_settings.view_transform = "Standard"
s.render.film_transparent = True
s.world = b.data.worlds.new("Cielo")
s.world.color = (0.56, 0.68, 0.99)
random.seed(16)


def mat(c):
    m = b.data.materials.new(c)
    m.diffuse_color = tuple((int(c[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (
        1,
    )
    return m


iv, sky, sea, nav, shadow, gold, roof, red, green, glass = [
    mat(i)
    for i in "ffe8c6 93dcff 309dbf 27305c 6f7690 ffa731 1f4d8a f3483b 56c1a1 367ea5".split()
]


def mesh(p, w, h, d, c, n=0, end=1, rot=0):
    if n:
        b.ops.mesh.primitive_cone_add(
            vertices=n, radius1=w, radius2=end * w, depth=d, location=p
        )
    else:
        b.ops.mesh.primitive_cube_add(size=1, location=p)
        b.context.object.scale = w, h, d
    o = b.context.object
    o.rotation_euler.z = rot
    o.data.materials.append(c)
    return o


def disk(x, y, z, r, h, c, e=1, n=24):
    return mesh((x, y, z), r, r, h, c, n, e)


def spire(x, y, z, h, r):
    disk(x, y, z + h * 0.5, r, h, iv, 1, 12)
    for j in range(3):
        ht = z + h * (0.45 + j * 0.21)
        disk(x, y, ht, r * 1.02, h * 0.14, glass, 1, 12)
        for i in range(12):
            a = math.pi * i / 6
            disk(x + r * math.cos(a), y + r * math.sin(a), ht, r * 0.065, h * 0.24, iv)
    for dh, rad, c in [(0, 1.22, nav), (0.17, 1.24, gold), (0.31, 1.15, iv)]:
        disk(x, y, z + h + dh, r * rad, 0.17, c)
    disk(x, y, z + h + r * 1.2 + 0.36, r * 1.34, r * 2.4, roof, 0.06, 12)
    disk(x, y, z + h + r * 2.97, r * 0.046, r * 1.49, gold)
    mesh((x + r * 0.49, y, z + h + r * 3.36), r, 0.04, r * 0.58, red)


def island(x, y, z, r):
    for dz, rr, h, c, e in [
        (-0.54, 0.18, 0.94, shadow, 4.43),
        (-0.15, 0.8, 0.22, roof, 1.2),
        (-0.05, 0.98, 0.08, iv, 1),
        (0.0, 1, 0.025, gold, 1),
        (0.028, 0.97, 0.05, green, 1),
    ]:
        disk(x, y, z + r * dz, r * rr, r * h, c, e)
    for i in range(13):
        a = i * math.pi * 2 / 13
        disk(
            x + 0.81 * r * math.cos(a),
            y + 0.81 * r * math.sin(a),
            z + r * 0.14,
            0.086 * r,
            0.23 * r,
            green,
            0.12,
            7,
        )


for x, y, z, r in [
    (-12, 1, -4, 5),
    (11, 1, -6, 5),
    (-15, 4, 7, 3),
    (14, 5, 8, 3.4),
    (0, 0, 0, 7.2),
]:
    island(x, y, z, r)
    for i in [-1, 1]:
        spire(x + r * 0.59 * i, y, z, r * 0.56, r * 0.103)
    spire(x, y, z, r * 1.27, r * 0.175)
    if x == 0:
        mesh((0, -1, 2.3), 7, 3, 4.4, iv)
        for level in [1.6, 3.3]:
            mesh((0, -2.57, level), 7, 0.15, 1.19, glass)
            for j in range(-8, 9):
                mesh((j * 0.413, -2.7, level), 0.09, 0.2, 1.46, iv)
            mesh((0, -2.7, level - 0.76), 7.26, 0.4, 0.16, gold)
        mesh((0, -1, 4.58), 7.75, 3.63, 0.32, nav)
        for i in [-1, 1]:
            mesh((i * 2.6, -2.88, 3.14), 0.75, 0.11, 2.67, red)
            mesh(
                (i * 2.6, -2.98, 3.46), 0.43, 0.06, 0.43, gold
            ).rotation_euler.y = 0.785
        for r, y, c in [(1.25, -1.39, nav), (1.13, -1.52, gold), (0.98, -1.65, iv)]:
            disk(0, y, 7.55, r, 0.16, c).rotation_euler.x = 1.57
        for a in [0.7, -1.1]:
            mesh(
                (0.31 * math.sin(a), -1.8, 7.55 + 0.31 * math.cos(a)),
                0.083,
                0.07,
                0.68,
                nav,
            ).rotation_euler.y = a
b.ops.object.light_add(type="SUN", location=(6, -9, 12))
o = b.context.object
o.data.energy = 3.5
o.rotation_euler = Vector((-6, 9, -12)).to_track_quat("-Z", "Y").to_euler()
b.ops.object.camera_add(location=(4, -54, 10))
o = b.context.object
o.rotation_euler = (Vector((0, 0, 2)) - o.location).to_track_quat("-Z", "Y").to_euler()
o.data.type = "ORTHO"
o.data.ortho_scale = 38
s.camera = o
s.render.filepath = "/tmp/campus.png"
b.ops.render.render(write_still=True)
