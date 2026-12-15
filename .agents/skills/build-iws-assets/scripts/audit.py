"""Read-only Blender batch check of exported GLB and native files."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def inspect_model(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if path.suffix.lower() == ".blend":
        status = bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False)
    else:
        status = bpy.ops.import_scene.gltf(filepath=str(path))
    if "FINISHED" not in status:
        raise ValueError("Load failed")
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = [i.object for i in graph.object_instances if i.object.type == "MESH"]
    # Use evaluated instances for world bounds, including linked duplicates.
    lo, hi = [float("inf")] * 3, [-float("inf")] * 3
    tris = 0
    materials = set()
    for inst in graph.object_instances:
        obj = inst.object
        if obj.type != "MESH":
            continue
        tris += len(obj.data.loop_triangles)
        materials.update(m.name for m in obj.data.materials if m)
        for corner in obj.bound_box:
            for axis, v in enumerate(inst.matrix_world @ Vector(corner)):
                lo[axis] = min(lo[axis], v)
                hi[axis] = max(hi[axis], v)
    if not tris:
        raise ValueError("No evaluated mesh triangles. Inspect curves or volumes manually.")
    return dict(mesh_instances=len(meshes), triangles=tris, materials=len(materials),
                dimensions=[round(h-l, 5) for h, l in zip(hi, lo)])


root, report = map(Path, sys.argv[sys.argv.index("--")+1:])
results = {}
failed = False
for path in sorted(root.rglob("*")):
    if path.suffix.lower() not in {".blend", ".glb"} or not path.is_file():
        continue
    key = path.relative_to(root).as_posix()
    try:
        results[key] = inspect_model(path.resolve())
    except Exception as exc:
        failed = True
        results[key] = {"error": str(exc)}
report.write_text(json.dumps(results, indent=2, allow_nan=False), encoding="utf-8")
if failed or not results:
    raise RuntimeError("Missing or unreadable assets. Check the audit report.")
