"""Reject idle captures labelled as Husk attacks. Not a visual quality certificate."""
import argparse
import json
import math
from pathlib import Path


def audit_samples(samples):
    groups = [('attack',), tuple(f'side-attack-{t}' for t in (190, 193, 196)),
              tuple(f'opposite-hitbox-attack-{t}' for t in (298, 301, 304))]
    for group in groups:
        active_progress = []
        for key in group:
            sample = samples.get(key, {})
            active, progress = sample.get('axe_active'), sample.get('axe_progress')
            if type(active) is not bool or type(progress) not in (int, float):
                raise ValueError(f'Missing synced axe metadata: {key}')
            if not math.isfinite(progress) or not 0 <= progress <= 1:
                raise ValueError(f'Invalid axe progress: {key}')
            if active: active_progress.append(progress)
        if not active_progress or (len(group) > 1 and
                (len(active_progress) < 2 or max(active_progress) - min(active_progress) < 0.1)):
            raise ValueError(f'No advancing synced axe attack: {group}')
    return dict(groups=len(groups), visual_approval=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    samples = {p.name.removeprefix('umr-qa-rooted_husk-').removesuffix('.pose.json'):
               json.loads(p.read_text(encoding='utf-8'))
               for p in args.directory.glob('umr-qa-rooted_husk-*.pose.json')}
    print(json.dumps(audit_samples(samples), sort_keys=True))


if __name__ == '__main__':
    main()
