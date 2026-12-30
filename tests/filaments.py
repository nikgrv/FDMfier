"""Check editable filament groups, independent slots and regeneration."""
import bpy
import importlib

addon = importlib.import_module(next(n for n in bpy.context.preferences.addons.keys() if n.endswith(".FDMfier")))
source = bpy.context.object
settings = source.fdm_print
settings.size = 5
assert settings.transfer_materials
source.data.materials.clear()
for name in ("Base", "Accent"):
    source.data.materials.append(bpy.data.materials.new(name))
source.data.polygons[0].material_index = 1
assert bpy.ops.fdm_print.generate() == {'FINISHED'}
obj = bpy.context.object
for finish in addon.filaments.FINISHES:
    assert bpy.ops.fdm_print.filament(finish=finish) == {'FINISHED'}
    node = addon.filaments.filament_node(obj.active_material)
    assert node["fdm_finish"] == finish
    expected_inputs = ["Color", "Color 2", "SSS"] if finish == "Silk" else ["Color", "SSS"]
    assert list(node.inputs.keys()) == expected_inputs
    shader = node.node_tree.nodes.get("Principled BSDF")
    radius = shader.inputs["Subsurface Radius"].links[0].from_node
    assert radius.operation == "MULTIPLY_ADD"
    color = shader.inputs["Base Color"].links[0].from_socket
    assert radius.inputs[0].links[0].from_socket == color
    assert color.node.type == ("MIX_RGB" if finish == "Silk" else "GROUP_INPUT")
    for socket, expected in zip(radius.inputs[1:3], (0.6, 0.4)):
        assert all(abs(v - expected) < 1e-6 for v in socket.default_value)
    if finish == "Silk":
        assert color.node.inputs[1].links[0].from_socket.name == "Color"
        assert color.node.inputs[2].links[0].from_socket.name == "Color 2"
    if finish == "PLA":
        node.inputs["Color"].default_value = (0.25, 0.5, 1, 1)
        node.inputs["SSS"].default_value = 0.375
    assert node.inputs["SSS"].default_value == 0.375
    assert tuple(node.inputs["Color"].default_value) == (0.25, 0.5, 1, 1)
    assert node.outputs[0].is_linked
    assert all(link.is_valid for link in node.node_tree.links)
obj.active_material_index = 1
assert bpy.ops.fdm_print.filament(finish="PETG") == {'FINISHED'}
node = addon.filaments.filament_node(obj.active_material)
assert abs(node.inputs["SSS"].default_value - 0.35) < 1e-6
node.inputs["Color"].default_value = (1, 0.25, 0.125, 1)
bpy.context.view_layer.update()
assert obj.active_material.diffuse_color[:] == (1, 0.25, 0.125, 1)
assert obj.material_slots[0].material.diffuse_color[:] == (0.25, 0.5, 1, 1)
assert bpy.ops.fdm_print.filament(finish="Silk") == {'FINISHED'}
accent = (0.125, 0.25, 1, 1)
addon.filaments.filament_node(obj.active_material).inputs["Color 2"].default_value = accent
materials = list(obj.data.materials)
assert not any(m in source.data.materials[:] for m in materials)
assert bpy.ops.fdm_print.generate() == {'FINISHED'}
assert list(bpy.context.object.data.materials) == materials
silk = addon.filaments.filament_node(bpy.context.object.material_slots[1].material)
assert silk.inputs["Color 2"].default_value[:] == accent
assert silk.inputs["Color"].default_value[:] == (1, 0.25, 0.125, 1)
print("Filament presets passed")
