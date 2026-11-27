"""Pure host-Python import-prefix regression; no bpy/producer or model edit."""
import hashlib
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
folder = Path(__file__).resolve().parent
base_path = [p for p in sys.path if Path(p or '.').resolve() != folder]
results = []
for name in ('study.py','study_v2.py'):
    for module in ('s2_geometry','context_v3','render_export','geometry'):
        sys.modules.pop(module,None)
    sys.path[:] = base_path
    path = folder/name
    namespace = {'__file__':str(path),'__name__':'source_import_prefix_probe'}
    prefix = path.read_text(encoding='utf8').split('TARGET = ',1)[0]
    try:
        exec(compile(prefix,str(path),'exec'),namespace)
    except ModuleNotFoundError as error:
        assert name=='study.py' and error.name=='s2_geometry'
        results.append({'source':name,'outcome':'expected_rejected','module':error.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    else:
        assert name=='study_v2.py'
        assert namespace['geom'].source()['source_budget']['vertices']==12
        results.append({'source':name,'outcome':'imported','sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
assert 'bpy' not in sys.modules
value = {'scope':'Host Python exact prefix import test without own script directory; not a Blender/backend pass',
         'v1_expected_missing_s2_geometry':results[0]['outcome']=='expected_rejected',
         'v2_prefix_imported_without_seed_script_dir':results[1]['outcome']=='imported',
         'seed_has_script_dir':False,'results':results,'bpy_imported':False,'producer_started':False}
target = folder.parents[2]/'Modelle/Exports/umr-studio/corrupted-silverfish/s2-proof-v01-20261013/e/import-probe-v2.json'
with target.open('x',encoding='utf8') as stream:
    json.dump(value,stream,ensure_ascii=False,indent=2)
print('SOURCE_IMPORT_REGRESSION_DONE: V01 rejected/V02 imported; no bpy/producer')
