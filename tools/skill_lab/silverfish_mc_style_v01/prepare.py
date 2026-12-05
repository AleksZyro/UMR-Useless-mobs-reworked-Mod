"""Prepare one isolated cuboid/pixel-style atlas study; no runtime writes."""
from datetime import datetime, timezone
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from optimize_atlas import compact, png, source_image

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-style-v01-20261013'
BASE = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v26-body-profile-20261013'
CORPUS = ROOT/'docs/research/iceandfire-corpus-20261011'
SKILL = CORPUS/'skill-revisions/v17-review/icefire-creature-modeling'
SOURCE = BASE/'model/source-v02/silverfish-study.bbmodel'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)


def main():
    assert not OUT.exists(), 'Never overwrite a candidate'
    assert sha(SOURCE) == 'e0426d8a057c6644faf10565cb1608f2a2dcd085bf061001305e2151222852da'
    assert sha(ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md') == '9afc78daabbaf8a0394084f1a84e9d3b6d1c7f4ee7b61575c5f6b023d07f1449', 'Read changed state first'
    files = [SOURCE, BASE/'evidence/v26-official-source-oracle-v02.json',
             BASE/'model/n4/render-report.json', ROOT/'AGENTS.md', ROOT/'.agents/skills/umr-project-truth/SKILL.md',
             SKILL/'SKILL.md', SKILL/'references/corpus-patterns.md', SKILL/'references/surface-role-and-regression.md',
             SKILL/'references/serial-surfaces-and-alpha.md', SKILL/'scripts/paint_semantic_atlas.py',
             ROOT/'tools/skill_lab/silverfish_v26/editor_source_oracle.mjs',
             ROOT/'tools/visual_qa/blockbench_cube_uv_oracle.mjs', Path(__file__), Path(__file__).with_name('optimize_atlas.py'),
             CORPUS/'myrmex-worker-assembled-anchor/assembled-anchor-v01.json',
             CORPUS/'source/src/main/java/com/github/alexthe666/iceandfire/client/model/ModelMyrmexWorker.java',
             CORPUS/'source/src/main/resources/assets/iceandfire/textures/models/myrmex/myrmex_desert_worker.png',
             CORPUS/'source/src/main/resources/assets/iceandfire/textures/models/deathworm/deathworm_yellow.png']
    for name in ('tool-aware-workflow', 'tool-router', 'german-umlauts'):
        files.append(Path('C:/Users/Andrin/.codex/skills')/name/'SKILL.md')
    for name in ('umr-model-build', 'umr-reference-review', 'umr-texture-surface'):
        files.append(Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills')/name/'SKILL.md')
    files.append(Path('C:/Users/Andrin/.codex/skills/.system/skill-creator/SKILL.md'))
    for rel in ('corrupted_silverfish_v2/concept/corrupted_silverfish_concept_v2.png', 'corrupted_silverfish_v5/tripo_input/right.png'):
        files.append(ROOT/'Modelle/Exports'/rel)
    guards = [{'path': str(p), 'sha256': sha(p)} for p in sorted((ROOT/'src/main').rglob('*')) if p.is_file()]
    inputs = [{'path': str(p), 'sha256': sha(p), 'bytes': p.stat().st_size} for p in files]
    inspect = subprocess.run([sys.executable, 'plugins/umr-studio/scripts/umr_studio.py', 'inspect', '--json'], cwd=ROOT, capture_output=True, text=True, check=True)
    document = json.loads(SOURCE.read_text(encoding='utf8'))
    result, atlas, report = compact(document)
    init = subprocess.run([sys.executable, 'plugins/umr-studio/scripts/umr_studio.py', 'init-candidate', '--mob', 'corrupted-silverfish', '--name', OUT.name,
                           '--reference', 'Modelle/Exports/corrupted_silverfish_v2/concept/corrupted_silverfish_concept_v2.png', '--generator', 'manual'],
                          cwd=ROOT, capture_output=True, text=True, check=True)
    evidence = OUT/'evidence'
    evidence.mkdir(exist_ok=True)
    save(evidence/'project-inspection.json', json.loads(inspect.stdout))
    save(evidence/'init-result.json', json.loads(init.stdout))
    save(evidence/'input-binding.json', {'created_at': datetime.now(timezone.utc).isoformat(), 'inputs': inputs, 'runtime_guard': guards,
        'project_state_sha256': sha(ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md'),
        'style_request': 'Minecraft cuboids and pixel-painted atlas, Ice and Fire inspiration; all front/rear spikes retained',
        'scope': 'Own cuboid V26 atlas-only technical control. Not new geometry; not latest native Hip-fit rig; no new aesthetic or animation approval.'})
    for name, raw in [('source.bbmodel', SOURCE.read_bytes()), ('source-atlas.png', source_image(document)[1]), ('compact-atlas.png', png(atlas))]:
        path = OUT/'model'/name
        path.parent.mkdir(exist_ok=True)
        with path.open('xb') as stream:
            stream.write(raw)
    save(OUT/'model/silverfish-compact.bbmodel', result)
    report['source_bbmodel_sha256'] = sha(SOURCE)
    report['output_bbmodel_sha256'] = sha(OUT/'model/silverfish-compact.bbmodel')
    report['source_cuboids'] = len(document['elements'])
    report['source_quads'] = len(document['elements'])*6
    report['preserved_crystal_parts'] = [c['uuid'] for c in document['elements'] if c['material_role'] == 'crystal']
    assert len(report['preserved_crystal_parts']) == 29
    for entry in inputs+guards:
        assert sha(entry['path']) == entry['sha256'], 'Read-only input/runtime changed'
    save(evidence/'atlas-report.json', report)
    print(json.dumps({'candidate': str(OUT), 'input': report['input_atlas_size'], 'output': report['output_atlas_size'],
                      'faces': report['face_count'], 'unique_blocks': report['unique_blocks'], 'gutter_area': report['allocated_gutter_area'],
                      'runtime_files_unchanged': len(guards), 'all_29_crystal_parts_preserved': True}))


if __name__ == '__main__':
    main()
