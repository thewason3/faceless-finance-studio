"""Lectura del GLB de Blue, deformación esquelética y reparto."""

import io, struct, json
import numpy as np
from pathlib import Path
from PIL import Image
from math import sin, cos, pi

original = Path("../miko/Blue_Miko.glb").read_bytes()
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


from scipy.spatial.transform import Rotation

nodes = g["nodes"][:53]
parent = {j: i for i, n in enumerate(nodes) for j in n.get("children", [])}
skin = g["skins"][0]
inv = read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
clips = {}
for a in g["animations"]:
    tracks = []
    for c in a["channels"]:
        s = a["samplers"][c["sampler"]]
        tracks.append((c["target"]["node"], c["target"]["path"], read(s["output"])))
    clips[a["name"]] = read(s["input"]).ravel(), tracks


def bones(clip, t):
    ts, tr = clips[clip]
    t = t % ts[-1]
    j = min(len(ts) - 1, np.searchsorted(ts, t, side="right"))
    f = (t - ts[j - 1]) / (ts[j] - ts[j - 1])
    q = np.array([n.get("rotation", [0, 0, 0, 1]) for n in nodes])
    p = np.array([n.get("translation", [0.0, 0, 0]) for n in nodes])
    for i, k, a in tr:
        if k == "scale":
            continue
        l, h = a[j - 1], a[j]
        (q if k == "rotation" else p)[i] = l * (1 - f) + h * (
            -f if k == "rotation" and l @ h < 0 else f
        )
    m = np.tile(np.eye(4), (53, 1, 1))
    m[:, :3, :3] = Rotation.from_quat(q).as_matrix()
    m[:, :3, 3] = p
    for i in range(51, -1, -1):
        m[i] = m[parent[i]] @ m[i]
    return m[skin["joints"]] @ inv


from motor import S, B, cast, M, I
from PIL import ImageDraw


def tex(i):
    v = g["bufferViews"][g["images"][i]["bufferView"]]
    return Image.open(
        io.BytesIO(data[v["byteOffset"] : v["byteOffset"] + v["byteLength"]])
    ).convert("RGBA")


def bind(k, img, u):
    a = S.ctx.texture(img.size, 4, img.tobytes())
    a.build_mipmaps()
    a.use(u)
    S.prog[k].value = u
    return a


body = bind("body", tex(0), 1)
sheet = Image.new("RGBA", (512, 512 * 8))
for i in range(8):
    im = tex(1).resize((512, 512))
    d = ImageDraw.Draw(im)
    ink = "#150f24"
    if i:
        d.rectangle((0, 0, 512, 512), fill=(0, 0, 0, 0))
        for x, h in [(172, 1), (340, -1)]:
            y = 216
            if i in [3, 6]:
                d.arc((x - 38, y - 20, x + 38, y + 32), 185, 355, ink, 13)
            else:
                w = 32 if i == 2 else 24
                d.ellipse((x - w, y - 36, x + w, y + 40), fill=ink)
                d.ellipse((x - 16, y - 22, x - 1, y - 7), "white")
            k = 18 if i in [1, 4, 7] else -14
            d.line((x - 39 * h, 151 - k, x + 35 * h, 151 + k), ink, 14)
        if i in [2, 3, 5, 7]:
            w = 26 if i == 2 else 48
            d.ellipse((256 - w, 282, 256 + w, 346), ink)
            d.ellipse((234, 320, 278, 341), "#ec5261")
            if i == 3:
                d.rectangle((222, 290, 290, 301), "white")
        elif i == 4:
            d.arc((213, 254, 302, 321), 16, 145, ink, 10)
        else:
            d.line((227, 311, 285, 311), ink, 10)
    sheet.paste(im, (0, i * 512))
face = bind("face", sheet, 2)
parts = []
indices = []
joint = []
weight = []
starts = [0]
for i, mesh in enumerate(g["meshes"]):
    p = mesh["primitives"][0]
    a = {k: read(v) for k, v in p["attributes"].items()}
    n = len(a["POSITION"])
    v = np.ones((n, 12), "f")
    v[:, :3] = a["POSITION"]
    v[:, 3:6] = a["NORMAL"]
    v[:, 9:] = [0.78, 0, 0]
    if i < 2:
        v[:, 9:11] = a["TEXCOORD_0"]
        v[:, 11] = 9 + i
    if i == 2:
        v[:, 6:9] = [0.93, 0.9, 0.97]
    if i == 5:
        v[:, 6:9] = [0.055, 0.045, 0.09]
    if "COLOR_0" in a:
        c = a["COLOR_0"][:, :3]
        v[:, 6:9] = (
            c / (65535 if c.max() > 255 else 255 if c.max() > 1 else 1)
        ) ** 0.4545
    if i == 0:
        v[:, 1] = np.minimum(v[:, 1], 1.468)
    parts.append(v)
    joint.append(a["JOINTS_0"])
    weight.append(a["WEIGHTS_0"])
    indices.append(read(p["indices"]).astype("i") + starts[-1])
    starts.append(starts[-1] + n)
