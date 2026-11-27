"""Compare numeric linear Blockbench channels with a GeckoLibChannelProbe report.

Read-only. This checks parser/export values, not rendered bone space or live controllers.
"""
import hashlib
import json
import math
from pathlib import Path
import sys

CHANNELS = ('rotation', 'position', 'scale')
LOOPS = {'once': 'false', 'loop': 'true', 'hold': 'hold_on_last_frame'}
EPSILON = 2e-5


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source_tracks(animator, length, snapping):
    tracks = {channel: [] for channel in CHANNELS}
    require(animator.get('type') == 'bone' and not animator.get('rotation_global'), 'Unsupported animator')
    for key in animator.get('keyframes', []):
        channel = key.get('channel')
        require(channel in CHANNELS and key.get('interpolation') == 'linear'
                and key.get('easing', 'linear') == 'linear' and not key.get('bezier')
                and not key.get('easingArgs'), 'Only numeric linear channels supported')
        require(len(key.get('data_points', [])) == 1, 'One numeric data point required')
        point = [key['data_points'][0].get(axis) for axis in 'xyz']
        require(all(type(v) in (int, float) and math.isfinite(v) for v in point), 'Non-numeric channel')
        time = key.get('time')
        require(type(time) in (int, float) and math.isfinite(time) and 0 <= time <= length, 'Invalid key time')
        require(abs(time * snapping - round(time * snapping)) < 1e-7, 'Off-grid key time')
        tracks[channel].append((time * 20, point))
    for channel, keys in tracks.items():
        keys.sort()
        if keys:
            require(keys[0][0] == 0, 'This diagnostic requires an explicit time-zero key: ' + channel)
            require(len({t for t, _ in keys}) == len(keys), 'Duplicate key time')
    return tracks


def interpolate(keys, tick, fallback):
    if not keys:
        return [fallback] * 3
    for (start, a), (end, b) in zip(keys, keys[1:]):
        if tick <= end:
            f = max(0, min(1, (tick - start) / (end - start)))
            return [x + (y - x) * f for x, y in zip(a, b)]
    return keys[-1][1]


def audit(document, exported_bytes, report):
    require(report.get('schema') == 'geckolib_numeric_channels_v1', 'Wrong probe schema')
    require(report.get('source_sha256') == hashlib.sha256(exported_bytes).hexdigest(), 'Stale export hash')
    require(report.get('rotation_units') == 'radians', 'Unknown rotation units')
    require(type(report.get('max_sample_step_ticks')) in (int, float)
            and 0 < report['max_sample_step_ticks'] <= .10000001, 'Insufficient sampling declaration')
    source = {clip['name']: clip for clip in document['animations']}
    require(len(source) == len(document['animations']), 'Duplicate clip names')
    exported = json.loads(exported_bytes)['animations']
    require(source.keys() == exported.keys() == report['clips'].keys(), 'Missing/extra clip')
    groups = {}
    def walk(nodes):
        for node in nodes:
            if isinstance(node, dict):
                require(node['uuid'] not in groups and node['name'] not in groups.values(), 'Duplicate bone')
                groups[node['uuid']] = node['name']
                walk(node.get('children', []))
    walk(document.get('outliner', []))
    comparisons, worst, clip_results = 0, 0., {}
    for name, clip in source.items():
        actual = report['clips'][name]
        require(clip.get('snapping') in (20, 40) and not any(clip.get(key) for key in
                ('anim_time_update', 'blend_weight', 'start_delay', 'loop_delay')), 'Unsupported animation timing')
        require(clip.get('loop') in LOOPS and actual.get('loop_type') == LOOPS[clip['loop']], 'Loop mode differs: ' + name)
        length = clip['length'] * 20
        require(math.isfinite(length) and length > 0 and abs(actual['length_ticks'] - length) < 1e-6, 'Duration differs')
        bones = {}
        for uuid, animator in clip['animators'].items():
            require(groups.get(uuid) == animator['name'], 'Animator UUID/name mismatch')
            require(animator['name'] not in bones, 'Duplicate animator')
            bones[animator['name']] = source_tracks(animator, clip['length'], clip['snapping'])
        require(bones.keys() == actual['bones'].keys(), 'Missing/extra bone: ' + name)
        sampled = 0
        for bone, tracks in bones.items():
            observed = actual['bones'][bone]
            samples = observed['samples']
            require(len(samples) >= 2 and samples[0]['tick'] == 0
                    and abs(samples[-1]['tick'] - length) < 1e-7, 'Endpoints missing')
            require(all(0 < b['tick'] - a['tick'] <= .10000001 for a, b in zip(samples, samples[1:])), 'Sample gap')
            for channel in CHANNELS:
                counts = observed['keyframe_counts'][channel]
                require(len(counts) == 3 and all(type(n) is int and n >= 0 for n in counts), 'Invalid keyframe counts')
                require(all(bool(n) == bool(tracks[channel]) for n in counts), 'Channel presence differs: ' + channel)
            for sample in samples:
                tick = sample['tick']
                require(math.isfinite(tick) and 0 <= tick <= length + 1e-7, 'Invalid sample time')
                for channel in CHANNELS:
                    expected = interpolate(tracks[channel], tick, 1 if channel == 'scale' else 0)
                    if channel == 'rotation':
                        expected = [math.radians(v) for v in expected]
                    elif channel == 'position':
                        expected = [-expected[0], expected[1], expected[2]]
                    values = sample[channel]
                    require(len(values) == 3 and all(type(v) in (int, float) and math.isfinite(v) for v in values), 'Invalid vector')
                    error = max(abs(a - b) for a, b in zip(values, expected))
                    require(error <= EPSILON, f'Channel differs: {name}/{bone}/{channel} tick={tick}: {values} != {expected}')
                    worst = max(worst, error)
                    comparisons += 3
                sampled += 1
        clip_results[name] = {'loop_type': actual['loop_type'], 'bones': len(bones), 'bone_samples': sampled}
    return {'status': 'PASS_NUMERIC_EXPORT_ONLY', 'clips': clip_results, 'component_comparisons': comparisons,
            'max_component_error': worst, 'tolerance': EPSILON, 'export_sha256': report['source_sha256'],
            'geckolib_jar_sha256': report['geckolib_jar_sha256'],
            'limits': ['No renderer-space transform calibration', 'No live hold/reset/blending/controller proof',
                       'No visual, collision, editor-UI, client or quality approval']}


def main():
    try:
        if len(sys.argv) != 4:
            raise ValueError('Usage: audit_export_channels.py source.bbmodel exported.animation.json baked-report.json')
        result = audit(json.loads(Path(sys.argv[1]).read_bytes()), Path(sys.argv[2]).read_bytes(),
                       json.loads(Path(sys.argv[3]).read_bytes()))
        print(json.dumps(result, indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({'status': 'FAIL_NUMERIC_EXPORT', 'error': str(exc)}))
        raise SystemExit(1)


if __name__ == '__main__':
    main()
