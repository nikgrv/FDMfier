"""Exercise range caps, painted seams, variable heights and source materials."""
import importlib
import bpy
import bmesh

addon = importlib.import_module(next(n for n in bpy.context.preferences.addons.keys() if n.endswith(".FDMfier")))
source = bpy.context.object
settings = source.fdm_print
settings.size = 8
settings.layer_height = 0.1
settings.density = 0
settings.profile_samples = '4'
settings.transfer_materials = True
source.data.materials.clear()
for name in ("Base", "Accent"):
    source.data.materials.append(bpy.data.materials.new(name))
for face in source.data.polygons:
    face.material_index = int(face.normal.x > 0.5)
group = source.vertex_groups.new(name="Paint")
group.add([v.index for v in source.data.vertices if v.co.z > 0], 1, "REPLACE")
settings.seam_group = group.name
assert bpy.ops.fdm_print.generate() == {'FINISHED'}
obj = bpy.context.object
assert {f.material_index for f in obj.data.polygons} == {0, 1}
assert max(max(abs(v.co.x), abs(v.co.y)) for v in obj.data.vertices) > 1.01


def control(name):
    modifier = addon.node_modifier(bpy.context.object)
    return getattr(modifier.properties.inputs, addon.preview.sockets(modifier.node_group)[name])


def check_range(first, last):
    control("First Layer").value = first
    control("Visible Layers").value = last
    obj.update_tag()
    bpy.context.view_layer.update()
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = bmesh.new()
    mesh.from_mesh(evaluated.data)
    if first > last:
        assert not mesh.faces
    else:
        assert mesh.faces
        assert all(edge.is_contiguous for edge in mesh.edges)
        assert min(v.co.z for v in mesh.verts) > (first - 2) / 40
        assert max(v.co.z for v in mesh.verts) < (last + 1) / 40
    mesh.free()


check_range(20, 70)
check_range(20, 20)
check_range(70, 20)
check_range(20, 70)
settings.height_mode = "PAINT"
settings.detail_group = group.name
assert bpy.ops.fdm_print.generate() == {'FINISHED'}
assert control("First Layer").value == 20
assert control("Visible Layers").value == 70
assert bpy.context.object["fdm_layers"] > 80
assert settings.height_mode == "PAINT"
settings.height_mode = "AUTO"
assert bpy.ops.fdm_print.generate() == {'FINISHED'}
assert bpy.context.object["fdm_layers"] == 64
settings.height_mode = "FIXED"
assert bpy.ops.fdm_print.generate() == {'FINISHED'}
assert bpy.context.object["fdm_layers"] == 80
print("Range and variable layer tests passed")
