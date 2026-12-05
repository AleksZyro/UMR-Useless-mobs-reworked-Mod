"""Read-only audit of the fixed Ocelot/chicken background combat scene.

This verifies recorded damage, not aesthetics, autonomous target acquisition,
wall collision, or arbitrary target sizes. Review the associated images too.
"""
import argparse
import json
import math
from pathlib import Path
import re


def audit(text):
    def records(marker):
        return [dict(re.findall(r'(\w+)=([^\s]+)', line.split(marker, 1)[1]))
                for line in text.splitlines() if marker + ' ' in line]

    def require(condition, message):
        if not condition:
            raise ValueError(message)

    def number(record, key):
        value = float(record.get(key, 'nan'))
        require(math.isfinite(value), 'Invalid numeric evidence: ' + key)
        return value

    starts, ends = records('QA_COMBAT_START'), records('QA_COMBAT_END')
    require(len(starts) == len(ends) == 1, 'Expected one complete combat run')
    start, end = starts[0], ends[0]
    events = records('QA_COMBAT_DAMAGE')
    require(all(r.get('scene') == 'ocelot' for r in [start, end, *events]),
            'Expected the isolated ocelot scene')
    require(events and len(events) == number(end, 'damageEvents'),
            'Missing damage events or inconsistent count')
    require('QA_SCENE_CLEANUP_COMPLETE scene=ocelot' in text, 'Missing cleanup')
    require('QA_HITBOX_STATE_RESTORED value=' in text, 'Missing debug restoration')
    health = number(start, 'health')
    initial_health = health
    last_tick = -1
    pending_scratch = None
    pairs = pounces = 0
    for event in events:
        tick, amount = number(event, 'tick'), number(event, 'amount')
        progress, action = number(event, 'progress'), number(event, 'action')
        require(tick > last_tick, 'Non-monotonic damage ticks')
        require(abs(number(event, 'healthBefore') - health) < 0.001,
                'Damage event not confirmed by following health')
        # Scene-specific conservative centre-distance bound; not a generic hitbox test.
        require(0 <= number(event, 'distance') <= 1.5, 'Remote contact in chicken scene')
        if action == 2:
            require(abs(amount - 2.75) < 0.001, 'Unexpected scratch damage')
            if pending_scratch is None:
                require(abs(progress - 7 / 24) < 0.01, 'Missing first scratch contact')
                pending_scratch = tick
            else:
                require(abs(progress - 17 / 24) < 0.01 and tick - pending_scratch == 10,
                        'Missing or mistimed second scratch contact')
                pending_scratch = None
                pairs += 1
        else:
            require(pending_scratch is None, 'Incomplete scratch pair before bite')
            require(action == 1 and abs(amount - 5) < 0.001 and abs(progress - 0.5) < 0.01,
                    'Unexpected bite action, damage, or timing')
            pounces += 1
        health -= amount
        last_tick = tick
    require(pending_scratch is None and pairs > 0, 'Incomplete or absent scratch pair')
    require(pounces > 0, 'No bite damage observed')
    require(abs(number(end, 'health') - health) < 0.001, 'Final health does not confirm damage')
    return dict(damage_events=len(events), scratch_pairs=pairs, bites=pounces,
                health_loss=initial_health - health, visual_approval=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    args = parser.parse_args()
    try:
        # Forge may use the Windows code page for unrelated startup messages.
        # All QA markers/values are ASCII; malformed numeric fields still fail.
        result = audit(args.log.read_text(encoding='utf-8-sig', errors='replace'))
    except (OSError, ValueError) as error:
        print('OCELOT_COMBAT_EVIDENCE_FAIL: ' + str(error))
        return 1
    print('OCELOT_COMBAT_EVIDENCE_PASS ' + json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
