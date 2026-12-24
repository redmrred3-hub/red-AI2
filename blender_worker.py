"""Allow-listed JSON job worker executed by Blender's bundled Python."""
import json
import sys
import traceback
from pathlib import Path

def _safe_path(raw, root):
    path = Path(raw).expanduser().resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError:
        raise ValueError("File path is outside the RED AI workspace")
    return path

def execute(bpy, job):
    action, p = job["action"], job.get("params", {})
    root = Path(job["workspace"]).resolve()

    if action == "inspect_scene":
        return {"blender_version": bpy.app.version_string,
            "objects": [{"name": o.name, "type": o.type} for o in bpy.context.scene.objects]}

    if action == "import_glb":
        fp = _safe_path(p["filepath"], root)
        if fp.suffix.lower() != ".glb" or not fp.is_file():
            raise ValueError("filepath must be an existing GLB")
        bpy.ops.import_scene.gltf(filepath=str(fp))
        return {"imported": str(fp), "selected_objects": [o.name for o in bpy.context.selected_objects]}

    if action == "apply_transform":
        obj = bpy.data.objects.get(str(p["object_name"]))
        if obj is None:
            raise ValueError("Object not found")
        if "location" in p: obj.location = tuple(map(float, p["location"]))
        if "rotation_degrees" in p:
            import math
            obj.rotation_euler = tuple(math.radians(float(x)) for x in p["rotation_degrees"])
        if "scale" in p: obj.scale = tuple(map(float, p["scale"]))
        return {"object": obj.name}

    if action == "generate_uvs":
        obj = bpy.data.objects.get(str(p["object_name"]))
        if obj is None or obj.type != "MESH": raise ValueError("Mesh object not found")
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        if not obj.data.uv_layers: obj.data.uv_layers.new(name="RED_AI_UV")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=float(p.get("island_margin", 0.02)))
        bpy.ops.object.mode_set(mode="OBJECT")
        return {"object": obj.name, "uv_layers": len(obj.data.uv_layers)}

    if action == "create_principled_material":
        name = str(p.get("material_name", "RED_AI_Material"))
        mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        mat.use_nodes = True
        node = mat.node_tree.nodes.get("Principled BSDF")
        if node is None: raise RuntimeError("Principled BSDF node missing")
        node.inputs["Base Color"].default_value = tuple(map(float, p.get("base_color", [0.8,0.8,0.8,1.0])))
        node.inputs["Metallic"].default_value = float(p.get("metallic", 0.0))
        node.inputs["Roughness"].default_value = float(p.get("roughness", 0.5))
        return {"material": mat.name}

    if action == "assign_material":
        obj, mat = bpy.data.objects.get(str(p["object_name"])), bpy.data.materials.get(str(p["material_name"]))
        if obj is None or obj.type != "MESH" or mat is None: raise ValueError("Existing mesh and material required")
        if obj.data.materials: obj.data.materials[0] = mat
        else: obj.data.materials.append(mat)
        return {"object": obj.name, "material": mat.name}

    if action == "save_blend":
        fp = _safe_path(p["output_path"], root)
        if fp.suffix.lower() != ".blend": raise ValueError("output_path must end in .blend")
        fp.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(fp))
        return {"output_path": str(fp)}

    if action == "export_glb":
        fp = _safe_path(p["output_path"], root)
        if fp.suffix.lower() != ".glb": raise ValueError("output_path must end in .glb")
        fp.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(fp), export_format="GLB")
        return {"output_path": str(fp), "bytes": fp.stat().st_size}

    if action == "render_preview":
        fp = _safe_path(p["output_path"], root)
        fp.parent.mkdir(parents=True, exist_ok=True)
        bpy.context.scene.render.image_settings.file_format = "PNG"
        bpy.context.scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        return {"output_path": str(fp)}

    raise ValueError(f"Unsupported action: {action}")

def main():
    import bpy
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if not args: raise SystemExit("Missing job JSON path")
    job = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    try: payload = {"ok": True, "result": execute(bpy, job)}
    except Exception as exc: payload = {"ok": False, "error": str(exc), "traceback": traceback.format_exc()}
    Path(job["result_path"]).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    if not payload["ok"]: raise SystemExit(1)

if __name__ == "__main__":
    main()
