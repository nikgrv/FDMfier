"""Concentric rings must survive detached-infill cleanup on a curved shell."""
import importlib

import bpy
from mathutils.bvhtree import BVHTree

addon = importlib.import_module(next(n for n in bpy.context.preferences.addons.keys() if n.endswith(".FDMfier")))
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1)
settings = bpy.context.object.fdm_print
settings.size = 32
settings.layer_height = 0.4
settings.width = 0.52
settings.pattern = "CONCENTRIC"
settings.density = 15
settings.profile_samples = "4"
assert bpy.ops.fdm_print.generate() == {"FINISHED"}
obj = bpy.context.object
modifier = addon.node_modifier(obj)
socket = addon.preview.sockets(modifier.node_group)["Visible Layers"]
getattr(modifier.properties.inputs, socket).value = 40
obj.update_tag()
bpy.context.view_layer.update()
tree = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
# One radial ray through the middle of layer 40 crosses four rings and the wall.
x = 0
for _ in range(10):
    hit = tree.ray_cast((x, 0.001, 0.9875), (1, 0, 0))[0]
    assert hit is not None
    x = hit.x + 1e-5
assert x > 0.98
print("Concentric cleanup passed")
