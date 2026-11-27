"""Strict XYZUV cuboid-face adapter. No renderer, file I/O or style judgement.

Derive a perimeter from the actual two-triangle index buffer, not array order.
The affine/parallelogram contract permits a renderer to choose either diagonal
without changing interpolated XYZUV. Other mesh faces need their original
triangles rather than this four-corner helper. `reverse` is a caller-declared
handedness decision, never inferred from a camera or guessed face name.
"""
import math


def _sub(a, b):
    return tuple(x-y for x,y in zip(a,b))


def _dot(a, b):
    return sum(x*y for x,y in zip(a,b))


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _norm(a):
    return math.sqrt(_dot(a,a))


def indexed_quad(corners, indices, *, reverse=False, epsilon=1e-6):
    """Return corner order, paired XYZUV and reindexed original triangles.

    Input: four finite numeric [x,y,z,u,v] rows and six local indices from the
    actual exporter. Supports one positive-area planar affine quad only.
    Caller must apply `order` to any additional per-corner attributes as well.
    Valid topology/mapping is not exporter, normal, UV packing or visual QA.
    """
    if type(reverse) is not bool:
        raise ValueError('reverse must be an explicit boolean')
    if isinstance(epsilon,bool) or not isinstance(epsilon,(int,float)) or not math.isfinite(epsilon) or epsilon <= 0:
        raise ValueError('epsilon must be finite and positive in the declared scale')
    if not isinstance(corners,(list,tuple)) or len(corners) != 4:
        raise ValueError('Exactly four XYZUV corners required')
    rows=[]
    for row in corners:
        if not isinstance(row,(list,tuple)) or len(row) != 5:
            raise ValueError('Exactly five numeric XYZUV values per corner required')
        if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in row):
            raise ValueError('Non-finite or nonnumeric XYZUV')
        rows.append(list(row))
    if not isinstance(indices,(list,tuple)) or len(indices) != 6 or any(type(x) is not int or not 0 <= x < 4 for x in indices):
        raise ValueError('Exactly six local integer indices in0..3 required')
    triangles=[tuple(indices[:3]),tuple(indices[3:])]
    if any(len(set(t)) != 3 for t in triangles) or set(triangles[0]) == set(triangles[1]):
        raise ValueError('Repeated corner or duplicate triangle')
    edges={}
    for tri in triangles:
        for a,b in zip(tri,tri[1:]+tri[:1]):
            edges.setdefault(tuple(sorted((a,b))),[]).append((a,b))
    shared=[v for v in edges.values() if len(v) == 2]
    boundary=[v[0] for v in edges.values() if len(v) == 1]
    if len(shared) != 1 or len(boundary) != 4 or shared[0][0] != shared[0][1][::-1]:
        raise ValueError('Not two consistently wound triangles with one shared edge')
    outgoing=dict(boundary)
    if len(outgoing) != 4 or len({b for _,b in boundary}) != 4:
        raise ValueError('Boundary is not a single directed four-corner cycle')
    order=[0]
    for _ in range(3):
        order.append(outgoing[order[-1]])
    if len(set(order)) != 4 or outgoing[order[-1]] != order[0]:
        raise ValueError('Open, repeated or disconnected boundary')
    xyz=[rows[i][:3] for i in order]
    uv=[rows[i][3:] for i in order]
    span=max(_norm(_sub(a,b)) for a in xyz for b in xyz)
    if not math.isfinite(span) or span == 0:
        raise ValueError('Collapsed face')
    normal=_cross(_sub(xyz[1],xyz[0]),_sub(xyz[2],xyz[0]))
    nsize=_norm(normal)
    if not math.isfinite(nsize) or nsize <= epsilon*span*span:
        raise ValueError('Degenerate face')
    if abs(_dot(normal,_sub(xyz[3],xyz[0])))/nsize > epsilon*span:
        raise ValueError('Nonplanar face')
    for i in range(4):
        turn=_cross(_sub(xyz[(i+1)%4],xyz[i]),_sub(xyz[(i+2)%4],xyz[(i+1)%4]))
        if _dot(turn,normal) <= epsilon*nsize*nsize:
            raise ValueError('Crossed, concave or collapsed perimeter')
    if _norm(tuple(xyz[0][i]+xyz[2][i]-xyz[1][i]-xyz[3][i] for i in range(3))) > epsilon*span:
        raise ValueError('Non-affine quad; retain original triangles instead')
    uvspan=max(_norm(_sub(a,b)) for a in uv for b in uv)
    if not math.isfinite(uvspan):
        raise ValueError('UV arithmetic overflow')
    if _norm(tuple(uv[0][i]+uv[2][i]-uv[1][i]-uv[3][i] for i in range(2))) > epsilon*max(uvspan,1e-12):
        raise ValueError('Non-affine UV; retain original triangles instead')
    if reverse:
        order=[order[0]]+list(reversed(order[1:]))
    remap={old:new for new,old in enumerate(order)}
    out_triangles=[[remap[i] for i in tri] for tri in triangles]
    if reverse:
        out_triangles=[(t[0],t[2],t[1]) for t in out_triangles]
    return dict(order=order, xyzuv=[rows[i] for i in order],
                triangles=[list(t) for t in out_triangles], reverse=reverse,
                tolerance=epsilon, scope='Planar affine XYZUV topology only; no aesthetic or runtime pass')
