# SPDX-FileCopyrightText: 2026 Nikita Goryainov - nik.grv
# SPDX-License-Identifier: GPL-3.0-or-later

"""Classify connected regions of Blender's triangulation using NumPy."""

import numpy as np


def components(size, a, b):
    """Hook larger roots to smaller neighbors and compress the parent paths."""
    parent = np.arange(size, dtype=np.intp)
    while a.size:
        # Edges always connect current roots. Taking the minimum handles
        # multiple links to the same root without introducing cycles.
        np.minimum.at(parent, np.maximum(a, b), np.minimum(a, b))
        while True:
            compressed = parent[parent]
            if np.array_equal(parent, compressed):
                break
            parent = compressed
        a, b = parent[a], parent[b]
        pending = a != b
        a, b = a[pending], b[pending]
    return parent


def region_states(triangles, npoints, crossings):
    """Return None for ambiguous joins requiring ordered traversal."""
    count = len(triangles)
    faces = np.asarray(triangles, dtype=np.int64)
    u = faces.ravel()
    v = faces[:, [1, 2, 0]].ravel()
    keys = np.minimum(u, v) * npoints + np.maximum(u, v)
    order = keys.argsort(kind="stable")
    ordered = keys[order]
    paired = ordered[1:] == ordered[:-1]
    if np.any(paired[1:] & paired[:-1]):
        return None

    # Store one link per undirected edge. An unpaired edge borders the
    # exterior, represented by the extra face at index count.
    first = np.flatnonzero(np.r_[True, ~paired])
    a = order[first] // 3
    b = np.full(len(first), count, dtype=np.intp)
    pairs = np.flatnonzero(paired)
    b[pairs - np.arange(len(pairs))] = order[pairs + 1] // 3
    edges = ordered[first]
    rim = np.fromiter(crossings, np.int64)
    index = edges.searchsorted(rim)
    if np.any(index == len(edges)) or not np.array_equal(edges[index], rim):
        return None
    free = np.ones(len(edges), dtype=bool)
    free[index] = False
    roots = components(count + 1, a[free], b[free])

    # Each constrained edge toggles the lower and/or upper inside bits.
    # Propagate from the exterior, then verify every edge for consistency.
    src, dst = roots[a[index]], roots[b[index]]
    masks = np.fromiter(crossings.values(), np.int8)
    state = np.full(count + 1, -1, dtype=np.int8)
    state[roots[count]] = 0
    for _ in range(32):
        forward = (state[src] >= 0) & (state[dst] < 0)
        reverse = (state[dst] >= 0) & (state[src] < 0)
        if not (forward.any() or reverse.any()):
            break
        state[dst[forward]] = state[src[forward]] ^ masks[forward]
        state[src[reverse]] = state[dst[reverse]] ^ masks[reverse]
    result = state[roots[:-1]]
    if np.any(result < 0) or np.any((state[src] ^ state[dst]) != masks):
        return None
    return result.tolist()
