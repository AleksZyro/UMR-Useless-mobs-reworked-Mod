"""Read-only scoped controller observations, not a client/network or quality pass."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'docs/research/iceandfire-corpus-20261011/controller-state-audit-20261013'
PRIOR = DATA.parent / 'renderer-channel-audit-20261013'
CANDIDATE = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/mc-backplate-v07-20261013'


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def at(run, tick):
    return next(sample for sample in run['samples'] if sample['tick'] == tick)


def controller(sample, name):
    return next(item for item in sample['controllers'] if item['name'] == name)


def error(a, b):
    need(set(a) == set(b), 'Bone sets differ')
    return max(abs(x-y) for name in a for x, y in zip(a[name], b[name]))


def validate(actual, plan, geometry, animation, plan_path):
    need(actual['schema'] == 'geckolib_actual_controller_v1', 'Wrong schema')
    for key, path in [('geometry', geometry), ('animation', animation), ('plan', plan_path)]:
        need(actual['input_sha256'][key] == sha(path), 'Stale '+key)
    need(set(actual['runs']) == {run['name'] for run in plan['runs']}, 'Missing/extra runs')
    bones = {bone['name'] for bone in json.loads(geometry.read_bytes())['minecraft:geometry'][0]['bones']}
    count = 0
    for request in plan['runs']:
        run = actual['runs'][request['name']]
        need(run['request'] == request, 'Changed request')
        ticks = [i*request['step'] for i in range(round(request['end_tick']/request['step'])+1)]
        need([s['tick'] for s in run['samples']] == ticks, 'Incomplete/duplicate samples')
        need([e for s in run['samples'] for e in s['events']] == request['events'], 'Changed dispatch')
        need([s['tick'] for s in run['samples'] if 'render' in s] == request['capture_ticks'], 'Missing renders')
        for sample in run['samples']:
            need(set(sample['bones']) == bones, 'Missing bone')
            need(all(len(v) == 9 and all(type(n) in (int, float) and math.isfinite(n) for n in v)
                     for v in sample['bones'].values()), 'Nonfinite/wrong bone vector')
            expected = ['fixture'] if plan['policy'] == 'fixture' else ['movement', 'action']
            need([c['name'] for c in sample['controllers']] == expected, 'Controller order changed')
            for c in sample['controllers']:
                need(c['state'] in ('RUNNING', 'TRANSITIONING', 'STOPPED', 'PAUSED'), 'Unknown state')
                need(math.isfinite(c['speed']) and c['speed'] > 0 and math.isfinite(c['tickOffset']), 'Invalid clock')
            count += 1
    return count


def source_tracks(source):
    doc = json.loads(source.read_bytes())
    clips = {}
    for clip in doc['animations']:
        tracks = {}
        for track in clip['animators'].values():
            channels = {}
            for key in track['keyframes']:
                need(key['interpolation'] == 'linear' and len(key['data_points']) == 1, 'Unsupported key')
                values = [key['data_points'][0][axis] for axis in 'xyz']
                need(all(type(v) in (int, float) and math.isfinite(v) for v in values), 'Nonnumeric key')
                channels.setdefault(key['channel'], []).append((key['time'], values))
            tracks[track['name']] = {key: sorted(values) for key, values in channels.items()}
        clips[clip['name']] = (clip['length'], tracks)
    return clips


def interpolate(keys, time):
    if time <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if time <= b:
            return [p+(q-p)*(time-a)/(b-a) for p, q in zip(x, y)]
    return keys[-1][1]


def steady_source_comparison(actual, source):
    """Independent numeric interpolation; observed clock offset, no transition oracle."""
    clips = source_tracks(source)
    checked, worst = 0, 0.
    for run in actual['runs'].values():
        for sample in run['samples']:
            ownership = {}
            for c in sample['controllers']:
                if c['state'] == 'STOPPED' or c['clip'] is None:
                    continue
                duration, tracks = clips[c['clip']]
                time = min(duration, max(0, (sample['tick']-c['tickOffset'])*c['speed']/20))
                for bone, channels in tracks.items():
                    for channel, keys in channels.items():
                        ownership[bone, channel] = None if c['state'] == 'TRANSITIONING' else interpolate(keys, time)
            for (bone, channel), value in ownership.items():
                if value is None:
                    continue
                start = {'rotation': 0, 'position': 3, 'scale': 6}[channel]
                if channel == 'rotation':
                    value = [math.radians(x) for x in value]
                elif channel == 'position':
                    value = [-value[0], value[1], value[2]]
                diff = max(abs(a-b) for a, b in zip(value, sample['bones'][bone][start:start+3]))
                worst = max(worst, diff)
                need(diff < 1e-6, f'Source channel mismatch {sample["tick"]}/{bone}/{channel}: {diff}')
                checked += 1
    return {'channel_vectors': checked, 'max_component_error_mixed_units': worst,
            'boundary': 'observed controller clock offsets; excludes transition interpolation and unowned reset channels'}


def calibration_checks(actual):
    once, loop, hold = [actual['runs'][name] for name in ('once_reset_reentry', 'loop_stop', 'hold_interrupt_reset')]
    need(controller(at(once, 22), 'fixture')['state'] == 'STOPPED', 'Once did not finish')
    need(error(at(once, 27)['bones'], once['rest']) == 0, 'Once did not reset all channels')
    need(error(at(once, 12)['bones'], at(once, 47)['bones']) == 0, 'Explicit replay differs')
    need(error(at(loop, 13)['bones'], at(loop, 33)['bones']) == 0, 'Loop differs')
    need(error(at(loop, 57)['bones'], loop['rest']) == 0, 'Loop stop reset differs')
    need(controller(at(hold, 22), 'fixture')['state'] == 'PAUSED', 'Hold did not pause')
    need(error(at(hold, 22)['bones'], at(hold, 40)['bones']) == 0, 'Hold pose changed')
    halfway = {name: [(a+b)/2 for a, b in zip(value, hold['rest'][name])]
               for name, value in at(hold, 42)['bones'].items()}
    need(error(at(hold, 43)['bones'], halfway) < 1e-6, 'Interrupted hold midpoint differs')
    need(error(at(hold, 61)['bones'], hold['rest']) == 0, 'Interrupted animation did not reset')
    return {'independent_invariants': 9, 'reset_ticks': 5, 'transition_ticks': 2}


def silverfish_checks(actual):
    for run in actual['runs'].values():
        for s in run['samples']:
            need(controller(s, 'action')['speed'] == 1, 'Action speed contaminated')
            movement = controller(s, 'movement')
            if not s['dead']:
                need(movement['speed'] == (3 if s['moving'] else 1), 'Wrong locomotion speed')
            else:
                need(movement['state'] == 'STOPPED', 'Walking continued after dead input')
    motion = actual['runs']['locomotion']
    need(controller(at(motion, 13), 'movement')['state'] == 'RUNNING', '3x transition not completed')
    need(controller(at(motion, 63), 'movement')['state'] == 'RUNNING', 'Idle transition not completed')
    combat = actual['runs']['combat']
    need(controller(at(combat, 46), 'action')['clip'].endswith('.hurt'), 'Hurt did not interrupt attack')
    need(controller(at(combat, 60), 'action')['clip'].endswith('.death'), 'Death trigger not selected')
    need(controller(at(combat, 86), 'action')['state'] == 'PAUSED', 'Death end not held')
    need(error(at(combat, 86)['bones'], at(combat, 100)['bones']) == 0, 'Death hold changed')
    repeat = actual['runs']['hurt_retrigger']
    need(controller(at(repeat, 14), 'action')['tickOffset'] == 14, 'Same active trigger restarted')
    need(controller(at(repeat, 26), 'action')['tickOffset'] == 26, 'Completed trigger did not replay')
    fallback = actual['runs']['death_without_trigger']
    death_selected = next(s['tick'] for s in fallback['samples']
                          if (controller(s, 'action')['clip'] or '').endswith('.death'))
    delayed = actual['runs']['death_delayed_trigger']
    delayed_selected = next(s['tick'] for s in delayed['samples']
                           if (controller(s, 'action')['clip'] or '').endswith('.death'))
    return {'death_flag_without_trigger_selection_delay_ticks': death_selected-14,
            'injected_two_tick_trigger_delay_selection_delay_ticks': delayed_selected-14,
            'death_transition_plus_clip_ticks': 26,
            'remaining_client_risk': 'Trigger priority and delivery versus dead-state visibility; no measured packet delay or reproduced in-game defect'}


def main():
    outputs = {}
    for kind in ('fixture', 'silverfish'):
        actual = json.loads((DATA / f'{kind}-actual.json').read_bytes())
        plan_path = DATA / f'{kind}-plan.json'
        plan = json.loads(plan_path.read_bytes())
        if kind == 'fixture':
            geo, anim, source = [PRIOR / name for name in ('nested.geo.json', 'nested.animation.json', 'nested.bbmodel')]
        else:
            geo, anim, source = CANDIDATE/'model/silverfish_v07.geo.json', CANDIDATE/'rig/silverfish.animation.json', CANDIDATE/'model/silverfish-backplate.bbmodel'
        outputs[kind] = {'frames': validate(actual, plan, geo, anim, plan_path),
                         'source': steady_source_comparison(actual, source),
                         'observations': calibration_checks(actual) if kind == 'fixture' else silverfish_checks(actual)}
    outputs['status'] = 'MEASURED_CORE_CONTROLLER_ONLY_NOT_RELEASE_PASS'
    with (DATA / 'audit.json').open('x', encoding='utf8') as handle:
        json.dump(outputs, handle, indent=2)
    print(json.dumps(outputs, indent=2))


if __name__ == '__main__':
    main()
