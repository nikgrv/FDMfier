# SPDX-License-Identifier: GPL-3.0-or-later
"""Variable slicing planes and a transient viewport contour preview."""

from math import hypot
from mathutils import Vector
import bpy

from . import slicer

_overlay = None
_owner = None


def schedule(vertices, triangles, settings):
    """Sample the surface at each proposed layer, then advance by its local height."""
    base = settings.layer_height
    top = max(v[2] for v in vertices)
    weights = getattr(settings, "detail_weights", None)
    ordered = sorted((tuple(sorted(t, key=lambda i: vertices[i][2])) for t in triangles),
                     key=lambda t: vertices[t[0]][2])
    active = []
    cursor = 0
    edges = [0.0]
    visits = 0

    def intersect(i, j, z):
        a, b = vertices[i], vertices[j]
        t = (z - a[2]) / (b[2] - a[2])
        return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]),
                weights[i] + t * (weights[j] - weights[i]))

    while edges[-1] < top - 1e-9:
        if len(edges) > slicer.MAX_LAYERS:
            raise slicer.SliceError("Too many variable layers. Increase Layer Height.")
        low = edges[-1]
        z = (low + min(top, low + base)) / 2
        while cursor < len(ordered) and vertices[ordered[cursor][0]][2] <= z:
            active.append(ordered[cursor])
            cursor += 1
        active = [t for t in active if vertices[t[2]][2] > z]
        visits += len(active)
        if visits > slicer.MAX_INTERSECTIONS:
            raise slicer.SliceError("Too many intersections for variable layers.")
        detail = total = 0.0
        for a, b, c in active:
            if weights is None:
                normal = (Vector(vertices[b]) - Vector(vertices[a])).cross(
                    Vector(vertices[c]) - Vector(vertices[a]))
                if normal.length:
                    detail = max(detail, abs(normal.z) / normal.length)
            else:
                x, y, w = intersect(a, c, z)
                u, v, q = intersect(a, b, z) if vertices[b][2] > z else intersect(b, c, z)
                length = hypot(x - u, y - v)
                detail += length * (w + q) / 2
                total += length
        if total:
            detail /= total
        height = max(0.03, min(5.0, base * (1.25 - 0.75 * detail)))
        edges.append(low + height)
    if weights is None and len(edges) > 2:
        # Diffuse abrupt slope changes across neighboring layers. Reflect the
        # endpoints so each pass preserves total height and uniform regions.
        from itertools import accumulate
        sizes = [b - a for a, b in zip(edges, edges[1:])]
        for _ in range(6):
            padded = [sizes[0], *sizes, sizes[-1]]
            sizes = [(a + 2 * b + c) / 4 for a, b, c in zip(padded, sizes, padded[2:])]
        edges = list(accumulate(sizes, initial=0.0))
    # Spread the remainder across the stack to avoid a wafer-thin final layer.
    return [edge * top / edges[-1] for edge in edges]


def clear():
    global _overlay, _owner
    if _overlay is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_overlay, 'WINDOW')
    _overlay = _owner = None


def showing(source):
    return _overlay is not None and _owner == source


def xray_enabled(shading):
    if shading.type == 'WIREFRAME':
        return shading.show_xray_wireframe
    return shading.type == 'SOLID' and shading.show_xray


def preview(vertices, faces, edges, base, scale, origin, source):
    global _overlay, _owner
    import gpu
    from gpu_extras.batch import batch_for_shader

    steps = slicer.section_steps(vertices, faces, base, edges)
    try:
        while True:
            next(steps)
    except StopIteration as result:
        sections = result.value
    positions, colors, lines = [], [], []
    for i, rings in enumerate(sections):
        z = (edges[i] + edges[i + 1]) / 2
        detail = max(0, min(1, (1.25 - (edges[i + 1] - edges[i]) / base) / 0.75))
        color = (detail, 0.35, 1 - detail, 1)
        for ring in rings:
            start = len(positions)
            for j, (x, y) in enumerate(ring):
                positions.append((origin[0] + x / slicer.SCALE / scale,
                                  origin[1] + y / slicer.SCALE / scale, origin[2] + z / scale))
                colors.append(color)
                lines.append((start + j, start + (j + 1) % len(ring)))
    shader = gpu.shader.from_builtin('SMOOTH_COLOR')
    batch = batch_for_shader(shader, 'LINES', {"pos": positions, "color": colors}, indices=lines)

    def draw():
        obj = bpy.context.active_object
        if obj and (obj == source or obj.fdm_print.source == source):
            depth = gpu.state.depth_test_get()
            write_depth = gpu.state.depth_mask_get()
            xray = xray_enabled(bpy.context.space_data.shading)
            try:
                gpu.state.depth_mask_set(False)
                gpu.state.depth_test_set('NONE' if xray else 'LESS_EQUAL')
                with gpu.matrix.push_pop_projection():
                    if not xray:
                        # Bias coplanar contours slightly toward the viewer.
                        projection = gpu.matrix.get_projection_matrix()
                        projection[2] = projection[2] - projection[3] * 1e-6
                        gpu.matrix.load_projection_matrix(projection)
                    batch.draw(shader)
            finally:
                gpu.state.depth_mask_set(write_depth)
                gpu.state.depth_test_set(depth)

    clear()
    _owner = source
    _overlay = bpy.types.SpaceView3D.draw_handler_add(draw, (), 'WINDOW', 'POST_VIEW')


class Seam:
    """Locate a painted perimeter join by interpolating the source triangle weights."""

    def __init__(self, vertices, faces, weights):
        from mathutils.bvhtree import BVHTree
        self.vertices = [Vector(v) for v in vertices]
        self.faces = faces
        self.weights = weights
        self.tree = BVHTree.FromPolygons(self.vertices, faces, all_triangles=True)

    def points(self, contours, z, width):
        from math import ceil
        from mathutils.interpolate import poly_3d_calc
        for ring in contours:
            if not slicer.clip.Orientation(ring):
                continue
            best = 0
            for (x, y), (u, v) in zip(ring, ring[1:] + ring[:1]):
                steps = max(1, ceil(hypot(u - x, v - y) / width))
                for j in range(steps):
                    px, py = x + (u - x) * j / steps, y + (v - y) * j / steps
                    hit, _, index, _ = self.tree.find_nearest((px / slicer.SCALE, py / slicer.SCALE, z))
                    face = self.faces[index]
                    factors = poly_3d_calc([self.vertices[i] for i in face], hit)
                    weight = sum(self.weights[i] * f for i, f in zip(face, factors))
                    if weight > best:
                        best, point = weight, (px, py)
            if best > 0.001:
                yield point
