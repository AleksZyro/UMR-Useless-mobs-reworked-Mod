"""Find z-fighting in the worn True Path armour: overlapping faces of two cubes that face the same way and lie in
(almost) the same plane, in player-model space (bone pivots of HumanoidModel). Run from the repo root:
    python tools/armor_graphics/audit_coplanar.py [--eps 0.2]
Exit code 1 when any pair is found."""
import argparse
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_true_path_worn as W  # noqa: E402

PIVOT = {"head": (0, 0, 0), "body": (0, 0, 0), "right_arm": (-5, 2, 0), "left_arm": (5, 2, 0),
         "right_leg": (-1.9, 12, 0), "left_leg": (1.9, 12, 0)}
NORMALS = {"west": (-1, 0, 0), "east": (1, 0, 0), "up": (0, -1, 0), "down": (0, 1, 0), "north": (0, 0, -1),
           "south": (0, 0, 1)}


def rmat(r):
    x, y, z = r
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def faces(c):
    x, y, z, w, h, d = c.box
    g = c.grow
    lo = np.array([x - g, y - g, z - g], float)
    hi = np.array([x + w + g, y + h + g, z + d + g], float)
    R = rmat(c.rot) if c.rot else np.eye(3)
    off = np.array(c.offset or (0, 0, 0), float) + np.array(PIVOT[c.bone], float)
    out = []
    for name, n in NORMALS.items():
        ax = int(np.argmax(np.abs(n)))
        o = [i for i in range(3) if i != ax]
        plane = hi[ax] if n[ax] > 0 else lo[ax]
        us = np.linspace(lo[o[0]], hi[o[0]], 7)[1:-1]
        vs = np.linspace(lo[o[1]], hi[o[1]], 7)[1:-1]
        pts = []
        for u in us:
            for v in vs:
                p = np.zeros(3)
                p[ax], p[o[0]], p[o[1]] = plane, u, v
                pts.append(R @ p + off)
        out.append((name, R @ np.array(n, float), np.array(pts), (lo, hi, R, off)))
    return out


def inside(p, box, eps):
    lo, hi, R, off = box
    q = R.T @ (p - off)
    return np.all(q > lo - eps) and np.all(q < hi + eps)


def audit(eps=0.2):
    b = W.build()
    hits = []
    for set_name, per_slot in b.slots.items():
        cubes = [(slot, c) for slot, cs in per_slot.items() for c in cs if slot != "CROWN"]
        fs = {id(c): faces(c) for _, c in cubes}
        for (sa, a), (sb, bb) in itertools.combinations(cubes, 2):
            for na, nva, pa, boxa in fs[id(a)]:
                for nb, nvb, pb, boxb in fs[id(bb)]:
                    if nva @ nvb < 0.999:
                        continue
                    dist = abs((pa[0] - pb[0]) @ nva)
                    if dist > eps:
                        continue
                    # a face point of a lying on b's face plane region, or vice versa
                    if any(inside(p, boxb, 0.01) for p in pa) or any(inside(p, boxa, 0.01) for p in pb):
                        hits.append((set_name, sa, a.name, sb, bb.name, na, round(float(dist), 3)))
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eps", type=float, default=0.2)
    hits = audit(ap.parse_args().eps)
    for h in hits:
        print("%-9s %-10s %-28s %-10s %-28s face=%-5s gap=%s" % h)
    print(f"{len(hits)} coplanar overlapping face pairs")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
