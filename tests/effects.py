"""Run with the development extension enabled in a clean Blender profile."""
import bpy
import importlib
import numpy as np

addon = importlib.import_module(next(n for n in bpy.context.preferences.addons.keys() if n.endswith(".FDMfier")))
settings = bpy.context.object.fdm_print
settings.size = 6
settings.density = 0
settings.profile_samples = '4'


def slider(name):
    modifier = addon.node_modifier(bpy.context.object)
    return getattr(modifier.properties.inputs, addon.preview.sockets(modifier.node_group)[name])


def points():
    obj = bpy.context.object
    obj.update_tag()
    bpy.context.view_layer.update()
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    values = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", values)
    return values.reshape(-1, 3)


for mode in ("OFF", "ALIGNED", "REAR", "RANDOM"):
    settings.seam_mode = mode
    assert bpy.ops.fdm_print.generate() == {"FINISHED"}
    xy = points()[:, :2]
    if mode == "OFF":
        assert np.abs(xy).max() < 1.01
    elif mode == "RANDOM":
        assert (np.abs(xy).max(axis=0) > 1.02).all()
    else:
        assert xy[:, int(mode == "REAR")].max() > 1.02

clean = points()
for name in addon.loft.EFFECTS:
    slider(name).value = 0
slider("Imperfections").value = 1
assert np.array_equal(points(), clean)
for name in ("Z Banding", "Elephant's Foot", "Under-Extrusion", "Surface Variation"):
    slider(name).value = 1
    assert not np.array_equal(points(), clean), name
    slider("Imperfections").value = 0
    assert np.array_equal(points(), clean), name
    slider("Imperfections").value = 1
    slider(name).value = 0
slider("Droop").value = 0.25
assert bpy.ops.fdm_print.generate() == {"FINISHED"}
assert slider("Droop").value == 0.25
assert slider("Stringing").value == 0
assert slider("Imperfections").value == 1
print("Seam modes and independent effects passed")
