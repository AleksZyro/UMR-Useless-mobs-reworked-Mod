"""Inspect the current dedicated review tab; do not alter geometry or materials."""
import argparse
import json
from pathlib import Path

from blockbench_local_call import Blockbench
from ocelot_reference_study import screenshot, save_new


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review_directory', type=Path)
    parser.add_argument('--colour',action='store_true',help='Capture the separate provisional-colour candidate')
    args = parser.parse_args()
    out = args.review_directory
    if not (out/'after.bbmodel').is_file():
        raise FileNotFoundError(out/'after.bbmodel')
    bb = Blockbench()
    info = json.loads(bb.call('get_project_info',{})['content'][0]['text'])
    expected_name=('Ocelot provisional colour study ' if args.colour else 'Ocelot shape review after ')+out.name[-13:]
    if info['project']['name'] != expected_name:
        raise ValueError('Select the exact dedicated after-review project first')
    target=[0,14.5,-12] if args.colour else [0,17,-12]
    bb.call('set_camera_angle',{'position':[12,22,-32], 'target':target, 'projection':'orthographic'})
    bb.call('risky_eval',{'code':'''(()=>{const p=Preview.selected;p.controls.update();
        const cam=p.camera;cam.updateMatrixWorld(true);let span=0;const v=new THREE.Vector3();
        for(const c of Cube.all.filter(c=>["ear_","cranium","skull","forehead","cheek","muzzle_lobe","jaw_chin"].some(n=>c.name.startsWith(n)))){
          c.mesh.updateWorldMatrix(true,false);const attr=c.mesh.geometry.attributes.position;
          for(let i=0;i<attr.count;i++){v.fromBufferAttribute(attr,i).applyMatrix4(c.mesh.matrixWorld).project(cam);
            span=Math.max(span,Math.abs(v.x),Math.abs(v.y));}}
        if(!(span>0&&Number.isFinite(span)))throw Error("Invalid bounds");
        cam.zoom*=.75/span;cam.updateProjectionMatrix();return cam.zoom;})()'''})
    filename='head-detail-colour' if args.colour else 'ear-detail-clay'
    screenshot(bb,out/(filename+'.png'))
    save_new(out/(filename+'-info.json'), {'position':[12,22,-32], 'target':target,
        'fit':'ear and head projected bounds', 'material':'unchanged provisional palette' if args.colour else 'unchanged flat clay',
        'actual_editor_capture':True,'geometry_unchanged':True})
    # Leave the dedicated tab in its full-body view, without activating a window.
    evidence = json.loads((out/'evidence.json').read_text(encoding='utf-8'))
    bb.call('set_camera_angle',{'position':[65,22,-32], 'target':[0,10,4], 'projection':'orthographic'})
    zoom = evidence['fitted_zooms']['three-quarter']
    bb.call('risky_eval',{'code':f'Preview.selected.camera.zoom={zoom}; Preview.selected.camera.updateProjectionMatrix(); "Restored overview"'})
    print(out/(filename+'.png'))


if __name__ == '__main__':
    main()
