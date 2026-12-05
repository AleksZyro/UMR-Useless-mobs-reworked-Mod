"""Stage a narrow controller-state reference; preserve the installed skill and V20."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT/'docs/research/iceandfire-corpus-20261011/controller-state-audit-20261013'
PREVIOUS = DATA.parent/'skill-revisions/v20-review/icefire-creature-modeling'
TARGET = DATA.parent/'skill-revisions/v21-review/icefire-creature-modeling'


def main():
    creator = Path('C:/Users/Andrin/.codex/skills/.system/skill-creator/SKILL.md')
    with (DATA/'skill-creator-before-staging.md').open('xb') as handle:
        handle.write(creator.read_bytes())
    shutil.copytree(PREVIOUS, TARGET, ignore=shutil.ignore_patterns('__pycache__'))
    skill = (TARGET/'SKILL.md').read_text(encoding='utf8')
    assert skill.count('Revision 0.20') == 1
    skill = skill.replace('Revision 0.20', 'Revision 0.21')
    anchor = '\n## Improve from observed failures\n'
    assert skill.count(anchor) == 1
    skill = skill.replace(anchor, '\nFor stateful animation selection, read [controller-state evidence](references/controller-state-evidence.md). '
                          'Run sequential requests through the real controller and processor, including interrupted and repeated triggers, '
                          'held endings and recovery. Separate controlled core execution from entity/network/client timing. '
                          'A dead flag in a predicate does not prove that an active triggered action will consult it immediately.\n'+anchor)
    (TARGET/'SKILL.md').write_text(skill, encoding='utf8')
    reference = '''# Sequential controller evidence

Use this check when clips work in isolation but state switching, action priority or recovery is unverified.

1. Pin the actual library and source registration. Use the real controller, animation processor and renderer. If the full entity cannot run safely, preserve exact registration/constants in a source-bound test actor and explicitly list substituted inputs: movement, health/death, triggers, clock and model lookup. Do not call a copied predicate an executed entity or a CPU clock the client's frame clock.
2. Carry one manager and its bone snapshots through a whole sequence. Do not restore bones before each frame; that can hide a failed processor reset. Start a fresh actor/model only between independent runs. Check position and scale as well as rotation, with a nontrivial asymmetric fixture.
3. Exercise once completion, loop wrap, held ending, interruption, restart after completion, same-trigger repetition while active, locomotion start/stop and action overlap. Check actual state, clip selection, source time, bone channels and emitted geometry separately. A stopped controller may retain the previous clip name in its bookkeeping.
4. Compare against independent authoring values where state is stable. Declare any observed clock offsets used by the oracle; this does not independently verify those clocks. Use explicit timeline witnesses for transition length, trigger dispatch and reset duration. Do not call three transition ticks three wall ticks without checking the speed multiplier.
5. Test semantic state and event arrival separately. In the observed GeckoLib 4 path, active triggerable animations can bypass the normal state handler until completion unless explicitly configured otherwise. Test a death-state change with immediate, delayed and absent trigger inputs. Synthetic delays demonstrate dependency, not real network latency or an in-game bug. Never rewrite production priorities solely from an injected failure scenario.
6. Bind state and timing to the entity lifecycle: clip duration, transition, frame sampling and removal window. A held end pose captured after the entity would normally disappear does not prove it is visible in-game. A repeated trigger accepted by the API does not by itself mean the current clip restarted.
7. Inspect actual captured poses with a fixed camera and original atlas. Emission views separate pose/UV from lighting, but do not prove world foot locking, normals, natural gait, server synchronisation or FPS. Leave these client checks open when unavailable or not authorised.

UMR has an opt-in `tools/visual_qa/GeckoLibControllerProbe.java` and `geckolib-controller-probe.gradle` alongside the export-probe init script. It executes installed GeckoLib core classes on controlled actors, not `GeoModel.handleAnimations`, a live entity, network or game world. Read/pin the producer and the source-binding record before using its `geckolib_actual_controller_v1` traces. The local scenario audit is specific to its declared fixtures; do not present it as a universal animation validator.

For unfamiliar versions, inspect installed source or matching primary documentation. [GeckoLib 4 triggerable animations](https://github.com/bernie-g/geckolib/wiki/Triggerable-Animations-%28Geckolib4%29/df426cd29237ff8c2892c9b1f08d9fc0c5335524) describes trigger precedence; the actual installed implementation remains the execution authority.
'''
    (TARGET/'references/controller-state-evidence.md').write_text(reference, encoding='utf8')
    files = {str(path.relative_to(TARGET)): hashlib.sha256(path.read_bytes()).hexdigest()
             for path in TARGET.rglob('*') if path.is_file()}
    with (DATA/'staged-skill.json').open('x', encoding='utf8') as handle:
        json.dump({'path': str(TARGET), 'files': files, 'installed': False, 'forward_use': 'pending'}, handle, indent=2)
    print('V21_STAGED', len(files), 'files; installed skill and V20 unchanged')


if __name__ == '__main__':
    main()
