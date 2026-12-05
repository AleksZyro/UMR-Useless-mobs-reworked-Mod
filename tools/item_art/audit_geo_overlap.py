"""Find z-fighting in GeckoLib geo models: two cubes whose faces point the same way, lie (almost) in one plane and
overlap. That is where the game flickers or one part seems to cut into the other.

    python tools/item_art/audit_geo_overlap.py <model.geo.json> [...] [--eps 0.08]
Exit code 1 when a pair is found."""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys

import numpy as np


def rmat(r):
    x, y, z = (math.radians(a) for a in r)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def cube_faces(c, n=6):
    o, s = np.array(c["origin"], float), np.array(c["size"], float)
    inf = c.get("inflate", 0.0)
    lo, hi = o - inf, o + s + inf
    R = rmat(c.get("rotation", [0, 0, 0]))
    p = np.array(c.get("pivot", [0, 0, 0]), float)
    out = []
    for ax in range(3):
        for sign in (-1, 1):
            if s[ax] == 0 and sign == 1:
                continue
            others = [i for i in range(3) if i != ax]
            plane = hi[ax] if sign > 0 else lo[ax]
            pts = []
            for a in np.linspace(lo[others[0]], hi[others[0]], n + 2)[1:-1]:
                for b in np.linspace(lo[others[1]], hi[others[1]], n + 2)[1:-1]:
                    q = np.zeros(3)
                    q[ax], q[others[0]], q[others[1]] = plane, a, b
                    pts.append(R @ (q - p) + p)
            nrm = np.zeros(3)
            nrm[ax] = sign
            out.append((R @ nrm, np.array(pts), (lo, hi, R, p)))
    return out


def inside(q, box, tol=1e-3, skip_axis=None):
    lo, hi, R, p = box
    l = R.T @ (q - p) + p
    return np.all(l > lo - tol) and np.all(l < hi + tol)


def audit(path, eps=0.08):
    geo = json.load(open(path, encoding="utf-8"))
    cubes = []
    for bone in geo["minecraft:geometry"][0]["bones"]:
        for i, c in enumerate(bone.get("cubes", [])):
            cubes.append((f"{bone['name']}#{i}", c))
    faces = {k: cube_faces(c) for k, c in cubes}
    boxes = {k: faces[k][0][2] for k, _ in cubes}
    hits = []
    for (ka, a), (kb, b) in itertools.combinations(cubes, 2):
        for na, pa, ba in faces[ka]:
            for nb, pb, bb in faces[kb]:
                if na @ nb < 0.999:
                    continue
                d = abs((pa[0] - pb[0]) @ na)
                if d > eps:
                    continue
                # strictly inside (faces that only touch along an edge do not fight)
                shared = [q for q in pa if inside(q, bb, tol=-0.02)] + [q for q in pb if inside(q, ba, tol=-0.02)]
                # only what can be seen: points not buried inside a third cube
                visible = [q for q in shared
                           if not any(inside(q, boxes[kc], tol=-0.03) for kc in boxes if kc not in (ka, kb))]
                if visible:
                    hits.append((ka, kb, tuple(float(v) for v in np.round(na, 2)), round(float(d), 3)))
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--eps", type=float, default=0.08)
    a = ap.parse_args()
    bad = 0
    for path in a.paths:
        hits = audit(path, a.eps)
        bad += len(hits)
        print(f"{path}: {len(hits)} near-coplanar overlapping face pairs")
        for h in hits[:12]:
            print("   ", *h)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
