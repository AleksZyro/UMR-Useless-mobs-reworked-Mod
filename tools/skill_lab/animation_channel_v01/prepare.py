"""Freeze inspected inputs and create an isolated numeric export fixture, exclusively."""
import hashlib
import json
from pathlib import Path
import shutil
import uuid

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'docs/research/iceandfire-corpus-20261011/animation-channel-audit-20261013'
SKILL = ROOT / 'docs/research/iceandfire-corpus-20261011/skill-revisions/v18-review/icefire-creature-modeling'


def main():
    if OUT.exists():
        raise SystemExit('Never reuse an audit directory')
    paths = [
        SKILL / 'SKILL.md', SKILL / 'references/attachment-motion-regression.md',
        Path('C:/Users/Andrin/.codex/skills/icefire-creature-modeling/SKILL.md'),
        Path('C:/Users/Andrin/.codex/skills/.system/skill-creator/SKILL.md'),
        Path('C:/Users/Andrin/.codex/skills/.system/skill-creator/references/openai_yaml.md'),
        Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills/umr-rig-animation/SKILL.md'),
        ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md', ROOT / 'AGENTS.md',
        ROOT / 'tools/visual_qa/GeckoLibAnimationProbe.java',
        ROOT / 'tools/visual_qa/geckolib-export-probe.gradle',
        ROOT / 'tools/visual_qa/blockbench_animation_export.mjs',
        ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/mc-animation-v06-20261013/model/silverfish-animated.bbmodel',
        ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/mc-animation-v06-20261013/rig/silverfish.animation.json',
    ]
    OUT.mkdir()
    (OUT / 'inputs').mkdir()
    records = []
    for index, path in enumerate(paths):
        raw = path.read_bytes()
        dest = OUT / 'inputs' / f'{index:02d}-{path.name}'
        with dest.open('xb') as stream:
            stream.write(raw)
        records.append({'source': str(path), 'copy': dest.name, 'sha256': hashlib.sha256(raw).hexdigest()})
    with (OUT / 'input-record.json').open('x', encoding='utf8') as stream:
        json.dump(records, stream, indent=2)
    # Full read-only review baseline, not a new skill revision yet.
    shutil.copytree(SKILL, OUT / 'baseline-skill')
    parent, child = (str(uuid.uuid5(uuid.NAMESPACE_URL, 'umr-channel-fixture/' + n)) for n in ('parent', 'child'))
    doc = {'outliner': [{'name': 'parent', 'uuid': parent, 'children': [
        {'name': 'child', 'uuid': child, 'children': []}]}], 'animations': []}
    curves = {
        parent: {'rotation': [[0, 0, 0], [13, -7, 19], [-5, 11, 3]],
                 'position': [[0, 0, 0], [1.2, -.7, 2.3], [-.4, 1.6, -.9]]},
        child: {'rotation': [[0, 0, 0], [-17, 9, 4], [2, -3, 5]],
                'position': [[0, 0, 0], [-.8, 1.1, .3], [.4, -.2, 1.7]],
                'scale': [[1, 1, 1], [1.1, .9, 1.2], [.7, 1.3, .8]]},
    }
    for loop in ('once', 'loop', 'hold'):
        animation = {'name': 'animation.channel_fixture.' + loop, 'loop': loop, 'length': 1,
                     'snapping': 40, 'animators': {}}
        for bone, channels in curves.items():
            animator = {'name': 'parent' if bone == parent else 'child', 'type': 'bone', 'keyframes': []}
            for channel, points in channels.items():
                for time, point in zip((0, .5, 1), points):
                    animator['keyframes'].append({'channel': channel, 'time': time, 'interpolation': 'linear',
                        'easing': 'linear', 'data_points': [dict(zip('xyz', point))]})
            animation['animators'][bone] = animator
        doc['animations'].append(animation)
    with (OUT / 'asymmetric-channels.bbmodel').open('x', encoding='utf8') as stream:
        json.dump(doc, stream, indent=2)
    print('CHANNEL_AUDIT_INPUTS_FROZEN files=' + str(len(records)))


if __name__ == '__main__':
    main()
