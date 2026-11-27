/** Execute installed Blockbench 5.1.6 geometry/UV methods, without opening UI. */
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
  if (JSON.parse(entry(['package.json'])).version !== '5.1.6') throw Error('Recheck installed version');
  map = JSON.parse(entry(['dist', 'bundle.js.map']));
} finally { fs.closeSync(fd); }
function source(name) {
  const i = map.sources.indexOf(name);
  if (i < 0) throw Error('Missing installed source');
  return map.sourcesContent[i];
}
const THREE = await import('data:text/javascript;base64,' + Buffer.from(
  source('../node_modules/three/build/three.module.js')).toString('base64'));
const text = source('../js/outliner/types/mesh.js');
function method(startToken, endToken, bindings) {
  const start = text.indexOf('\n\t' + startToken);
  const end = text.indexOf('\n\t' + endToken, start);
  if (start < 0 || end <= start) throw Error('Installed method boundary changed');
  let body = text.slice(start, end).trim().replace(/,$/, '');
  return new Function(...Object.keys(bindings), 'return function ' + body)(...Object.values(bindings));
}
Object.defineProperty(Array.prototype, 'empty', {value() { this.length = 0; return this; }});
Object.defineProperty(Array.prototype, 'V3_subtract', {value(v) { for (let i=0;i<3;i++) this[i]-=v[i]; return this; }});
const input = JSON.parse(fs.readFileSync(0,'utf8'));
const project = {view_mode:'textured', texture_width:input.width, texture_height:input.height};
const normal = method('getNormal(normalize, alt_tri)', 'getBoundingRect()', {});
const updateGeometry = method('updateGeometry(element, vertex_offsets)', 'updateFaces(', {
  THREE, Toolbox:{selected:{id:'move_tool'}}, Project:project, ArmatureBone:{all:[]},
  Mesh:{preview_controller:{updateHighlight(){},updatePixelGrid(){}}}
});
const updateUV = method('updateUV(element)', 'updateSelection(element)', {THREE,Project:project,Texture:class {}});
const results = [];
for (const data of input.elements) {
  if (data.type !== 'mesh' || Object.values(data.faces).some(f=>f.vertices.length!==3)) throw Error('Only authored triangles');
  const element = structuredClone(data);
  element.shading = 'flat';
  element.mesh = {geometry:new THREE.BufferGeometry(),
    outline:{geometry:new THREE.BufferGeometry(),vertex_order:[]},
    vertex_points:{geometry:new THREE.BufferGeometry()}};
  element.mesh.geometry.setAttribute('highlight',new THREE.BufferAttribute(new Uint8Array([0]),1));
  for (const face of Object.values(element.faces)) {
    face.mesh = element;
    // Three-vertex faces have no alternate quad order. The real getNormal and
    // preview methods below still perform their own numeric computations.
    face.getSortedVertices = () => face.vertices;
    face.getNormal = normal;
    face.getTexture = () => null;
  }
  const controller = {dispatchEvent(){},updatePixelGrid(){}};
  updateGeometry.call(controller,element);
  updateUV.call(controller,element);
  const geo = element.mesh.geometry;
  results.push({positions:[...geo.attributes.position.array], indices:[...geo.index.array],
    uvs:[...geo.attributes.uv.array], normals:[...geo.attributes.normal.array]});
}
console.log(JSON.stringify({results,blockbench:'5.1.6',three:THREE.REVISION,editor_ui_verified:false}));
