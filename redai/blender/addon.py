bl_info = {
    "name": "RED AI 3D Maker",
    "author": "RED AI",
    "version": (0, 2, 0),
    "blender": (5, 3, 1),
    "location": "View3D > Sidebar > RED AI",
    "description": "A visual control panel for RED AI scene preparation and export",
    "category": "3D View",
}

import bpy
from bpy.props import StringProperty, FloatProperty, FloatVectorProperty
from bpy.types import Operator, Panel, PropertyGroup

class REDAISettings(PropertyGroup):
    import_path: StringProperty(name="GLB File", subtype="FILE_PATH")
    export_path: StringProperty(name="Export GLB", default="//RED_AI_Export.glb", subtype="FILE_PATH")
    material_name: StringProperty(name="Material", default="RED_AI_Material")
    base_color: FloatVectorProperty(name="Base Color", subtype="COLOR", size=4,
                                     min=0.0, max=1.0, default=(0.65, 0.12, 0.08, 1.0))
    metallic: FloatProperty(name="Metallic", min=0.0, max=1.0, default=0.0)
    roughness: FloatProperty(name="Roughness", min=0.0, max=1.0, default=0.45)
    island_margin: FloatProperty(name="UV Margin", min=0.001, max=0.2, default=0.02)

class REDAI_OT_import_glb(Operator):
    bl_idname = "red_ai.import_glb"
    bl_label = "Import GLB"
    bl_description = "Import a GLB asset into the current scene"
    filepath: StringProperty(subtype="FILE_PATH", options={"HIDDEN"})
    filter_glob: StringProperty(default="*.glb", options={"HIDDEN"})
    def execute(self, context):
        path = bpy.path.abspath(self.filepath)
        if not path.lower().endswith(".glb"):
            self.report({"ERROR"}, "Choose a .glb file")
            return {"CANCELLED"}
        try:
            bpy.ops.import_scene.gltf(filepath=path)
        except Exception as exc:
            self.report({"ERROR"}, f"GLB import failed: {exc}")
            return {"CANCELLED"}
        self.report({"INFO"}, "GLB imported")
        return {"FINISHED"}
    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}


class REDAI_OT_analyze_meshes(Operator):
    bl_idname = "red_ai.analyze_meshes"
    bl_label = "Analyze Selected Meshes"
    bl_description = "Report mesh topology counts, UV availability, materials, and non-manifold edges"
    def execute(self, context):
        import bmesh
        meshes = [o for o in context.selected_objects if o.type == "MESH"]
        if not meshes:
            self.report({"WARNING"}, "Select at least one mesh object")
            return {"CANCELLED"}
        reports = []
        for obj in meshes:
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            non_manifold = sum(1 for edge in bm.edges if not edge.is_manifold)
            reports.append(
                f"{obj.name}: V{len(obj.data.vertices)} F{len(obj.data.polygons)} "
                f"nonmanifold={non_manifold} UV={len(obj.data.uv_layers)} "
                f"materials={len(obj.data.materials)}"
            )
            bm.free()
        summary = " | ".join(reports)
        print("[RED AI mesh analysis] " + summary)
        self.report({"INFO"}, summary[:240])
        return {"FINISHED"}

class REDAI_OT_generate_uv(Operator):
    bl_idname = "red_ai.generate_uv"
    bl_label = "Generate UVs"
    bl_description = "Create UVs for selected mesh objects using Smart UV Project"
    def execute(self, context):
        meshes = [o for o in context.selected_objects if o.type == "MESH"]
        if not meshes:
            self.report({"WARNING"}, "Select at least one mesh object")
            return {"CANCELLED"}
        margin = context.scene.red_ai_settings.island_margin
        done = 0
        for obj in meshes:
            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            context.view_layer.objects.active = obj
            if not obj.data.uv_layers:
                obj.data.uv_layers.new(name="RED_AI_UV")
            try:
                bpy.ops.object.mode_set(mode="OBJECT")
                bpy.ops.object.mode_set(mode="EDIT")
                bpy.ops.mesh.select_all(action="SELECT")
                bpy.ops.uv.smart_project(island_margin=margin)
                bpy.ops.object.mode_set(mode="OBJECT")
                done += 1
            except Exception as exc:
                if obj.mode != "OBJECT":
                    bpy.ops.object.mode_set(mode="OBJECT")
                self.report({"WARNING"}, f"{obj.name}: {exc}")
        self.report({"INFO"}, f"UVs generated for {done} mesh(es)")
        return {"FINISHED"}

