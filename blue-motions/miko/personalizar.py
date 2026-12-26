"""Adaptación de vestuario sobre el GLB original de Miko Studio 3.1."""

import io, struct, json, zipfile, sys, base64
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import distance_transform_edt
from math import sin, cos, pi

zipfile_in = zipfile.ZipFile(sys.argv[1])


def source(path):
    return zipfile_in.read("miko-anatomical-3d-studio/" + path)


original = source("assets/miko_real.glb")
size = struct.unpack_from("<I", original, 12)[0]
g = json.loads(original[20 : 20 + size])
data = bytearray(original[28 + size :])


def read(i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    return (
        np.frombuffer(
            data,
            {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}[a["componentType"]],
            a["count"]
            * {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]],
            v.get("byteOffset", 0) + a.get("byteOffset", 0),
        )
        .reshape(a["count"], -1)
        .copy()
    )


def append(b):
    data.extend(bytes(-len(data) % 4))
    g["bufferViews"].append(dict(buffer=0, byteOffset=len(data), byteLength=len(b)))
    data.extend(b)
    return len(g["bufferViews"]) - 1


def accessor(a, t="VEC3", kind=5126):
    a = np.asarray(a, dtype="<f4" if kind == 5126 else "<u2")
    v = dict(bufferView=append(a.tobytes()), type=t, count=len(a), componentType=kind)
    if t == "VEC3":
        v.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    g["accessors"].append(v)
    return len(g["accessors"]) - 1


def rgb(c):
    return np.array(list(bytes.fromhex(c)))


def unit(a):
    return a / np.maximum(1e-10, np.linalg.norm(a, axis=-1, keepdims=True))


def costume():
    # Rasterización UV según la posición de reposo del cuerpo.
    N = 2048
    coords = np.zeros((N, N, 3), np.float32)
    hit = np.zeros((N, N), bool)
    uv = read(2) * N - 0.5
    p = read(0)
    for ids in read(g["meshes"][0]["primitives"][0]["indices"]).reshape(-1, 3):
        u, v, w = uv[ids]
        a, b = u - w, v - w
        det = a[0] * b[1] - a[1] * b[0]
        if abs(det) < 1e-7:
            continue
        l, d = np.maximum(0, np.floor(uv[ids].min(0)).astype(int))
        r, h = np.minimum(N, np.ceil(uv[ids].max(0)).astype(int) + 1)
        x = np.arange(l, r)[None, :] - w[0]
        y = np.arange(d, h)[:, None] - w[1]
        A = (x * b[1] - y * b[0]) / det
        B = (y * a[0] - x * a[1]) / det
        mask = (A >= -0.001) & (B >= -0.001) & (A + B <= 1.001)
        coords[d:h, l:r][mask] = (
            A[mask, None] * p[ids[0]]
            + B[mask, None] * p[ids[1]]
            + (1 - A[mask, None] - B[mask, None]) * p[ids[2]]
        )
        hit[d:h, l:r] |= mask
    ix = distance_transform_edt(~hit, return_distances=False, return_indices=True)
    x, y, z = coords[tuple(ix)].transpose(2, 0, 1)
    col = np.zeros((N, N, 3), np.uint8)

    def fill(mask, c):
        col[mask] = rgb(c)

    u = abs(x)
    arm = (u > 0.203) & (y > 0.91)
    sleeve = u * 0.71 - y * 0.704 + 0.83
    cloth = (y > 0.91) & (y < 1.435) & (~arm | (sleeve < 0.15))
    fill(y > -1, "ebe6f6")
    fill(cloth, "114ae6")
    fill(cloth & (u > 0.172), "0a2a87")
    fill(cloth & (y > 1.366 - 0.44 * u), "1e68ff")
    fill(cloth & (abs(y - 1.371 + 0.44 * u) < 0.009), "63baff")
    fill(cloth & (abs(y - 1.36 + 0.44 * u) < 0.004), "ffffff")
    fill(cloth & (y > 1.389 - 0.12 * u) & (u < 0.098), "ffbf19")
    fill(arm & (abs(sleeve - 0.128) < 0.023), "081d50")
    fill(arm & (abs(sleeve - 0.121) < 0.006), "ffca22")
    front = cloth & (z > 0.017) & (u < 0.175)
    fill(front & (u < 0.009), "111c48")
    fill(front & (u < 0.0027), "e4f6ff")
    fill(front & (y > 1.30) & (u < 0.097), "0b2760")
    fill(front & (y > 1.37 + 0.47 * u) & (u < 0.095), "102752")
    fill(
        front
        & (abs(u - 0.045 - 0.038 * (1.31 - y)) < 0.006)
        & (y > 1.172)
        & (y < 1.335),
        "12214a",
    )
    fill(
        front
        & (abs(u - 0.045 - 0.038 * (1.31 - y)) < 0.0035)
        & (y > 1.192)
        & (y < 1.335),
        "fcf9ee",
    )
    fill(front & (u < 0.008) & (y > 1.268) & (y < 1.294), "ffbc19")
    fill(
        front & (abs(y - 1.042 - 0.56 * u) < 0.009) & (u > 0.058) & (u < 0.136),
        "0d2866",
    )
    fill((y < 0.995), "141f43")
    fill((y > 0.958) & (y < 1.02) & (u < 0.207), "091839")
    fill((abs(y - 1.012) < 0.005) & (u < 0.207), "ffc11b")
    fill((y < 0.955) & (y > 0.115) & (u > 0.127 + (0.73 - y) * 0.13), "234fbb")
    fill(
        (y < 0.955) & (y > 0.115) & (abs(u - 0.127 - (0.73 - y) * 0.13) < 0.004),
        "4ebfff",
    )
    fill((y < 0.235), "122047")
    fill(abs(y - 0.222) < 0.006, "ffb71b")
    f = (u - 0.33) * 0.504 - (y - 1.167) * 0.516 + (z - 0.02) * 0.674
    cuff = arm & (f > 0.143) & (f < 0.228)
    fill(cuff, "11204a")
    fill(cuff & (f > 0.206), "1477ff")
    fill(cuff & (abs(f - 0.159) < 0.005), "ffbf19")

    def crest(dx, dy, m):
        for i in range(3):
            fill(
                m
                & (abs(dy - 0.16 * dx - 0.44 + i * 0.34) < 0.118)
                & (dx > -0.83 + i * 0.23)
                & (dx < 0.88),
                "ffffff",
            )
        fill(
            m & (abs(dx - 0.67 * dy - 0.035) < 0.173) & (dy < 0.4) & (dy > -0.87),
            "fffaff",
        )

    crest((x - 0.092) / 0.047, (y - 1.218) / 0.047, front)
    crest(-x / 0.109, (y - 1.139) / 0.109, cloth & (z < -0.012))
    out = io.BytesIO()
    Image.fromarray(col).save(out, "PNG")
    g["images"][0]["bufferView"] = append(out.getvalue())
    for mi in [3, 4]:
        ob = g["meshes"][mi]["primitives"][0]["attributes"]
        old = read(ob["COLOR_0"]).copy()
        c = old.copy()
        for orig, dest in [
            ("f8f6ee", "f8faff"),
            ("c8c8da", "135bee"),
            ("453b50", "142357"),
            ("c88a32", "ffb613"),
            ("423b50", "1754f5"),
            ("282537", "101836"),
        ]:
            c[
                np.linalg.norm(old[:, :3] - (rgb(orig) / 255) ** 2.2, axis=1) < 0.012,
                :3,
            ] = (rgb(dest) / 255) ** 2.2
        ob["COLOR_0"] = accessor(c, "VEC" + str(c.shape[1]))


