"""Geometric contact components of whole cuboids, for rigid part review."""
import numpy as np

from tools.mob_tripo.rigid_cuboid_runtime import _cube_transform, _finite_vector


def _box(cube, document):
    lower = np.array(_finite_vector(cube.get('from'), 'from'))
    upper = np.array(_finite_vector(cube.get('to'), 'to'))
    if not np.all(upper > lower):
        raise ValueError('Contact audit requires positive-volume cuboids')
    transform = _cube_transform(cube, document)
    zero = np.array(transform([0, 0, 0]))
    axes = np.array([np.array(transform(axis))-zero for axis in np.eye(3)])
    return np.array(transform((lower+upper)/2)), axes, (upper-lower)/2


def _touches(a, b):
    ca, aa, ha = a
    cb, ab, hb = b
    # Separating-axis theorem: six face normals and nine edge cross-products.
    # Axis-aligned bounds alone falsely join nearby diagonal pieces.
    directions = [*aa, *ab, *(np.cross(x, y) for x in aa for y in ab)]
    for direction in directions:
        length = np.linalg.norm(direction)
        if length < 1e-10:
            continue
        direction = direction/length
        radius = np.abs(aa@direction)@ha + np.abs(ab@direction)@hb
        if abs((cb-ca)@direction) > radius+1e-8:
            return False
    return True


def connected_components(cubes, document):
    """Return deterministic groups of touching/intersecting oriented boxes.

    Touching counts as connected; callers must separately check joint overlap,
    materials, visibility and animation. This is not a mesh surface union.
    """
    boxes = [_box(cube, document) for cube in cubes]
    neighbours = [set() for _ in boxes]
    for i, a in enumerate(boxes):
        for j in range(i+1, len(boxes)):
            if _touches(a, boxes[j]):
                neighbours[i].add(j)
                neighbours[j].add(i)
    remaining, components = set(range(len(boxes))), []
    while remaining:
        pending, found = [min(remaining)], set()
        while pending:
            i = pending.pop()
            if i in found:
                continue
            found.add(i)
            pending.extend(neighbours[i]-found)
        remaining -= found
        components.append(sorted(found))
    return components
