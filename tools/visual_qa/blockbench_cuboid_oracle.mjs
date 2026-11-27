/** Read-only cuboid transform oracle from installed Blockbench 5.1.6.
 * stdin: {points, origin, rotation}; stdout: transformed author-space points.
 * No UI launch, network, model upload, or claim of editor visual approval.
 */
import fs from 'node:fs';
const fd = fs.openSync(process.argv[2], 'r');
function read(size, offset) {
  const buffer = Buffer.alloc(size);
  if (fs.readSync(fd, buffer, 0, size, offset) !== size) throw Error('Short archive read');
  return buffer;
}
let map;
try {
  const header = read(16, 0);
  const tree = JSON.parse(read(header.readUInt32LE(12), 16));
  function entry(parts) {
    let node = tree;
    for (const part of parts) node = node.files[part];
    return read(node.size, 8 + header.readUInt32LE(4) + Number(node.offset));
  }
  if (JSON.parse(entry(['package.json'])).version !== '5.1.6') throw Error('Recheck Blockbench version');
  map = JSON.parse(entry(['dist', 'bundle.js.map']));
} finally { fs.closeSync(fd); }
function source(name) {
  const i = map.sources.indexOf(name);
  if (i < 0) throw Error('Missing installed source: ' + name);
  return map.sourcesContent[i];
}
if (!source('../js/io/format.ts').includes("'euler_order', {default: 'ZYX'}")
    || source('../js/formats/generic.ts').includes('euler_order')
    || !source('../js/outliner/types/cube.js').includes('mesh.rotation.order = Format.euler_order')) {
  throw Error('Changed free-model cube rotation semantics');
}
const THREE = await import('data:text/javascript;base64,' + Buffer.from(
  source('../node_modules/three/build/three.module.js')).toString('base64'));
const controller = source('../js/outliner/outliner.js');
const start = controller.indexOf('\n\tupdateTransform(element) {', controller.indexOf('class NodePreviewController'));
const end = controller.indexOf('\n\tupdateVisibility(', start);
if (start < 0 || end < start) throw Error('Missing preview transform method');
const math = Object.create(Math);
math.degToRad = THREE.MathUtils.degToRad;
const project = {model_3d: new THREE.Object3D()};
const update = new Function('Math', 'Format', 'Project', 'OutlinerNode',
  'return function ' + controller.slice(start, end).trim())(math, {bone_rig: false}, project, class {});
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const mesh = new THREE.Object3D();
mesh.rotation.order = 'ZYX';
update.call({dispatchEvent() {}}, {mesh, origin: input.origin, rotation: input.rotation,
  getTypeBehavior: kind => kind === 'movable' || kind === 'rotatable'});
const origin = new THREE.Vector3(...input.origin);
// Cube.updateGeometry subtracts origin before the preview transform.
const points = input.points.map(point => new THREE.Vector3(...point).sub(origin).applyMatrix4(mesh.matrixWorld).toArray());
console.log(JSON.stringify({points, blockbench: '5.1.6', three: THREE.REVISION, editor_ui_verified: false}));
