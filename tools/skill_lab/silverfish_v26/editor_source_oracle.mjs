/** Actual installed editor UV/cube transform and exact triangle-index control. */
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
const [source,archive,uvOracle,output] = process.argv.slice(2);
if(fs.existsSync(output))throw Error('Never overwrite evidence');
const doc=JSON.parse(fs.readFileSync(source,'utf8'));
const rawUV=execFileSync(process.execPath,[uvOracle,archive],{input:JSON.stringify({width:doc.resolution.width,height:doc.resolution.height,elements:doc.elements}),encoding:'utf8'});
const uv=JSON.parse(rawUV);
const fd=fs.openSync(archive,'r');
function read(size,offset){const b=Buffer.alloc(size);if(fs.readSync(fd,b,0,size,offset)!==size)throw Error('Short ASAR');return b;}
const h=read(16,0),tree=JSON.parse(read(h.readUInt32LE(12),16));
function entry(parts){let e=tree;for(const p of parts)e=e.files[p];return read(e.size,8+h.readUInt32LE(4)+Number(e.offset));}
if(JSON.parse(entry(['package.json'])).version!=='5.1.6')throw Error('Version changed');
const raw=entry(['dist','bundle.js.map']);fs.closeSync(fd);
const map=JSON.parse(raw);
function contents(name){const i=map.sources.indexOf(name);if(i<0)throw Error('Source missing');return map.sourcesContent[i];}
const threeSource=contents('../node_modules/three/build/three.module.js');
const THREE=await import('data:text/javascript;base64,'+Buffer.from(threeSource).toString('base64'));
const indexGeometry=new THREE.BoxGeometry(1,1,1),indexProof=[];
for(let i=0;i<6;i++){
  const triangles=Array.from(indexGeometry.index.array.slice(i*6,i*6+6),v=>v-i*4),edges=[];
  for(let t=0;t<6;t+=3)for(let j=0;j<3;j++)edges.push([triangles[t+j],triangles[t+(j+1)%3]]);
  const boundary=edges.filter(([a,b])=>!edges.some(([c,d])=>c===b&&d===a));
  const loop=[0];while(loop.length<4)loop.push(boundary.find(([a,b])=>a===loop.at(-1))[1]);
  if(JSON.stringify(loop)!=='[0,2,3,1]')throw Error('Actual official index contract changed');
  indexProof.push({face_index:i,triangles,boundary:loop});
}
const text=contents('../js/outliner/outliner.js');
const a=text.indexOf('\n\tupdateTransform(element) {',text.indexOf('class NodePreviewController')),b=text.indexOf('\n\tupdateVisibility(',a);
if(a<0||b<a)throw Error('Transform source boundary changed');
const math=Object.create(Math);math.degToRad=THREE.MathUtils.degToRad;
const project={model_3d:new THREE.Object3D()};
const update=new Function('Math','Format','Project','OutlinerNode','return function '+text.slice(a,b).trim())(math,{bone_rig:false},project,class{});
const cubes=new Map(doc.elements.map(e=>[e.uuid,e]));
const elements=uv.elements.map(e=>{
  const cube=cubes.get(e.uuid),mesh=new THREE.Object3D();mesh.rotation.order='ZYX';
  update.call({dispatchEvent(){}},{mesh,origin:cube.origin,rotation:cube.rotation,getTypeBehavior:k=>k==='movable'||k==='rotatable'});
  const origin=new THREE.Vector3(...cube.origin),faces={};
  for(const [face,rows]of Object.entries(e.faces))faces[face]=[0,2,3,1].map(i=>[...new THREE.Vector3(...rows[i].slice(0,3)).sub(origin).applyMatrix4(mesh.matrixWorld).toArray(),...rows[i].slice(3)]);
  return {uuid:e.uuid,name:cube.name,rig_bone:cube.rig_bone,faces};
});
const hash=v=>createHash('sha256').update(v).digest('hex');
fs.writeFileSync(output,JSON.stringify({schema:'silverfish.v26.official-source-oracle.v1',source_sha256:hash(fs.readFileSync(source)),source_map_sha256:hash(raw),three_source_sha256:hash(threeSource),uv_oracle_source_map_sha256:uv.source_sha256,blockbench:'5.1.6',three:THREE.REVISION,indexProof,elements,display_mapping:'source author (x,y,z)->Blender (x,-z,y), proper determinant+1; use official outward [0,2,3,1] with XYZUV together',scope:'Actual installed editor updateUV/setShape/cube preview updateTransform, zero rest-bone transforms only; no UI import/GeckoLib parser/runtime pose claim'},null,2),{flag:'wx'});
console.log(JSON.stringify({source_sha256:hash(fs.readFileSync(source)),cuboids:elements.length,quads:elements.length*6,actual_indices_verified:true,editor_UI_import:false}));
