/** Read-only installed THREE BoxGeometry triangle-index proof; no model edits. */
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const [archive,output] = process.argv.slice(2);
if (fs.existsSync(output)) throw Error('Never overwrite evidence');
const fd=fs.openSync(archive,'r');
function read(size,offset) {const b=Buffer.alloc(size);if(fs.readSync(fd,b,0,size,offset)!==size)throw Error('Short ASAR');return b;}
const h=read(16,0),tree=JSON.parse(read(h.readUInt32LE(12),16));
function entry(parts) {let e=tree;for(const p of parts)e=e.files[p];return read(e.size,8+h.readUInt32LE(4)+Number(e.offset));}
if (JSON.parse(entry(['package.json'])).version!=='5.1.6')throw Error('Editor version changed');
const raw=entry(['dist','bundle.js.map']);
fs.closeSync(fd);
const map=JSON.parse(raw),source=map.sourcesContent[map.sources.indexOf('../node_modules/three/build/three.module.js')];
const THREE=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const geometry=new THREE.BoxGeometry(4,6,8);
const faces=[];
for(let i=0;i<6;i++) {
  const triangles=Array.from(geometry.index.array.slice(i*6,i*6+6),v=>v-i*4);
  const directed=[];
  for(let t=0;t<6;t+=3)for(let j=0;j<3;j++)directed.push([triangles[t+j],triangles[t+(j+1)%3]]);
  const boundary=directed.filter(([a,b])=>!directed.some(([c,d])=>c===b&&d===a));
  const loop=[0];while(loop.length<4)loop.push(boundary.find(e=>e[0]===loop.at(-1))[1]);
  if(JSON.stringify(loop)!=='[0,2,3,1]')throw Error('Unexpected exact official boundary');
  faces.push({index:i,triangles,directed_outer_boundary:boundary,official_outward_perimeter:loop});
}
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
fs.writeFileSync(output,JSON.stringify({schema:'cavebird.official-box-index-proof.v1',blockbench:'5.1.6',three:THREE.REVISION,source_map_sha256:hash(raw),three_source_sha256:hash(source),faces,author_to_blender:'(x,y,z)->(x,z,y)/16',display_determinant:-1,display_winding:'Reverse official outward [0,2,3,1] to [0,1,3,2] while moving UV with XYZ; necessary under declared reflection',PCA_used:false,source_model_changed:false,editor_UI_verified:false},null,2),{flag:'wx'});
console.log('OFFICIAL_INDEX_PROBE_PASS six_actual_face_boundaries reflection_requires_reverse');
