"""Flag clips that probably restate a bone's rest rotation instead of an offset from it.

GeckoLib (and the bestiary viewer) add animation rotation to the bone's geo rotation, so a clip
that keys an arm resting at -70 with [-70, 0, 0] actually poses it at -140. This audit reports
every bone with a non-zero rest rotation whose first keyframe in some clip is close to that rest.
Usage: python tools/blockbench/audit_rest_offsets.py [mob_id ...]
"""
from __future__ import annotations

import importlib
import pkgutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import mobs  # noqa: E402


def audit(mob_id: str) -> list[str]:
    spec = importlib.import_module(f"mobs.{mob_id}").SPEC
    if spec.get("clips_absolute"):
        return []
    rest = {b.name: b.rotation for b in spec["bones"]() if any(abs(v) >= 5 for v in b.rotation)}
    hits = []
    for clip_name, clip in spec["clips"]().items():
        for bone, ch in clip.get("bones", {}).items():
            if bone not in rest or "rotation" not in ch or not isinstance(ch["rotation"], dict):
                continue
            first = ch["rotation"][min(ch["rotation"], key=float)]
            if not isinstance(first, list):
                continue
            r = rest[bone]
            if all(abs(first[i] - r[i]) <= max(3.0, abs(r[i]) * 0.3) for i in range(3) if abs(r[i]) >= 5) \
                    and any(abs(r[i]) >= 5 and abs(first[i]) >= 5 for i in range(3)):
                hits.append(f"{mob_id}.{clip_name}.{bone}: rest {list(r)} first key {first}")
    return hits


def main() -> int:
    ids = sys.argv[1:] or [m.name for m in pkgutil.iter_modules(mobs.__path__) if not m.name.startswith("_")]
    hits = []
    for mob_id in ids:
        try:
            hits += audit(mob_id)
        except (AttributeError, KeyError):
            continue
    print("\n".join(hits) or "no doubled rest rotations")
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
