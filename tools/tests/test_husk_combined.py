from pathlib import Path
import json
import re
import subprocess

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize('flags,accepted', [
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -Walk -AttackStudy axe_combined',True),
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -AttackStudy axe_combined',False),
    ('-Walk -AttackStudy axe_combined',False),
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -Walk -AttackStudy axe_entity',False),
])
def test_combined_mode_requires_complete_walk_candidate(flags,accepted):
    prefix=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=',1)[0]
    proc=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True,text=True,timeout=20)
    assert (proc.returncode==0 and 'VALIDATED' in proc.stdout)==accepted,proc.stderr


def test_attack_clock_and_attack_bones_take_precedence_over_locomotion():
    src=(ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoHuskPilotRenderer.java').read_text()
    assert 'combinedReview()' in src
    assert 'walking && !attacking' in src
    assert 'ATTACK_TRACKS' in src
    assert 'native_locomotion_and_attack' in src


def test_combined_probe_dispatches_before_walk_and_does_not_skip_movement():
    src=(ROOT/'src/main/java/com/Momik/usless_mobs/client/BackgroundVisualQa.java').read_text()
    dispatch=src.split('private static void runGeckoIdleCaptureSequence',1)[1]
    assert dispatch.index('combinedReview()') < dispatch.index('walkPreview()')
    assert 'if (!GeckoHuskPilotRenderer.combinedReview()) return;' in src
    assert 'QA_HUSK_COMBINED_CANCEL' in src
    assert 'QA_HUSK_COMBINED_FRAME' in src


@pytest.mark.parametrize('review_name',[
    'rooted-husk-combined-20260903',
    'rooted-husk-combined-clear-20260903',
    'rooted-husk-combined-clock-20260903',
])
def test_actual_combined_session_preserves_contact_pose_and_cancels_damage(review_name):
    from tools.tests.test_ocelot_attack_authoring import sample
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review=ROOT/'Modelle/Exports/model_qa'/review_name
    assert audit_archive(review/'inputs')['mob']=='rooted_husk'
    log=(review/'client.log').read_text()
    marker='QA_HUSK_COMBINED_FRAME '
    trace=[json.loads(line.split(marker,1)[1]) for line in log.splitlines() if marker in line]
    assert len(trace)>100
    frames=[json.loads(p.read_text()) for p in review.glob('*.pose.json')]
    assert len(frames)==12
    assert {f['clip'] for f in frames} >= {
        'animation.rooted_husk.idle','animation.rooted_husk.walk','animation.rooted_husk.axe_strike'}
    for f in frames:
        assert f['playback_scope']=='native_locomotion_and_attack'
        assert f['render_frame']==f['capture_frame']
        assert f['render_ready_tick']==f['capture_ready_tick']
        assert (review/f['screenshot']).is_file()
    doc=json.loads((review/'inputs/rooted_husk.bbmodel').read_text())
    clip=next(c for c in doc['animations'] if c['name']=='animation.rooted_husk.axe_strike')
    checked_contact=0
    for f in trace:
        assert f['axe_draws']==1
        if not f['entity_attack_active'] or f['controller_state']!='RUNNING':
            continue
        assert f['clip']==clip['name']
        # The corrected visual clock tolerates packet arrival skew; damage is
        # still server-timed. Historical captures used the raw jittering clock.
        tolerance=1.0 if 'clock' in review_name else 1e-5
        assert f['controller_tick']==pytest.approx(f['entity_attack_progress']*12,abs=tolerance)
        if f['pose_blend_weight']<.999999:
            continue
        bones={b['name']:b for b in f['bones']}
        for track in clip['animators'].values():
            expected=np.deg2rad(sample(clip,track['name'],'rotation',f['controller_tick']/20))
            np.testing.assert_allclose(bones[track['name']]['rotation'],expected,atol=2e-6)
        if 8<=f['controller_tick']<9:
            checked_contact+=1
    assert checked_contact>0
    assert len(re.findall('QA_MOTION_SAMPLE scene=rooted_husk',log))==75
    assert len(re.findall('QA_COMBAT_DAMAGE scene=rooted_husk',log))==1
    assert 'QA_HUSK_COMBINED_END health=989.176 damageEvents=1' in log
    assert trace[-1]['clip']=='animation.rooted_husk.idle'
    final={b['name']:b for b in trace[-1]['bones']}
    for name in ('lower_arm_right','lower_arm_left','hand_right','thigh_left','thigh_right','shin_left','shin_right','foot_left','foot_right'):
        assert max(abs(v) for v in final[name]['rotation'])<1e-5


def test_recorded_raw_clock_really_did_jump_backwards():
    from tools.visual_qa.audit_husk_combined import report
    result=report(ROOT/'Modelle/Exports/model_qa/rooted-husk-combined-20260903')
    assert result['largest_adjacent_angle_degrees']>40


def test_visual_clock_handles_delayed_packets_without_reversing(tmp_path):
    java=Path('C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot/bin')
    harness=tmp_path/'ClockCheck.java'
    harness.write_text('''package com.Momik.usless_mobs.client;
public class ClockCheck {
    public static void main(String[] args) {
        var clock=new VisualAttackClock();
        double prior=clock.sample(0,0,12);
        for(int i=1;i<440;i++) {
            double age=i*.025;
            double raw=Math.max(0,Math.floor(age-.5)+(age-Math.floor(age)));
            double phase=clock.sample(raw,age,12);
            if(phase<prior || phase-prior>.030001 || Math.abs(phase-raw)>1)
                throw new AssertionError("Clock discontinuity at "+age);
            prior=phase;
        }
        clock.reset();
        if(clock.sample(.2,50,12)!=.2) throw new AssertionError("New attack not rebased");
        System.out.println("CLOCK_PASS");
    }
}''')
    source=ROOT/'src/main/java/com/Momik/usless_mobs/client/VisualAttackClock.java'
    subprocess.run([str(java/'javac.exe'),'-d',str(tmp_path),str(source),str(harness)],check=True,capture_output=True)
    result=subprocess.run([str(java/'java.exe'),'-cp',str(tmp_path),'com.Momik.usless_mobs.client.ClockCheck'],check=True,capture_output=True,text=True)
    assert 'CLOCK_PASS' in result.stdout


def test_actual_filtered_clock_never_reverses_inside_an_attack():
    review=ROOT/'Modelle/Exports/model_qa/rooted-husk-combined-clock-20260903'
    marker='QA_HUSK_COMBINED_FRAME '
    trace=[json.loads(line.split(marker,1)[1]) for line in (review/'client.log').read_text().splitlines() if marker in line]
    for a,b in zip(trace,trace[1:]):
        if not (a['entity_attack_active'] and b['entity_attack_active']): continue
        if a['controller_state']!='RUNNING' or b['controller_state']!='RUNNING': continue
        dt=b['age_in_ticks']-a['age_in_ticks']
        if dt>1: continue
        delta=b['controller_tick']-a['controller_tick']
        assert -.00002<=delta<=1.2*dt+.00004
