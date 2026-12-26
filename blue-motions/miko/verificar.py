"""Comprueba la integridad del rig y del modelo de partida."""

from personalizar import original, base64, struct, json, Path, np


def glb(b):
    magic, v, total, n, j = struct.unpack_from("<4sIIII", b)
    assert magic == b"glTF" and v == 2 and total == len(b) and n % 4 == 0
    return json.loads(b[20 : 20 + n]), b[28 + n :]


a, ori = glb(original)
model = Path("Blue_Miko.glb").read_bytes()
b, buf = glb(model)
assert ori == buf[: len(ori)]
for k in ["animations", "skins"]:
    assert a[k] == b[k]
for k in ["nodes", "accessors", "bufferViews"]:
    assert a[k] == b[k][: len(a[k])]
assert a["images"][1] == b["images"][1]
assert all(b["meshes"][i] == a["meshes"][i] for i in [0, 1, 2, 5])
assert base64.b64encode(model) in Path("Blue_Studio.html").read_bytes()
for m in b["meshes"][6:]:

    def get(i):
        acc = b["accessors"][i]
        view = b["bufferViews"][acc["bufferView"]]
        return np.frombuffer(
            buf,
            "<f4" if acc["componentType"] == 5126 else "<u2",
            offset=view["byteOffset"],
            count=acc["count"] * {"VEC3": 3, "VEC4": 4, "SCALAR": 1}[acc["type"]],
        ).reshape(acc["count"], -1)

    prim = m["primitives"][0]
    q = {k: get(i) for k, i in prim["attributes"].items()}
    assert all(np.isfinite(v).all() for v in q.values())
    assert np.allclose(q["WEIGHTS_0"].sum(1), 1)
    assert q["JOINTS_0"].max() < len(b["skins"][0]["joints"])
    assert get(prim["indices"]).max() < len(q["POSITION"])
    print(m["name"], len(q["POSITION"]))
print(
    len(a["skins"][0]["joints"]),
    "huesos y",
    len(a["animations"]),
    "clips originales intactos",
)
