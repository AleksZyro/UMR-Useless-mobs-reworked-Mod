"""Freeze inputs and construct isolated sequential-controller requests."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'docs/research/iceandfire-corpus-20261011/controller-state-audit-20261013'
PRIOR = DATA.parent / 'renderer-channel-audit-20261013'
ENTITY = ROOT / 'src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedSilverfishEntity.java'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(name, content):
    with (DATA / name).open('x', encoding='utf8') as handle:
        handle.write(content if isinstance(content, str) else json.dumps(content, indent=2))


def method(source):
    start = source.index('    public void registerControllers(')
    opening = source.index('{', start)
    depth = 1
    cursor = opening + 1
    while depth:
        depth += (source[cursor] == '{') - (source[cursor] == '}')
        cursor += 1
    return source[start:cursor]


def run(name, end, events, captures=()):
    return {'name': name, 'end_tick': end, 'step': .25, 'events': events, 'capture_ticks': list(captures)}


def main():
    DATA.mkdir(exist_ok=False)
    (DATA / 'inputs').mkdir()
    paths = [Path(item['path']) for item in json.loads((PRIOR / 'input-record.json').read_bytes())]
    paths += [ROOT / 'tools/visual_qa/GeckoLibControllerProbe.java',
              ROOT / 'tools/visual_qa/geckolib-controller-probe.gradle', Path(__file__)]
    skill = DATA.parent / 'skill-revisions/v20-review/icefire-creature-modeling'
    paths += [skill / 'SKILL.md', skill / 'references/channel-and-loop-evidence.md',
              skill / 'references/rendered-channel-calibration.md']
    gecko = Path('C:/Users/Andrin/AppData/Roaming/minecraft-dev-mcp/decompiled-mods/geckolib/4.8.4-umr-mapped/mojmap')
    paths += [gecko / f'software/bernie/geckolib/core/animation/{name}.java'
              for name in ('AnimationProcessor', 'AnimationController', 'AnimatableManager')]
    records = []
    for index, path in enumerate(dict.fromkeys(paths)):
        data = path.read_bytes()
        copy = Path('inputs') / f'{index:02d}-{path.name}'
        with (DATA / copy).open('xb') as handle:
            handle.write(data)
        records.append({'path': str(path), 'copy': str(copy), 'sha256': sha(data)})
    write('inputs.json', records)
    source = ENTITY.read_text(encoding='utf8')
    constants = re.findall(r'^    (?:public|private) static final (?:double WALK_ANIMATION_SPEED|RawAnimation \w+_ANIM) = .*;$', source, re.M)
    assert len(constants) == 6
    exact_method = method(source)
    fixture = ('import software.bernie.geckolib.core.animation.*;\n'
               'import software.bernie.geckolib.core.object.PlayState;\n'
               '/** Exact source controller registration, test actor substitutes entity inputs only. */\n'
               'public final class SilverfishControllerFixture extends GeckoLibControllerProbe.Actor {\n'
               + '\n'.join(constants) + '\n    @Override\n' + exact_method + '\n}\n')
    write('SilverfishControllerFixture.java', fixture)
    write('source-binding.json', {'entity_sha256': sha(ENTITY.read_bytes()),
          'registration_utf8_lf_sha256': sha(exact_method.encode()),
          'constants_utf8_lf_sha256': sha('\n'.join(constants).encode()),
          'fixture_sha256': sha(fixture.encode()),
          'boundary': 'Copied exact registration/constants; actor moving/dead/trigger inputs and monotonic clock are injected. No entity, network, world or GeoModel.handleAnimations execution.'})
    prefix = 'animation.channel_fixture.'
    calibration = [
        run('once_reset_reentry', 70, [{'tick': 0, 'selected': prefix+'once'},
            {'tick': 35, 'force_reset': True}, {'tick': 60, 'selected': None}], [0, 12, 28, 47, 68]),
        run('loop_stop', 62, [{'tick': 0, 'selected': prefix+'loop'}, {'tick': 52, 'selected': None}], [13, 33, 62]),
        run('hold_interrupt_reset', 76, [{'tick': 0, 'selected': prefix+'hold'},
            {'tick': 42, 'selected': prefix+'once'}, {'tick': 56, 'selected': None}], [22, 40, 50, 70]),
    ]
    silverfish = [
        run('locomotion', 120, [{'tick': 0, 'moving': False}, {'tick': 12, 'moving': True},
            {'tick': 60, 'moving': False}, {'tick': 80, 'moving': True}, {'tick': 100, 'moving': False}], [0, 18, 59, 65, 90, 115]),
        run('combat', 104, [{'tick': 0, 'moving': True}, {'tick': 12, 'trigger': 'attack'},
            {'tick': 32, 'trigger': 'hurt'}, {'tick': 42, 'trigger': 'attack'}, {'tick': 46, 'trigger': 'hurt'},
            {'tick': 60, 'dead': True, 'trigger': 'death'}], [15, 18, 33, 44, 47, 72, 85, 100]),
        run('hurt_retrigger', 48, [{'tick': 0, 'moving': True}, {'tick': 12, 'trigger': 'hurt'},
            {'tick': 13, 'trigger': 'hurt'}, {'tick': 24, 'trigger': 'hurt'}]),
        run('death_delayed_trigger', 56, [{'tick': 0, 'moving': True}, {'tick': 12, 'trigger': 'attack'},
            {'tick': 14, 'dead': True}, {'tick': 16, 'trigger': 'death'}], [14, 15.75, 17, 40, 50]),
        run('death_without_trigger', 64, [{'tick': 0, 'moving': True}, {'tick': 12, 'trigger': 'attack'},
            {'tick': 14, 'dead': True}], [14, 20, 24, 40, 60]),
    ]
    write('fixture-plan.json', {'schema': 1, 'policy': 'fixture', 'runs': calibration})
    write('silverfish-plan.json', {'schema': 1, 'policy': 'silverfish', 'runs': silverfish})
    print('CONTROLLER_PREPARED', len(records), 'protected inputs', len(calibration)+len(silverfish), 'sequences')


if __name__ == '__main__':
    main()
