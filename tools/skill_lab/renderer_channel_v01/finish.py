"""Record evidence and protected-input differences without rewriting history."""
import ast
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'docs/research/iceandfire-corpus-20261011/renderer-channel-audit-20261013'
PREV=DATA.parent/'skill-revisions/v19-review/icefire-creature-modeling'
SKILL=DATA.parent/'skill-revisions/v20-review/icefire-creature-modeling'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    changes=[];records=json.loads((DATA/'input-record.json').read_bytes())
    for r in records:
        assert sha(DATA/r['copy'])==r['sha256']
        current=sha(Path(r['path']))
        if current!=r['sha256']:changes.append({**r,'current_sha256':current})
    assert all('.system' in r['path'] and r['path'].endswith('skill-creator\\SKILL.md') for r in changes),changes
    for i,r in enumerate(changes):
        target=DATA/f'external-skill-creator-observed-{i}.md';assert not target.exists();shutil.copyfile(r['path'],target)
    assert (SKILL/'scripts/audit_rendered_channels.py').read_bytes()==(ROOT/'tools/skill_lab/renderer_channel_v01/audit_rendered_channels.py').read_bytes()
    for p in PREV.rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts and p.name!='SKILL.md':
            assert p.read_bytes()==(SKILL/p.relative_to(PREV)).read_bytes()
    body=(SKILL/'SKILL.md').read_text(encoding='utf8')
    assert body.split('---',2)[1]==(PREV/'SKILL.md').read_text(encoding='utf8').split('---',2)[1]
    assert len(body.splitlines())<500
    for target in re.findall(r'\]\(([^)]+)\)',body):
        if '://' not in target:assert (SKILL/target).is_file(),target
    for p in (SKILL/'scripts').glob('*.py'):ast.parse(p.read_text(encoding='utf8'))
    for name in ('nested','silverfish'):
        actual=json.loads((DATA/f'{name}-rendered.json').read_bytes())
        assert sha(Path(actual['geckolib_jar']))==actual['geckolib_jar_sha256']
    renders=json.loads((DATA/'render-report.json').read_bytes())
    from PIL import Image
    for r in renders:
        p=ROOT/r['path'];assert sha(p)==r['sha256']
        with Image.open(p) as image:image.load();assert image.size==(512,512)
    results={'input_count':len(records),'unchanged_inputs':len(records)-len(changes),'external_changes':changes,
        'snapshot_semantics':'guard-time file bytes; do not infer historical instruction read bytes from a later snapshot',
        'runtime_model_texture_clips_entity_and_custom_fx_unchanged':True,
        'official_validator':'not completed: missing PyYAML; no installation',
        'skill_structural_checks':'links, frontmatter, compatible unchanged UI, Python AST, helper byte equality passed',
        'installed_icefire_skill_changed':False,'runtime_promotion':False,'new_client_run':False,
        'viewed_images':[r['path'] for r in renders],
        'artifacts':{str(p.relative_to(ROOT)):sha(p) for p in DATA.rglob('*') if p.is_file() and '__pycache__' not in p.parts},
        'skill_files':{str(p.relative_to(SKILL)):sha(p) for p in SKILL.rglob('*') if p.is_file() and '__pycache__' not in p.parts},
        'open':['live controller transitions/reset/hold', 'moving client natural gait','GPU normals/shading',
                'game performance','generalised independent creature generation','complete source runtime coverage']}
    with (DATA/'integrity-and-results.json').open('x',encoding='utf8') as f:json.dump(results,f,indent=2)
    print('RENDERED_CHANNEL_INTEGRITY_PASS',results['unchanged_inputs'],'unchanged',len(changes),'external skill delta',len(renders),'decoded images')

if __name__=='__main__':main()
