"""Read actual hidden-client frames; never infer smoothness from clip metadata."""
import argparse
import json
import math
from pathlib import Path


def frames(review):
    marker = 'QA_HUSK_RECOVERY_FRAME '
    return [json.loads(line.split(marker, 1)[1])
            for line in (Path(review)/'client.log').read_text().splitlines() if marker in line]


def report(review):
    trace = frames(review)
    if not trace:
        raise ValueError('Missing actual recovery trace')
    cancelled = [f for f in trace if 160 <= f['render_ready_tick'] <= 180]
    pairs = [(a, b) for a, b in zip(cancelled, cancelled[1:])
             if a['entity_attack_active'] and not b['entity_attack_active']]
    if len(pairs) != 1:
        raise ValueError(f'Expected one actual cancellation edge, got {len(pairs)}')
    before, after = pairs[0]
    angles = lambda frame: {b['name']: b['rotation'] for b in frame['bones']}
    delta = {name: max(abs(a-b) for a, b in zip(vector, angles(after)[name]))
             for name, vector in angles(before).items()}
    tail = [f for f in cancelled if f['age_in_ticks'] >= after['age_in_ticks']]
    resumed = next((f for f in tail if f['clip'] == 'animation.rooted_husk.idle'
                    and f['controller_state'] == 'RUNNING'), None)
    max_step = max((max(abs(x-y) for name, v in angles(a).items()
                       for x, y in zip(v, angles(b)[name]))
                    for a, b in zip(tail, tail[1:])), default=0)
    return {
        'render_samples': len(trace), 'cancel_tick': after['render_ready_tick'],
        'cancel_edge_delta_degrees': {n: math.degrees(v) for n, v in delta.items() if v > 1e-6},
        'largest_cancel_edge_degrees': math.degrees(max(delta.values())),
        'largest_later_step_degrees': math.degrees(max_step),
        'idle_running_after_ticks': None if resumed is None else resumed['age_in_ticks']-after['age_in_ticks'],
        'final_clip': tail[-1]['clip'],
        'final_controller_state': tail[-1]['controller_state'],
        'visual_approval': False,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review', type=Path)
    print(json.dumps(report(parser.parse_args().review), indent=2))
