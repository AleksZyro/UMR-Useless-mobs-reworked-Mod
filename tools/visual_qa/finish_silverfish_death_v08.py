"""Validate saved frames/actual vertices and encode a local replay of the one-shot clip."""
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-death-curl-v08-20261013'
sys.path.insert(0,str(ROOT/'tools/skill_lab/controller_v01'))
import verify_vertices as verifier


def f32(value): return struct.unpack('f',struct.pack('f',value))[0]


def quaternion_rotation(angles):
    """Independent float quaternion path used by installed JOML 1.10.5 (FASTMATH=false).

    cosFromSin loses precision near pi/2; ideal double Euler trig is not a
    2e-5-unit oracle for a near-180-degree float quaternion. Keep that tolerance.
    """
    adjusted=[]
    for degrees in angles:
        half=f32(f32(math.radians(degrees))*.5)
        sine=f32(math.sin(half))
        cosine=f32(math.sqrt(f32(1-f32(sine*sine))))
        if math.cos(half)<0: cosine=-cosine
        adjusted.append(math.degrees(2*math.atan2(sine,cosine)))
    return IDEAL_ROTATION(adjusted)


IDEAL_ROTATION=verifier.maths.rotation


def verify_float_path(actual, source):
    original=verifier.maths.rotation
    try:
        verifier.maths.rotation=quaternion_rotation
        return verifier.verify(actual,source)
    finally:
        verifier.maths.rotation=original


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    actual=json.loads((OUT/'evidence/controller-actual.json').read_bytes())
    source=OUT/'model/silverfish-death-curl.bbmodel'
    try:
        verifier.verify(actual,source)
        ideal_check='passed'
    except ValueError as error:
        ideal_check='failed: '+str(error)
    result=verify_float_path(actual,source)
    result['ideal_double_euler_check']=ideal_check
    result['oracle']='float quaternion cosFromSin path; original 2e-5 author-unit tolerance unchanged'
    records=json.loads((OUT/'evidence/render-report.json').read_bytes())
    assert len(records)==49
    for row in records:
        path=ROOT/row['path']
        assert sha(path)==row['sha256']
        with Image.open(path) as frame:
            frame.load()
            assert frame.size==(512,512)
    frames=[]
    for tick in range(12,57):
        with Image.open(OUT/f'preview/frame-{tick:03}.png') as im:
            frames.append(im.convert('RGB'))
    gif=OUT/'preview/death-roll-preview.gif'
    assert not gif.exists()
    frames[0].save(gif,save_all=True,append_images=frames[1:],duration=[50]*44+[650],loop=0,disposal=2)
    with Image.open(gif) as decoded:
        for index in range(decoded.n_frames): decoded.seek(index);decoded.load()
    result.update({'fully_decoded_pngs':len(records),'gif_sha256':sha(gif),
                   'preview_note':'Repeating diagnostic preview; actual death clip holds and does not loop.',
                   'client_test':'not run; user requested no restart'})
    with (OUT/'evidence/final-geometry.json').open('x') as handle: json.dump(result,handle,indent=2)
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
