"""Ejecutar con Blender. Solo la parte que viajará con la tortuga."""

import bpy, numpy as np
from pathlib import Path

src = Path(__file__).parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src / "low_poly_island.glb"))
blocks = []
for ob in bpy.context.scene.objects:
    if ob.type != "MESH" or not ob.name.startswith(("YW1-", "BN-", "GN")):
        continue
    points = np.array([tuple(ob.matrix_world @ v.co) for v in ob.data.vertices])
    if points[:, 2].max() < 0.64:
        continue
    m = ob.data
    m.calc_loop_triangles()
    v = points[[list(tr.vertices) for tr in m.loop_triangles]]
    v = v[v[:, :, 2].max(axis=1) > 0.50]
    v = v[:, :, [0, 2, 1]]
    v[:, :, 1] -= 0.54
    v[:, :, 2] *= -1
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
    k = (
        [1, 0.82, 0.55]
        if ob.name.startswith("YW")
        else [0.56, 0.264, 0.12]
        if ob.name.startswith("BN")
        else [0.23, 0.78, 0.19]
        if len(v) > 1000
        else [0.06, 0.53, 0.25]
    )
    blocks.append(
        np.concatenate(
            (v, np.repeat(n[:, None, :], 3, axis=1), np.ones_like(v) * k), axis=2
        )
    )
np.save("palmas.npy", np.concatenate(blocks).reshape(-1, 9).astype("f"))
