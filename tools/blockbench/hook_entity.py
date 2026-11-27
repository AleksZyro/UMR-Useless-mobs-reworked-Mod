"""Wire an existing UMR entity class to UmrBlockbenchMob (idempotent source patch).

Adds ``implements UmrBlockbenchMob``, the GeckoLib instance cache, ``umrAssetId``,
``umrAbilityClips``, optionally a velocity-based ``umrIsMoving`` (swimmers/fliers), and a
``this.triggerAnim(ACTION, "<clip>")`` call at the top of each named ability method.

Usage: python tools/blockbench/hook_entity.py <EntityClass> <asset_id> [--velocity]
       [--trigger method=clip ...]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENTITY_DIR = ROOT / "src/main/java/com/Momik/usless_mobs/entity"
IMPORTS = ("import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;",
           "import software.bernie.geckolib.util.GeckoLibUtil;")


def patch(source: str, cls: str, asset: str, velocity: bool, triggers: dict[str, str],
          after: dict[str, str] | None = None, no_auto_attack: bool = False) -> str:
    after = after or {}
    nl = "\r\n" if "\r\n" in source else "\n"
    if "UmrBlockbenchMob" not in source:
        m = re.search(rf"(class {cls}\s+extends\s+[\w.<>]+)(\s+implements\s+([^{{]+))?\s*\{{", source)
        if not m:
            raise ValueError(f"class header for {cls} not found")
        header = m.group(1) + (m.group(2) + ", UmrBlockbenchMob" if m.group(2) else " implements UmrBlockbenchMob") + " {"
        field = f"{nl}    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);"
        source = source[:m.start()] + header + field + source[m.end():]
        first_import = source.index("import ")
        missing = "".join(i + nl for i in IMPORTS if i not in source)
        source = source[:first_import] + missing + source[first_import:]
        clips = ", ".join(f'"{c}"' for c in dict.fromkeys(list(triggers.values()) + list(after.values())) if c != "attack")
        methods = [
            "",
            "    @Override",
            "    public String umrAssetId() {",
            f'        return "{asset}";',
            "    }",
        ]
        if no_auto_attack:
            methods += ["", "    @Override", "    public boolean umrAutoAttackAnimation() {",
                        "        return false; // attack is triggered at swing start below", "    }"]
        if clips:
            methods += ["", "    @Override", "    public String[] umrAbilityClips() {",
                        f"        return new String[] {{{clips}}};", "    }"]
        if velocity:
            methods += ["", "    @Override", "    public boolean umrIsMoving(boolean geckoMoving) {",
                        "        // Swimmers and fliers move by impulse; GeckoLib's limb-swing test stays false.",
                        "        return this.getDeltaMovement().lengthSqr() > 1.0E-4D;", "    }"]
        methods += ["", "    @Override", "    public AnimatableInstanceCache getAnimatableInstanceCache() {",
                    "        return this.geoCache;", "    }", ""]
        end = source.rstrip().rfind("}")
        source = source[:end].rstrip() + nl + nl.join(methods) + "}" + nl
    for method, clip_name in triggers.items():
        call = f'this.triggerAnim(UmrBlockbenchMob.ACTION, "{clip_name}");'
        m = re.search(rf"(?:private|public|protected)[^\n;{{]*\b{method}\s*\([^)]*\)\s*(?:throws [\w, ]+)?\{{", source)
        if not m:
            raise ValueError(f"method {method} not found in {cls}")
        body_start = m.end()
        if call not in source[body_start:body_start + 200]:
            source = source[:body_start] + f"{nl}        {call}" + source[body_start:]
    for statement, clip_name in after.items():
        call = f'this.triggerAnim(UmrBlockbenchMob.ACTION, "{clip_name}");'
        idx = source.find(statement)
        if idx < 0:
            raise ValueError(f"statement not found in {cls}: {statement}")
        end = idx + len(statement)
        if call not in source[end:end + 200]:
            indent = re.match(r"[ \t]*", source[source.rfind("\n", 0, idx) + 1:]).group(0)
            source = source[:end] + f"{nl}{indent}{call}" + source[end:]
    return source


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("cls")
    parser.add_argument("asset")
    parser.add_argument("--velocity", action="store_true")
    parser.add_argument("--trigger", action="append", default=[], help="method=clip")
    parser.add_argument("--after", action="append", default=[], help="statement=clip")
    parser.add_argument("--no-auto-attack", action="store_true")
    parser.add_argument("--path", type=Path)
    args = parser.parse_args(argv)
    path = args.path or ENTITY_DIR / f"{args.cls}.java"
    triggers = dict(t.split("=", 1) for t in args.trigger)
    after = dict(a.rsplit("=", 1) for a in args.after)
    raw = path.read_bytes().decode("utf-8")
    path.write_bytes(patch(raw, args.cls, args.asset, args.velocity, triggers, after, args.no_auto_attack).encode("utf-8"))
    print(f"patched {path.name}: asset={args.asset} triggers={triggers or '-'} velocity={args.velocity}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
