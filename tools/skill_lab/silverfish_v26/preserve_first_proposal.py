"""Preserve the first actual hypothesis code/source before the measured joint repair."""
import base64
from pathlib import Path
from freeze_inputs import TARGET,sha,save
paths=[Path(__file__).with_name('build_model.py'),TARGET/'model/silverfish-study.bbmodel',TARGET/'model/silverfish-study-checker.bbmodel',TARGET/'evidence/source-construction-v01.json']
save(TARGET/'evidence/first-proposal-before-revision2-v01.json',{'scope':'Actual first source/code bytes preserved before revised axial body connections; no render or form approval','files':[{'path':str(p),'sha256':sha(p),'base64':base64.b64encode(p.read_bytes()).decode()} for p in paths]})
print('FIRST_PROPOSAL_BYTES_PRESERVED')