def part(name, grids, bone):
    verts = []
    tris = []
    colors = []
    for grid, color in grids:
        grid = np.array(grid)
        r, n, _ = grid.shape
        off = len(verts)
        verts.extend(grid.reshape(-1, 3))
        colors.extend([(rgb(color) / 255) ** 2.2] * (n * r))
        for j in range(r - 1):
            for i in range(n):
                a = off + j * n + i
                b = off + j * n + (i + 1) % n
                tris.extend([[a, b, a + n], [b, b + n, a + n]])
    v = np.array(verts)
    tr = np.array(tris)
    if bone == "head":
        yy, zz = v[:, 1] - 1.65, v[:, 2] - 0.025
        v[:, 1] = 1.65 + yy * cos(0.255) + zz * sin(0.255)
        v[:, 2] = 0.025 + zz * cos(0.255) - yy * sin(0.255)
    a, b, c = v[tr].transpose(1, 0, 2)
    norm = np.zeros_like(v)
    np.add.at(norm, tr.ravel(), np.repeat(np.cross(b - a, c - a), 3, axis=0))
    joints = np.zeros((len(v), 4), np.uint16)
    weights = np.zeros((len(v), 4))
    names = [g["nodes"][i]["name"] for i in g["skins"][0]["joints"]]
    joints[:, 0] = names.index(bone)
    weights[:, 0] = 1
    if bone == "spine_03":
        joints[:, 1] = names.index("neck_01")
        weights[:, 1] = np.clip((v[:, 1] - 1.32) * 2.7, 0, 0.28)
        weights[:, 0] -= weights[:, 1]
    attrs = dict(
        POSITION=accessor(v),
        NORMAL=accessor(unit(norm)),
        COLOR_0=accessor(colors),
        JOINTS_0=accessor(joints, "VEC4", 5123),
        WEIGHTS_0=accessor(weights, "VEC4"),
    )
    g["scenes"][0]["nodes"].append(len(g["nodes"]))
    g["nodes"].append(dict(name=name, mesh=len(g["meshes"]), skin=0))
    g["meshes"].append(
        dict(
            name=name,
            primitives=[
                dict(
                    attributes=attrs,
                    indices=accessor(tr.ravel(), "SCALAR", 5123),
                    material=len(g["materials"]) - 1,
                )
            ],
        )
    )