class REDAI_OT_make_material(Operator):
    bl_idname = "red_ai.make_material"
    bl_label = "Create / Assign Material"
    bl_description = "Create a Principled material and assign it to selected meshes"
    def execute(self, context):
        s = context.scene.red_ai_settings
        mat = bpy.data.materials.get(s.material_name) or bpy.data.materials.new(s.material_name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if not bsdf:
            self.report({"ERROR"}, "Principled BSDF node not found")
            return {"CANCELLED"}
        bsdf.inputs["Base Color"].default_value = s.base_color
        bsdf.inputs["Metallic"].default_value = s.metallic
        bsdf.inputs["Roughness"].default_value = s.roughness
        meshes = [o for o in context.selected_objects if o.type == "MESH"]
        for obj in meshes:
            if obj.data.materials:
                obj.data.materials[0] = mat
            else:
                obj.data.materials.append(mat)
        self.report({"INFO"}, f"Material ready; assigned to {len(meshes)} mesh(es)")
        return {"FINISHED"}

class REDAI_OT_export_glb(Operator):
    bl_idname = "red_ai.export_glb"
    bl_label = "Export GLB"
    bl_description = "Export the current scene to a GLB file"
    filepath: StringProperty(subtype="FILE_PATH", default="//RED_AI_Export.glb")
    filter_glob: StringProperty(default="*.glb", options={"HIDDEN"})
    def execute(self, context):
        path = bpy.path.abspath(self.filepath)
        if not path.lower().endswith(".glb"):
            self.report({"ERROR"}, "Export path must end in .glb")
            return {"CANCELLED"}
        try:
            bpy.ops.export_scene.gltf(filepath=path, export_format="GLB")
        except Exception as exc:
            self.report({"ERROR"}, f"GLB export failed: {exc}")
            return {"CANCELLED"}
        self.report({"INFO"}, f"Exported: {path}")
        return {"FINISHED"}
    def invoke(self, context, event):
        self.filepath = context.scene.red_ai_settings.export_path
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

class REDAI_PT_main(Panel):
    bl_label = "RED AI 3D Maker"
    bl_idname = "REDAI_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "RED AI"
    def draw(self, context):
        layout = self.layout
        s = context.scene.red_ai_settings
        col = layout.column(align=True)
        col.label(text=f"Blender {bpy.app.version_string}")
        col.label(text=f"Scene objects: {len(context.scene.objects)}")
        col.operator("red_ai.import_glb", icon="IMPORT")
        layout.separator()
        layout.label(text="Mesh preparation")
        layout.operator("red_ai.analyze_meshes", icon="VIEWZOOM")
        layout.prop(s, "island_margin")
        layout.operator("red_ai.generate_uv", icon="UV")
        layout.separator()
        layout.label(text="PBR material")
        layout.prop(s, "material_name")
        layout.prop(s, "base_color")
        layout.prop(s, "metallic")
        layout.prop(s, "roughness")
        layout.operator("red_ai.make_material", icon="MATERIAL")
        layout.separator()
        layout.label(text="Export")
        layout.prop(s, "export_path")
        layout.operator("red_ai.export_glb", icon="EXPORT")

_CLASSES = (
    REDAISettings, REDAI_OT_import_glb, REDAI_OT_analyze_meshes, REDAI_OT_generate_uv,
    REDAI_OT_make_material, REDAI_OT_export_glb, REDAI_PT_main,
)

def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.red_ai_settings = bpy.props.PointerProperty(type=REDAISettings)

def unregister():
    if hasattr(bpy.types.Scene, "red_ai_settings"):
        del bpy.types.Scene.red_ai_settings
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()