verts = np.vstack(parts)
weights = np.vstack(weight)
joints = np.vstack(joint)
from functools import lru_cache


@lru_cache(64)
def motion(clip, t, main):
    m = bones(clip, t).astype("f")
    n = starts[8 if main else 5]
    v = verts[:n].copy()
    skinmat = np.einsum("ij,ijkl->ikl", weights[:n], m[joints[:n], :3, :])
    v[:, :3] = np.einsum("ijk,ik->ij", skinmat[:, :, :3], v[:, :3]) + skinmat[:, :, 3]
    v[:, 3:6] = np.einsum("ijk,ik->ij", skinmat[:, :, :3], v[:, 3:6])
    v[:, 1] -= v[starts[3] : starts[5], 1].min()
    return v


ib = [S.ctx.buffer(np.vstack(indices[:i]).tobytes()) for i in [5, 8]]
pool = {}


def actor(x, z, b=0, role=0, clip="Idle", t=0, expr=0, y=0, size=1, tilt=0):
    main = role == 0
    v = motion(clip, round(t, 3), main).copy()
    v[starts[1] : starts[2], 10] = (v[starts[1] : starts[2], 10] + expr) / 8
    g = M(x, y, z, b=b, s=size) @ M(0, 0.95, 0, a=tilt) @ M(0, -0.95, 0)
    if not main:
        v[: starts[1], 6:9] = [
            (0.96, 0.12, 0.18),
            (0.98, 0.43, 0.035),
            (0.05, 0.78, 0.61),
            (0.59, 0.22, 1),
            (0.98, 0.72, 0.06),
        ][(role - 1) % 5]
        v[starts[2] : starts[3], 6:9] = [1, 0.74, 0.53]
        h = g @ M(*v[starts[2] : starts[3], :3].mean(0))
        if role == 2:
            for j in [-1, 1]:
                B(
                    j * 0.047,
                    -0.033,
                    0.18,
                    0.123,
                    0.034,
                    0.046,
                    "fff8df",
                    h,
                    a=-j * 0.23,
                    shape="round",
                )
            B(0, -0.15, 0.132, 0.163, 0.245, 0.122, "fff8df", h, shape="round")
            for j in range(11):
                a = j * 0.58
                B(
                    0.17 * sin(a),
                    1.4 - 0.082 * cos(a),
                    0.18 * cos(a),
                    0.06,
                    0.06,
                    0.06,
                    "652425",
                    g,
                    shape="round",
                )
        else:
            c = ["2a1324", "311d1b", "ff902c", "132043", "743728"][role % 5]
            B(0, 0.103, -0.04, 0.44, 0.34, 0.429, c, h, shape="round")
            for j in range(-3, 4):
                B(
                    j * 0.052,
                    0.17 - 0.009 * j * j,
                    0.13 - 0.009 * j * j,
                    0.096,
                    0.238,
                    0.109,
                    c,
                    h,
                    a=-0.47 + 0.12 * j,
                    r=0.28,
                    shape="round",
                )
            if role == 1:
                B(0, 0.093, 0, 0.428, 0.045, 0.423, "ee1835", h, shape="round")
    key = len(cast), main
    if key not in pool:
        buf = S.ctx.buffer(reserve=v.nbytes)
        model = S.ctx.buffer(reserve=64)
        pool[key] = (
            buf,
            model,
            S.ctx.vertex_array(
                S.prog,
                [
                    (buf, "3f 3f 3f 3f", "pos", "nor", "col", "matp"),
                    (model, "16f /i", "model"),
                ],
                ib[main],
            ),
        )
    buf, model, vao = pool[key]
    buf.write(v.tobytes())
    model.write(g.T.astype("f").tobytes())
    cast.append(vao)
    return g
