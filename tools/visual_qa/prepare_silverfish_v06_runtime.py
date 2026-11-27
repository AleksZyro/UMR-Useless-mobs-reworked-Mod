"""Export the approved model unchanged, extract its PNG and measure authored bounds."""
import base64
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/mc-animation-v06-20261013'
OUT = ROOT / 'output/silverfish-integration-20261013'
SOURCE = CANDIDATE / 'model/silverfish-animated.bbmodel'


def main():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == '67d4c24a8edb36c5311e288b73b43e4d52c37523a8d318a86d23954914dadf2e'
    OUT.mkdir(exist_ok=False)
    subprocess.run(['C:/Program Files/nodejs/node.exe', str(ROOT/'tools/visual_qa/blockbench_geckolib_export.mjs'),
                    str(SOURCE), str(OUT/'silverfish_v06.geo.json'),
                    'C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar',
                    'C:/Users/Andrin/AppData/Roaming/Blockbench/plugins/geckolib.js'], check=True)
    doc = json.loads(SOURCE.read_text(encoding='utf8'))
    assert len(doc['textures']) == 1
    texture = doc['textures'][0]['source']
    assert texture.startswith('data:image/png;base64,')
    (OUT/'silverfish_v06.png').write_bytes(base64.b64decode(texture.split(',', 1)[1], validate=True))
    (OUT/'silverfish_v06.animation.json').write_bytes((CANDIDATE/'rig/silverfish.animation.json').read_bytes())
    oracle_path = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/geckolib-parity-v01.py'
    spec = importlib.util.spec_from_file_location('existing_parity', oracle_path)
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    oracle.self_test()
    groups, owners = {}, {}
    def visit(nodes, parent=None):
        for node in nodes:
            if isinstance(node, str): owners[node] = parent
            else:
                assert node.get('rotation', [0,0,0]) == [0,0,0]
                groups[node['name']] = dict(node, parent=parent)
                visit(node['children'], node['name'])
    visit(doc['outliner'])
    raw = {}
    for cube in doc['elements']:
        matrix = oracle.pivot_matrix(cube['origin'], cube.get('rotation', [0,0,0]))
        raw[cube['uuid']] = [oracle.point(matrix, p) for p in itertools.product(*zip(cube['from'],cube['to']))]
    result = {}
    for clip in doc['animations']:
        tracks = {}
        for animator in clip['animators'].values():
            channels = tracks.setdefault(animator['name'], {})
            for key in animator['keyframes']:
                assert key['interpolation'] == 'linear'
                channels.setdefault(key['channel'], []).append((key['time'], [float(key['data_points'][0][a]) for a in 'xyz']))
        points = {'all':[], 'head':[], 'tail':[], 'body':[]}
        for step in range(round(clip['length']*40)+1):
            matrices = {}
            for name, group in groups.items():
                values = {channel:oracle.sample(keys, step/40) for channel,keys in tracks.get(name, {}).items()}
                local = oracle.pivot_matrix(group['origin'], values.get('rotation',[0,0,0]), values.get('position',[0,0,0]))
                matrices[name] = oracle.multiply(matrices[group['parent']],local) if group['parent'] else local
            for cube in doc['elements']:
                owner = owners[cube['uuid']]
                region = 'head' if owner == 'head' or owner.startswith('mandible_') else 'tail' if owner in ('segment_4','segment_5','tail_tip') else 'body'
                transformed = [[v/16 for v in oracle.point(matrices[owner],p)] for p in raw[cube['uuid']]]
                points['all'].extend(transformed)
                points[region].extend(transformed)
        result[clip['name']] = {region:{'min':[min(p[a] for p in cloud) for a in range(3)],
                                            'max':[max(p[a] for p in cloud) for a in range(3)]}
                               for region,cloud in points.items()}
    report = {'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
              'scope':'authored cuboid FK samples at 0.025 seconds, blocks, not client pose proof',
              'bones':len(groups),'cubes':len(raw),'texture':doc['resolution'],'clips':result}
    (OUT/'author-bounds.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(json.dumps(report,indent=2))


if __name__ == '__main__': main()
