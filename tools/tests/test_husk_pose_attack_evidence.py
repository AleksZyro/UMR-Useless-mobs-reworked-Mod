import copy
import pytest
from pathlib import Path


def test_runner_requires_husk_pose_attack_evidence():
    runner = (Path(__file__).resolve().parents[2] / 'tools/visual_qa/run-pilot-review.ps1').read_text()
    assert "if (-not $Combat -and $qaMob -eq 'rooted_husk')" in runner
    assert "'husk_pose_attack_evidence.py'" in runner
    assert "throw 'Husk attack poses did not advance" in runner


def samples():
    return {
        f'{view}-attack-{tick}': dict(axe_active=True, axe_progress=progress)
        for view, ticks in [('side', [190, 193, 196]), ('opposite-hitbox', [298, 301, 304])]
        for tick, progress in zip(ticks, [0.25, 0.5, 0.75])
    } | {'attack': dict(axe_active=True, axe_progress=0.3)}


def test_accepts_observed_advancing_synced_attack_but_not_visual_approval():
    from tools.visual_qa.husk_pose_attack_evidence import audit_samples
    assert audit_samples(samples()) == dict(groups=3, visual_approval=False)


@pytest.mark.parametrize('damage', ['missing', 'inactive', 'stationary', 'nan', 'outside', 'no_front'])
def test_rejects_idle_or_missing_attack_evidence(damage):
    from tools.visual_qa.husk_pose_attack_evidence import audit_samples
    data = copy.deepcopy(samples())
    if damage == 'missing': del data['side-attack-193']['axe_active']
    if damage == 'inactive':
        for sample in data.values(): sample['axe_active'] = False
    if damage == 'stationary':
        for sample in data.values(): sample['axe_progress'] = 0.5
    if damage == 'nan': data['side-attack-193']['axe_progress'] = float('nan')
    if damage == 'outside': data['side-attack-193']['axe_progress'] = 1.4
    if damage == 'no_front': del data['attack']
    with pytest.raises(ValueError): audit_samples(data)
