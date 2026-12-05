"""Freeze exact scoped bytes before an isolated manual model study; no runtime writes."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[3]
CANDIDATE = ROOT / 'Modelle/Exports/umr-studio/skill-eval-cavebird/independent-v01-20261012'
ANCHOR = ROOT / 'docs/research/iceandfire-corpus-20261011/cockatrice-assembled-anchor-v01-20261012'
SKILLS = Path('C:/Users/Andrin/.codex/skills')
PLUGIN = Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)


def main():
    assert not CANDIDATE.exists() and not ANCHOR.exists(), 'Never overwrite another study'
    state = ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md'
    assert digest(state) == 'eca5b820f57bbc558b69f14413fea2e66e956f1062709b1322982d513d4de6bb'
    paths = [ROOT/'AGENTS.md', ROOT/'.agents/skills/umr-project-truth/SKILL.md', state]
    paths += [SKILLS/name/'SKILL.md' for name in ['tool-aware-workflow', 'tool-router', 'german-umlauts', 'icefire-creature-modeling']]
    paths += [PLUGIN/name/'SKILL.md' for name in ['umr-reference-review', 'umr-model-build', 'umr-rig-animation', 'umr-texture-surface']]
    paths += [SKILLS/'icefire-creature-modeling/references/corpus-patterns.md', SKILLS/'icefire-creature-modeling/scripts/audit_bbmodel.py']
    corpus = ROOT/'docs/research/iceandfire-corpus-20261011'
    source = corpus/'source'
    paths += [source/'src/main/java/com/github/alexthe666/iceandfire/client/model/ModelCockatrice.java', source/'src/main/java/com/github/alexthe666/iceandfire/client/render/entity/RenderCockatrice.java']
    paths += sorted((source/'src/main/resources/assets/iceandfire/textures/models/cockatrice').glob('cockatrice_[01].png'))
    paths += [corpus/'myrmex-worker-assembled-anchor/citadel-source'/name for name in ['TabulaModelRenderUtils.java', 'AdvancedModelBox.java', 'BasicModelPart.java', 'provenance-v01.json']]
    paths += [corpus/'myrmex-worker-assembled-anchor/render_worker_anchor_v01.py']
    paths += [ROOT/'tools/visual_qa'/name for name in ['blockbench_geckolib_export.mjs', 'blockbench_animation_export.mjs', 'blockbench_cube_uv_oracle.mjs', 'blockbench_cuboid_oracle.mjs']]
    files = []
    for path in paths:
        raw = path.read_bytes()
        files.append({'path':str(path), 'bytes':len(raw), 'sha256':hashlib.sha256(raw).hexdigest(), 'base64':base64.b64encode(raw).decode(), 'personal_read_scope':'current V25 section only; older suffix bound to Main predecessor full-read coverage' if path==state else 'personally inspected instruction/source or original atlas reference bytes'})
    inspection = subprocess.run(['python', 'plugins/umr-studio/scripts/umr_studio.py', 'inspect', '--json'], cwd=ROOT, capture_output=True, text=True, check=True)
    parsed = json.loads(inspection.stdout)
    guard_paths = sorted(p for p in (ROOT/'src/main').rglob('*') if p.is_file())
    # Existing relevant study files are read-only guard targets, not construction inputs.
    guard_paths += sorted(p for p in (ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish').rglob('*') if p.is_file())
    guards = [{'path':str(p), 'bytes':p.stat().st_size, 'sha256':digest(p)} for p in guard_paths]
    freeze = {'schema':'cavebird.readtime-freeze.v1','frozen_at':datetime.now(timezone.utc).isoformat(), 'skill_revision':'0.14 experimental', 'icefire_commit':'0526aad94119b705a86207623481b087c4d052ca','citadel_commit':'08b113d1123ad5190c5750ff608bb24fa2e2c69e','state_read_boundary':'V25 personally read completely; historical Main full-read coverage is historical and not this agent personal read','files':files,'no_model_authored_before_freeze':True,'runtime_guard':guards}
    save_new(CANDIDATE/'evidence/readtime-freeze-v01.json',freeze)
    save_new(CANDIDATE/'evidence/project-inspection-v01.json',parsed)
    save_new(ANCHOR/'readtime-freeze-v01.json',freeze)
    print(json.dumps({'freeze':str(CANDIDATE/'evidence/readtime-freeze-v01.json'),'inputs':len(files),'protected_existing_files':len(guards),'truth':parsed['truth']}))


if __name__ == '__main__':
    main()
