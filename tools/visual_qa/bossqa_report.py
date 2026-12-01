"""Summarise a BossFightQa run: python tools/visual_qa/bossqa_report.py run/bossqa/<boss>

Reads <dir>/bossqa.log (BOSSQA_ lines) and the screenshots in <dir>, writes <dir>/report.txt
(phases, abilities started per phase, damage/knockback/effects on the player, jumps, fast player
movement, stranded result) and <dir>/sheet.png (screenshots on a grid, labelled with fight tick).
"""
from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageDraw


def kv(line: str) -> dict[str, str]:
    return dict(re.findall(r"(\w+)=(\S+)", line))


def main(folder: Path) -> None:
    lines = (folder / "bossqa.log").read_text(encoding="utf-8", errors="replace").splitlines()
    out: list[str] = []
    phase_first: dict[str, int] = {}
    started: dict[str, Counter] = defaultdict(Counter)
    damage: dict[str, list[float]] = defaultdict(list)
    lethal = 0
    knock = []
    effects = Counter()
    jumps = []
    fast = []
    hp_last = ""
    for line in lines:
        body = line[line.find("BOSSQA_"):]
        tag = body.split()[0]
        d = kv(body)
        t = int(d.get("t", "-1")) if d.get("t", "-1").lstrip("-").isdigit() else -1
        if tag == "BOSSQA_SETUP":
            out.append(body)
        elif tag == "BOSSQA_STATUS":
            ph = d.get("phase", "?")
            phase_first.setdefault(ph, t)
            hp_last = d.get("hp", "")
        elif tag == "BOSSQA_STATE":
            ph = d.get("phase", "?")
            for name, value in re.findall(r"(\w+)=(\S+)", body):
                if name in ("t", "phase"):
                    continue
                if value.startswith("ON(") or (value not in ("off", "false", "NONE", "none", "0")):
                    started[ph][f"{name}={value.split('(')[0]}"] += 1
        elif tag == "BOSSQA_PLAYER_DAMAGE":
            damage[f"{d.get('type')} by {d.get('by')}/{d.get('direct')}"].append(float(d.get("amount", 0)))
            lethal += "LETHAL" in body
        elif tag == "BOSSQA_PLAYER_KNOCKBACK":
            knock.append(float(d.get("strength", 0)))
        elif tag == "BOSSQA_PLAYER_EFFECT":
            effects[d.get("effect", "?")] += 1
        elif tag == "BOSSQA_JUMP":
            jumps.append((t, d.get("d")))
        elif tag == "BOSSQA_PLAYER_FAST":
            fast.append((t, d.get("speed")))
        elif tag in ("BOSSQA_STRANDED_RESULT", "BOSSQA_DEAD", "BOSSQA_TIMEOUT", "BOSSQA_DONE", "BOSSQA_FAILED"):
            out.append(body)
    out.append(f"phases first seen (tick): {phase_first}   last hp: {hp_last}")
    for ph, counter in started.items():
        out.append(f"[phase {ph}] " + ", ".join(f"{k} x{v}" for k, v in sorted(counter.items())))
    total = sum(sum(v) for v in damage.values())
    out.append(f"player damage total={total:.1f} hits={sum(len(v) for v in damage.values())} lethal_capped={lethal}")
    for k, v in sorted(damage.items(), key=lambda kv_: -sum(kv_[1])):
        out.append(f"  {k}: {len(v)} hits, sum {sum(v):.1f}, max {max(v):.1f}")
    out.append(f"knockbacks={len(knock)} max_strength={max(knock) if knock else 0:.2f}")
    out.append(f"effects: {dict(effects)}")
    out.append(f"boss jumps >3 blocks/tick: {len(jumps)} {jumps[:12]}")
    out.append(f"player fast movement ticks: {len(fast)} first {fast[:8]}")
    (folder / "report.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))

    shots = sorted(folder.glob("umr-bossqa-*.png"))
    if shots:
        n = min(30, len(shots))
        pick = [shots[round(i * (len(shots) - 1) / max(1, n - 1))] for i in range(n)]  # evenly over the fight
        w, h = 320, 180
        cols = 6
        rows = (len(pick) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * w, rows * h), (20, 20, 20))
        draw = ImageDraw.Draw(sheet)
        for i, p in enumerate(pick):
            with Image.open(p) as im:
                sheet.paste(im.convert("RGB").resize((w, h)), ((i % cols) * w, (i // cols) * h))
            draw.text(((i % cols) * w + 4, (i // cols) * h + 4), p.stem.split("-")[-1], fill=(255, 255, 0))
        sheet.save(folder / "sheet.png")
        print(f"sheet: {folder / 'sheet.png'} ({len(pick)} of {len(shots)} shots)")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
