"""Create a raw, isolated delivery for an independent skill-use check."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'docs/research/iceandfire-corpus-20261011/renderer-channel-audit-20261013'
out=DATA/'delivery';out.mkdir()
for src,dst in [('nested.bbmodel','articulated.bbmodel'),('nested.geo.json','articulated.geo.json'),
                ('nested.animation.json','articulated.animation.json'),('nested-schedule.json','schedule.json')]:
    shutil.copyfile(DATA/src,out/dst)
report=json.loads((DATA/'nested-rendered.json').read_bytes())
# Retain a disclosed mutation outside the delivery; do not show its diagnosis to the user agent.
report['diagnostic_poses']['mixed-037']['render']['vertices_xyz_uv'][24][1]+=.0625
with (out/'rendered.json').open('x',encoding='utf8') as f:json.dump(report,f)
with (DATA/'delivery-mutation-record.json').open('x',encoding='utf8') as f:
    json.dump({'synthetic_negative_control':True,'alteration':'mixed-037 vertex24 model-render-block Y += 0.0625',
               'not_a_discovered_exporter_bug':True,'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir()}},f,indent=2)