def extras():
    g["materials"].append(
        dict(
            name="BlueTextil",
            doubleSided=True,
            pbrMetallicRoughness=dict(roughnessFactor=0.81, metallicFactor=0),
        )
    )
    a = np.linspace(0, 2 * pi, 96, endpoint=False)
    x, z = np.sin(a), np.cos(a)

    def hood(r, y, drop):
        return np.stack(
            [
                r * x,
                y
                - 0.073 * np.maximum(z, 0) ** 5
                - drop * np.maximum(-z, 0) ** 2
                + 0.005 * np.cos(5 * a),
                r * z * (1 + 0.43 * np.maximum(-z, 0) ** 2)
                + 0.009
                + 0.021 * np.maximum(z, 0) ** 4,
            ],
            1,
        )

    rows = [
        hood(*v)
        for v in [
            (0.067, 1.41, 0.012),
            (0.097, 1.369, 0.07),
            (0.129, 1.367, 0.13),
            (0.138, 1.381, 0.161),
            (0.139, 1.4, 0.128),
            (0.132, 1.415, 0.082),
            (0.126, 1.423, 0.069),
            (0.112, 1.433, 0.048),
            (0.087, 1.427, 0.022),
            (0.066, 1.41, 0.012),
        ]
    ]
    part(
        "BlueHood",
        [
            (rows[:4], "d67506"),
            (rows[3:6], "ffba10"),
            (rows[5:7], "ffec86"),
            (rows[6:], "ffc41d"),
        ],
        "spine_03",
    )

    def cap(h, r):
        return np.stack(
            [x * r, np.full_like(x, h) - 0.014 * z, 0.025 + r * 0.978 * z], 1
        )

    top = [
        cap(1.719 + 0.163 * sin(t), 0.191 * cos(t))
        for t in np.linspace(0, pi / 2 - 0.0001, 28)
    ]

    def brim(k, h):
        return np.stack(
            [
                0.186 * x * k,
                1.719 + h + 0.017 * z - 0.027 * x * x,
                -0.164 + 0.142 * z * k,
            ],
            1,
        )

    def band(h, r, w):
        return np.stack(
            [
                x * w,
                np.full_like(x, h),
                0.025 + r * np.sqrt(1 - (x * w / 0.188) ** 2) + 0.002 * z,
            ],
            1,
        )

    detail = []
    for i in range(-2, 3):

        def hole(d):
            return np.stack(
                [
                    0.025 * i + 0.005 * x,
                    1.706 + 0.005 * z,
                    np.full_like(z, 0.223 - 0.0016 * i * i) + d,
                ],
                1,
            )

        detail.append(
            (
                [
                    hole(0),
                    hole(0.0007) * 0
                    + np.array([0.025 * i, 1.706, 0.224 - 0.0016 * i * i]),
                ],
                "55172e",
            )
        )
    for side in (-1, 1):
        for j in range(3):

            def dash(h):
                y = 1.789 - 0.015 * j + h
                zz = 0.025 + (0.045 - 0.009 * j) * x
                xx = (
                    side
                    * np.sqrt(
                        0.192**2
                        - (zz - 0.025) ** 2
                        - ((y - 1.719 + 0.014 * z * 0.02) * 1.17) ** 2
                    )
                    + side * 0.0035
                )
                return np.stack([xx + 0.0006 * z, y + 0 * x, zz], 1)

            detail.append(([dash(-0.005), dash(0.005)], "fffafe"))
    part(
        "BlueCap",
        detail
        + [
            (top, "ed1837"),
            ([cap(1.701, 0.19), cap(1.721, 0.192)], "a80e2d"),
            (
                [
                    brim(0.01, 0.001),
                    brim(0.99, 0.001),
                    brim(1, 0.006),
                    brim(0.98, 0.014),
                    brim(0.001, 0.014),
                ],
                "c90c32",
            ),
            ([band(1.694, 0.193, 0.086), band(1.719, 0.193, 0.086)], "fafaff"),
        ],
        "head",
    )


def write():
    g["buffers"][0]["byteLength"] = len(data)
    b = json.dumps(g, separators=(",", ":")).encode()
    b += b" " * (-len(b) % 4)
    data.extend(bytes(-len(data) % 4))
    model = (
        struct.pack("<4sIIII", b"glTF", 2, 28 + len(b) + len(data), len(b), 0x4E4F534A)
        + b
        + struct.pack("<II", len(data), 0x004E4942)
        + data
    )
    Path("Blue_Miko.glb").write_bytes(model)
    h = source("Miko_Studio.html")
    assert h.count(base64.b64encode(original)) == 1
    h = h.replace(base64.b64encode(original), base64.b64encode(model)).replace(
        b"<title>Miko", b"<title>Blue x Miko"
    )
    Path("Blue_Studio.html").write_bytes(
        h.replace(b"<strong>MIKO</strong>", b"<strong>BLUE</strong>")
    )


if __name__ == "__main__":
    costume()
    extras()
    write()
