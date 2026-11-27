/** Read-only check using the installed Blockbench's own animator methods/Three.
 * Does not launch Blockbench or claim that its UI/project loader was tested.
 * No downloaded code, profile writes, network access, or model changes.
 */
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';

const [projectPath, capturesPath, archivePath] = process.argv.slice(2);
if (!projectPath || !capturesPath || !archivePath) throw Error('Expected project, captures directory, installed app.asar');
const fd = fs.openSync(archivePath, 'r');
function readAt(size, offset) {
  const bytes = Buffer.alloc(size);
  if (fs.readSync(fd, bytes, 0, size, offset) !== size) throw Error('Incomplete archive read');
  return bytes;
}
let sources, packageData, mapHash;
try {
  const header = readAt(16, 0);
  const tree = JSON.parse(readAt(header.readUInt32LE(12), 16));
  function readEntry(parts) {
    let node = tree;
    for (const part of parts) node = node.files[part];
    return readAt(node.size, 8 + header.readUInt32LE(4) + Number(node.offset));
  }
  packageData = JSON.parse(readEntry(['package.json']));
  if (packageData.version !== '5.1.6') throw Error('Recheck animator semantics for this Blockbench version');
  const mapBytes = readEntry(['dist', 'bundle.js.map']);
  mapHash = createHash('sha256').update(mapBytes).digest('hex');
  sources = JSON.parse(mapBytes);
} finally {
  fs.closeSync(fd);
}
function source(name) {
  const index = sources.sources.indexOf(name);
  if (index < 0) throw Error('Missing bundled source: ' + name);
  return sources.sourcesContent[index];
}
const format = source('../js/io/format.ts');
const generic = source('../js/formats/generic.ts');
if (!format.includes("'euler_order', {default: 'ZYX'}") || generic.includes('euler_order')) {
  throw Error('Unsupported free-format Euler order');
}
const THREE = await import('data:text/javascript;base64,' + Buffer.from(
  source('../node_modules/three/build/three.module.js')).toString('base64'));
const animatorSource = source('../js/animations/timeline_animators.js');
function animatorMethod(name) {
  const start = animatorSource.indexOf(name + '(');
  const end = animatorSource.indexOf('\n\t}', start) + 3;
  if (start < 0 || end < start) throw Error('Missing animator method');
  const math = Object.create(Math);
  math.degToRad = THREE.MathUtils.degToRad;
  // Executed solely from the user's installed, version-checked application.
  return new Function('THREE', 'Math', 'return function ' + animatorSource.slice(start, end))(THREE, math);
}
const displayRotation = animatorMethod('displayRotation');
const displayPosition = animatorMethod('displayPosition');
const document = JSON.parse(fs.readFileSync(projectPath, 'utf8'));
if (document.meta.model_format !== 'free') throw Error('Only free-format diagnostic replays supported');
const groups = [];
function visit(nodes, parent = -1) {
  for (const node of nodes) if (typeof node === 'object') {
    const index = groups.length;
    groups.push({node, parent});
    visit(node.children || [], index);
  }
}
visit(document.outliner);
const conversion = new THREE.Matrix4().set(16,0,0,0, 0,-16,0,24, 0,0,16,0, 0,0,0,1);
const inverse = conversion.clone().invert();
let maxError = 0;
for (const [frame, sample] of document.umr_pose_replay.samples.entries()) {
  if (path.basename(sample.screenshot) !== sample.screenshot) throw Error('Invalid capture name');
  const pose = JSON.parse(fs.readFileSync(path.join(capturesPath, sample.screenshot.replace(/\.png$/, '.pose.json')), 'utf8'));
  const objects = [];
  for (const [index, {node, parent}] of groups.entries()) {
    const object = new THREE.Object3D();
    object.rotation.order = 'ZYX';
    object.position.fromArray(node.origin);
    if (parent >= 0) {
      object.position.sub(new THREE.Vector3().fromArray(groups[parent].node.origin));
      objects[parent].add(object);
    }
    object.fix_position = object.position.clone();
    object.fix_rotation = object.rotation.clone();
    const context = {group: {mesh: object}, animation: {override: true}, rotation_global: false};
    const keys = document.animations[0].animators[node.uuid].keyframes.slice(frame*2, frame*2+2);
    for (const key of keys) {
      const values = ['x','y','z'].map(axis => Number(key.data_points[0][axis]));
      if (!values.every(Number.isFinite) || Math.abs(key.time - sample.time) > 1e-8) throw Error('Invalid keyframe');
      if (key.channel === 'rotation') displayRotation.call(context, values);
      else if (key.channel === 'position') displayPosition.call(context, values);
      else throw Error('Unexpected channel');
    }
    objects.push(object);
    object.updateWorldMatrix(true, false);
    const deformation = object.matrixWorld.clone().multiply(new THREE.Matrix4().makeTranslation(...node.origin.map(v => -v)));
    if (pose.bones[index].name !== node.name) throw Error('Bone order mismatch');
    const expected = conversion.clone().multiply(new THREE.Matrix4().fromArray(pose.bones[index].world)).multiply(inverse);
    const error = Math.max(...deformation.elements.map((value, i) => Math.abs(value - expected.elements[i])));
    if (!Number.isFinite(error) || error > 1e-4) throw Error(`Editor mismatch ${node.name}: ${error}`);
    maxError = Math.max(maxError, error);
  }
}
console.log(JSON.stringify({blockbench: packageData.version, three_revision: THREE.REVISION,
  source_map_sha256: mapHash, samples: document.umr_pose_replay.samples.length,
  bones: groups.length, max_matrix_error: maxError, editor_ui_verified: false}));
