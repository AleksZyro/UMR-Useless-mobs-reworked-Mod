/** Installed Blockbench 5.1.6 cube position/UV oracle. No UI or uploads.
 * Input: {width,height,elements}. Output is unrotated author coordinates with
 * image-top-origin UVs; deliberately excludes animation/parent transforms.
 */
import fs from 'node:fs';
import crypto from 'node:crypto';
const fd = fs.openSync(process.argv[2], 'r');
function read(size, offset) {
  const data = Buffer.alloc(size);
  if (fs.readSync(fd, data, 0, size, offset) !== size) throw Error('Short ASAR read');
  return data;
}
let map, hash;
try {
  const header = read(16, 0);
  const tree = JSON.parse(read(header.readUInt32LE(12), 16));
  function entry(parts) {
    let item = tree;
    for (const part of parts) item = item.files[part];
    return read(item.size, 8 + header.readUInt32LE(4) + Number(item.offset));
  }
  if (JSON.parse(entry(['package.json'])).version !== '5.1.6') throw Error('Recheck editor version');
  const bytes = entry(['dist', 'bundle.js.map']);
  hash = crypto.createHash('sha256').update(bytes).digest('hex');
  map = JSON.parse(bytes);
} finally { fs.closeSync(fd); }
function source(name) {
  const i = map.sources.indexOf(name);
  if (i < 0) throw Error('Missing source: ' + name);
  return map.sourcesContent[i];
}
const THREE = await import('data:text/javascript;base64,' + Buffer.from(
  source('../node_modules/three/build/three.module.js')).toString('base64'));
const shapeSource = source('../js/util/three_custom.js');
const a = shapeSource.indexOf('THREE.BufferGeometry.prototype.setShape = function');
const b = shapeSource.indexOf('\nObject.assign(', a);
if (a < 0 || b < a) throw Error('Shape method boundary changed');
new Function('THREE', shapeSource.slice(a, b))(THREE);
const cubeSource = source('../js/outliner/types/cube.js');
const c = cubeSource.indexOf('\n\tupdateUV(element, animation = true) {');
const d = cubeSource.indexOf('\n\tupdateHighlight(', c);
if (c < 0 || d < c) throw Error('UV method boundary changed');
const faceOrder = source('../js/preview/canvas.js').match(/face_order: (\[[^\]]+\])/);
if (!faceOrder) throw Error('Missing face order');
const order = JSON.parse(faceOrder[1].replaceAll("'", '"'));
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const Project = {texture_width: input.width, texture_height: input.height, view_mode: 'textured'};
const updateUV = new Function('Project', 'Canvas', 'Format', 'Texture',
  'return function ' + cubeSource.slice(c, d).trim().replace(/,$/, ''))(
  Project, {face_order: order}, {}, class {});
const results = input.elements.map(data => {
  if (data.type !== 'cube' || data.box_uv || data.inflate || data.rescale
      || data.stretch?.some(x => x !== 1)) throw Error('Only plain face-UV cuboids');
  const element = structuredClone(data);
  const geometry = new THREE.BoxGeometry(1, 1, 1);
  // Actual setShape, in the unrotated author frame (no origin subtraction).
  geometry.setShape(element.from, element.to);
  element.mesh = {geometry};
  for (const face of Object.values(element.faces)) {
    if (![0, 90, 180, 270].includes(face.rotation ?? 0)) throw Error('Invalid face rotation');
    face.rotation ??= 0;
    face.getTexture = () => null;
  }
  updateUV.call({dispatchEvent() {}, updatePixelGrid() {}}, element, false);
  const faces = {};
  order.forEach((name, index) => {
    if (element.faces[name].texture === null) return;
    faces[name] = Array.from({length: 4}, (_, i) => {
      const v = index * 4 + i;
      return [...geometry.attributes.position.array.slice(v*3, v*3+3),
        geometry.attributes.uv.array[v*2], 1-geometry.attributes.uv.array[v*2+1]];
    });
  });
  geometry.dispose();
  return {uuid: data.uuid, faces};
});
console.log(JSON.stringify({elements: results, blockbench: '5.1.6', source_sha256: hash,
  editor_ui_verified: false, transforms_applied: false}));
