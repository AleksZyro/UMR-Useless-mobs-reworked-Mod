"""Clip timing audit for every Blockbench-toolkit mob (same rules as test_mob_animation_naturalness).

* looping clips: every keyed channel ends exactly at animation_length and its last key equals the first
  (no freeze mid-loop, no pop at the seam);
* one-shot actions (not death): every channel ends at animation_length and returns to its first pose;
* transition clips (``*_intro``, ``*_end``: chained by the entity with thenPlay -> thenLoop, e.g. the
  axolotl's play_dead_intro / play_dead_end) go from one state's pose to another's by design: only
  their end times are checked.
Usage: python tools/blockbench/audit_clip_timing.py [mob_id ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ANIM = ROOT / "src/main/resources/assets/usless_mobs/animations"
MOBS = Path(__file__).resolve().parent / "mobs"


def check(path: Path) -> list[str]:
    out = []
    for clip_name, clip in json.loads(path.read_text(encoding="utf-8"))["animations"].items():
        loop = clip.get("loop") is True
        if not loop and clip_name.endswith(".death"):
            continue
        transition = not loop and clip_name.endswith(("_intro", "_end"))
        length = float(clip["animation_length"])
        for bone, chans in clip.get("bones", {}).items():
            for ch in ("position", "rotation", "scale"):
                keys = chans.get(ch)
                if not isinstance(keys, dict) or "vector" in keys or len(keys) < 2:
                    continue
                frames = sorted((float(t), v) for t, v in keys.items())
                if abs(frames[-1][0] - length) > 1e-6:
                    out.append(f"{path.stem} {clip_name.rsplit('.', 1)[1]}.{bone}.{ch}: ends {frames[-1][0]} != {length}")
                elif not transition and any(abs(float(a) - float(b)) % 360 > 0.01 and 360 - abs(float(a) - float(b)) % 360 > 0.01
                         for a, b in zip(frames[0][1], frames[-1][1])):  # whole turns count as closed
                    out.append(f"{path.stem} {clip_name.rsplit('.', 1)[1]}.{bone}.{ch}: {frames[0][1]} -> {frames[-1][1]}")
    return out


def main() -> int:
    ids = sys.argv[1:] or sorted(p.stem for p in MOBS.glob("*.py") if not p.stem.startswith("_"))
    hits = []
    for mob in ids:
        path = ANIM / f"{mob}.animation.json"
        if path.is_file():
            hits += check(path)
    print("\n".join(hits) or "all clip tracks close cleanly")
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
