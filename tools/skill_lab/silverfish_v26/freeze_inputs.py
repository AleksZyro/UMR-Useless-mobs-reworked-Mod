"""Freeze actually read V26 inputs before model authorship; isolated evidence only."""
import base64
from datetime import datetime,timezone
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012'
TARGET=BASE.parent/'icefire-v26-body-profile-20261013'
ASAR=Path('C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar')
PLUGIN=Path('C:/Users/Andrin/AppData/Roaming/Blockbench/plugins/geckolib.js')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2)


def viewed_paths():
    files=[ROOT/'Modelle/Exports/corrupted_silverfish_v2/concept/corrupted_silverfish_concept_v2.png',ROOT/'Modelle/Exports/corrupted_silverfish_v5/tripo_input/right.png']
    files += [BASE/'model/renders-geckolib-cpu-v02'/f'rest-clay-{view}.png' for view in ['front','left','right','rear','top','underside','perspective']]
    files += [BASE/'model/renders-unlit-v01'/f'rest-unlit-{view}.png' for view in ['right','perspective','front','top']]
    corpus=ROOT/'docs/research/iceandfire-corpus-20261011'
    for directory,prefix,mode,view in [('myrmex-worker-assembled-anchor','worker-desert-constructor-rest','clay','right'),('myrmex-worker-assembled-anchor','worker-desert-constructor-rest','clay','perspective'),('myrmex-worker-assembled-anchor','worker-desert-constructor-rest','unlit','right'),('dread-scuttler-source-anchor','dread-scuttler-constructor-rest','clay','right'),('dread-scuttler-source-anchor','dread-scuttler-constructor-rest','clay','perspective'),('dread-scuttler-source-anchor','dread-scuttler-constructor-rest','unlit','perspective')]:
        files.append(corpus/directory/'renders-v01'/f'{prefix}-{mode}-{view}.png')
    return files


def main():
    assert not TARGET.exists(),'Never overwrite a candidate'
    assert sha(BASE/'model/silverfish-study.bbmodel')=='8983507581ab08c44bd2b9b7df50cea4cc39208978f34552c156d05511f9dedc'
    skill=Path('C:/Users/Andrin/.codex/skills')
    umr=Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills')
    paths=[ROOT/'AGENTS.md',ROOT/'.agents/skills/umr-project-truth/SKILL.md',ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md']
    paths += [skill/name/'SKILL.md' for name in ['tool-aware-workflow','tool-router','german-umlauts','icefire-creature-modeling']]
    paths += [skill/'icefire-creature-modeling/references/corpus-patterns.md',skill/'icefire-creature-modeling/scripts/audit_bbmodel.py']
    paths += [umr/name/'SKILL.md' for name in ['umr-reference-review','umr-model-build','umr-rig-animation']]
    paths += [BASE/rel for rel in ['model/silverfish-study.bbmodel','model/silverfish-study-checker.bbmodel','surface/silverfish-study.png','surface/silverfish-study-checker.png','manifest.json','evidence/root-review-v01.md','evidence/warm-review-v01.md','evidence/source-construction-v01.json','evidence/renders-geckolib-cpu-v02-report.json','evidence/geckolib-render-math-v03.json']]
    paths += [ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v03-profile-20261011/evidence/reference-ledger.md']
    paths += [ROOT/'tools/visual_qa'/name for name in ['blockbench_cube_uv_oracle.mjs','blockbench_geckolib_export.mjs']]
    paths += [ROOT/'tools/icefire_study/render_silverfish.py']
    corpus=ROOT/'docs/research/iceandfire-corpus-20261011'
    paths += [corpus/'myrmex-worker-assembled-anchor/review-v01.md',corpus/'dread-scuttler-source-anchor/root-assembled-review-v01.md']
    paths += viewed_paths()
    files=[]
    for path in paths:
        raw=path.read_bytes()
        files.append({'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'base64':base64.b64encode(raw).decode()})
    protected=sorted(p for p in (ROOT/'src/main').rglob('*') if p.is_file())
    protected += sorted(p for p in BASE.rglob('*') if p.is_file())
    protected += sorted(p for p in (ROOT/'Modelle/Exports/umr-studio/skill-eval-cavebird/independent-v01-20261012').rglob('*') if p.is_file())
    guards=[{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} for p in protected]
    inspection=subprocess.run(['python','plugins/umr-studio/scripts/umr_studio.py','inspect','--json'],cwd=ROOT,text=True,capture_output=True,check=True)
    evidence=TARGET/'evidence';evidence.mkdir(parents=True,exist_ok=False)
    installed=[]
    for path in [ASAR,PLUGIN]:
        raw=path.read_bytes()
        dest=evidence/(path.name+'.readtime.gz')
        with dest.open('xb') as stream:stream.write(gzip.compress(raw,mtime=0))
        installed.append({'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'exact_raw_snapshot_gzip':str(dest),'snapshot_sha256':sha(dest)})
    save(evidence/'readtime-freeze-v01.json',{'schema':'silverfish.v26.readtime.v1','at':datetime.now(timezone.utc).isoformat(),'skill_revision':'0.14 experimental','state_read_boundary':'Own full current V295/V25 prefixes through V294 marker, complete state589fb8...74ddc9 bytes preserved; older suffix bound to historical Main full-read coverage, not own new full read','files':files,'installed_exporter_bytes':installed,'original_file_guards':guards,'no_V26_source_or_geometry_authored_before_this_freeze':True})
    save(evidence/'project-inspection-v01.json',json.loads(inspection.stdout))
    print(json.dumps({'target':str(TARGET),'raw_inputs_frozen':len(files),'personally_viewed_input_images':len(viewed_paths()),'installed_raw_snapshots':2,'original_files_guarded':len(guards),'truth':json.loads(inspection.stdout)['truth']}))


if __name__=='__main__':main()
