"""Exclusive before-adapter-authoring evidence; never starts a native process."""
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/icefire_study'))
from run_client_qa_v03 import protected, no_live_own_client

OUT = ROOT / 'docs/research/iceandfire-corpus-20261011/quad-adapter-study-v01-20261013'
PIN = '589fb8b625c8c1b7ad9f0e5f9f2d1cfe200c0a611a1343b8f64927c51074ddc9'


def record(path, scope):
    raw = path.read_bytes()
    return dict(path=str(path), sha256=hashlib.sha256(raw).hexdigest(),
                bytes=len(raw), base64=base64.b64encode(raw).decode('ascii'), scope=scope)


def main():
    if OUT.exists() or (Path(__file__).parent / 'indexed_quad.py').exists():
        raise FileExistsError('Freeze before adapter authoring; never replace evidence')
    state = ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md'
    if hashlib.sha256(state.read_bytes()).hexdigest() != PIN:
        raise ValueError('Read-time state changed; read the new prefix first')
    guards = protected()
    process = no_live_own_client()
    skills = Path('C:/Users/Andrin/.codex/skills')
    umr = Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills')
    instructions = [ROOT/'AGENTS.md', ROOT/'.agents/skills/umr-project-truth/SKILL.md']
    instructions += [skills/x/'SKILL.md' for x in ('tool-aware-workflow','tool-router',
        'german-umlauts','icefire-creature-modeling','source-driven-development',
        'debugging-and-error-recovery','minecraft-testing','minecraft-modding')]
    instructions += [skills/'.system/skill-creator/SKILL.md']
    instructions += [umr/x/'SKILL.md' for x in ('umr-reference-review','umr-model-build',
        'umr-texture-surface','umr-rig-animation','umr-visual-release-qa')]
    instructions += [skills/'icefire-creature-modeling/references'/x for x in (
        'corpus-patterns.md','surface-role-and-regression.md','articulated-feature-clearance.md')]
    bird = ROOT/'Modelle/Exports/umr-studio/skill-eval-cavebird/independent-v01-20261012'
    paths = instructions + [bird/'evidence'/x for x in ('official-face-index-proof-v01.json',
        'clay-v01-adapter-failure.md','surface-v01-render-v01.json','independent-review-v01.md')]
    paths += [state, Path(__file__)]
    OUT.mkdir(parents=True, exist_ok=False)
    data = dict(at=datetime.now(timezone.utc).isoformat(),
        phase='After freezer authorship and actual Root reads, before adapter/source/skill changes',
        no_adapter_authored=True, guard=guards, process_check=process,
        state_sha256=PIN,
        state_read_coverage='Prior whole Root historical coverage plus exact ECA5 suffix and personally read V295 prefix (17c0c4); hash rechecked in this turn, not a fresh historical reread',
        raw_inputs=[record(p, 'Instruction/source evidence preserved; oracle personally inspected for schema and first six-face XYZUV element, not every render-array value') for p in paths],
        purpose='Guard the observed crossed-face adapter defect; not style, rig, runtime or quality approval',
        skill_changed=False, native_processes_started=False, runtime_written=False)
    out = OUT/'before-adapter-authoring-v01.json'
    with out.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps(dict(status='BEFORE_QUAD_ADAPTER_AUTHORING_FROZEN',
        sha256=hashlib.sha256(out.read_bytes()).hexdigest(), guard=guards)))


if __name__ == '__main__':
    main()
