"""Isolated v2-skill trial: chest/belly/shoulder construction, no runtime edits."""
import copy
import hashlib
import json
import math
from pathlib import Path
import uuid

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'Modelle/Exports/ocelot_reference_refinement_20260903_113415_461560/reference-fur-preview-113841_303326/ocelot.bbmodel'
PREFIXES = ('thorax', 'abdomen', 'brisket', 'belly', 'shoulder_', 'front_left_upper_arm', 'front_right_upper_arm')


def build(source):
    doc = copy.deepcopy(source)
    groups = {g['name']:g for g in doc['groups']}
    by_id = {g['uuid']:g for g in doc['groups']}
    nodes = {}
    def visit(group):
        nodes[by_id[group['uuid']]['name']] = group
        for child in group['children']:
            if isinstance(child, dict):
                visit(child)
    for root in doc['outliner']:
        visit(root)
    old = {e['name']: e for e in doc['elements']}
    removed = {e['uuid'] for e in doc['elements'] if e['name'].startswith(PREFIXES)}
    doc['elements'] = [e for e in doc['elements'] if e['uuid'] not in removed]
    for group in nodes.values():
        group['children'] = [c for c in group['children'] if isinstance(c,dict) or c not in removed]

    def cube(name, owner, lo, hi, template, rotation=None, origin=None):
        e = copy.deepcopy(old[template])
        e.update(name=name, uuid=str(uuid.uuid5(uuid.NAMESPACE_URL, 'umr-profile-trial/'+name)),
                 origin=origin or [(a+b)/2 for a,b in zip(lo,hi)], rotation=rotation or [0,0,0])
        e['from'], e['to'] = lo, hi
        doc['elements'].append(e)
        nodes[owner]['children'].append(e['uuid'])
        return e

    # Replace the separated pale breast/belly with the actual lower boundary of
    # the primary ribcage. Deliberate connected masses, not six bevel caps each.
    chest = cube('profile_ribcage', 'chest', [-3.45,10.95,-6.9], [3.45,17.05,.8], 'thorax_core')
    cube('profile_breast_under', 'chest', [-3.45,9.4,-6.9], [3.45,10.97,.8], 'brisket_core')
    # The cream section is the bottom of the same cross-section, not a shelf
    # attached outside it. Both abdomen sections share one rotation origin.
    abdomen_pivot=[0,13.6,4.725]
    abdomen = cube('profile_abdomen', 'spine', [-3.15,11.25,-.65], [3.15,16.75,10.1], 'abdomen_core', [-2.5,0,0],abdomen_pivot)
    cube('profile_abdomen_under', 'spine', [-3.15,9.95,-.65], [3.15,11.27,10.1], 'belly_core',[-2.5,0,0],abdomen_pivot)
    # Internal shoulder roots intersect the ribcage; outer silhouette slopes
    # down/back towards the original elbow. All parts retain their upper bone.
    for side, sign in [('left',-1), ('right',1)]:
        owner = 'front_'+side+'_upper'
        # Left chain already has a stored source stance offset: retain it.
        shift = groups[owner]['origin'][1]-groups['front_right_upper']['origin'][1]
        x = sign*2.6
        def segment(name,a,b,width,depth,template):
            centre=[(p+q)/2 for p,q in zip(a,b)]
            length=math.hypot(b[1]-a[1],b[2]-a[2])
            angle=math.degrees(math.atan2(b[2]-a[2],b[1]-a[1]))
            return cube(name,owner,[x-width/2,centre[1]-length/2-.2,centre[2]-depth/2],
                        [x+width/2,centre[1]+length/2+.2,centre[2]+depth/2],template,[angle,0,0],centre)
        segment('profile_scapula_'+side, [x,16.2+shift,-5.9], [x,10.2+shift,-3.9],
                3.45,4.35,'shoulder_'+side+'_core')
        segment('profile_upper_arm_'+side, [x,10.9+shift,-4.15], [x,7.3+shift,-4.15],
                2.85,3.2,'front_'+side+'_upper_arm')
    doc['name'] = 'Ocelot profile trial - form not approved'
    doc['umr_review'] = {'stage':'chest belly shoulder trial','production_ready':False,
                         'material_final':False,'reference_camera_verified':False}
    return doc


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
