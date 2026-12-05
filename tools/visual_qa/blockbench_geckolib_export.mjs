/** Headless installed-official-code geometry export. Not an editor UI test.
 * No free meshes, format coercion, voxelisation, or handwritten geometry JSON.
 */
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
const [sourcePath, outputPath, archivePath, pluginPath] = process.argv.slice(2);
if (!pluginPath) throw Error('Expected source, output, installed app.asar, GeckoLib plugin');
if (fs.existsSync(outputPath)) throw Error('Output exists; never overwrite a reviewed export');
const raw = fs.readFileSync(sourcePath);
const doc = JSON.parse(raw);
if (!doc.elements?.length || doc.elements.some(e=>e.type!=='cube')) throw Error('Unsupported free mesh/non-cube: official export would lose geometry');
function vector(v) { return Array.isArray(v)&&v.length===3&&v.every(Number.isFinite); }
const elements = new Map();
class Cube {
  static all = [];
  constructor(e) {
    if (!vector(e.from)||!vector(e.to)||!vector(e.rotation||[0,0,0])
        || e.rescale || e.stretch?.some(v=>v!==1) || e.export===false || e.box_uv
        || e.inflate || Object.values(e.faces).some(f=>f.rotation || (f.texture!==0 && f.texture!==null))) {
      throw Error('Unsupported cube property; no silent conversion');
    }
    Object.assign(this, structuredClone(e));
    this.rotation ||= [0,0,0]; this.origin ||= [0,0,0]; this.export=true;
    if (!vector(this.origin)) throw Error('Invalid cube pivot');
    for (const face of Object.values(this.faces)) {
      if (!Array.isArray(face.uv)||face.uv.length!==4||!face.uv.every(Number.isFinite)) throw Error('Invalid face UV');
      face.uv_size=[face.uv[2]-face.uv[0],face.uv[3]-face.uv[1]];
    }
  }
  size() {return this.to.map((v,i)=>v-this.from[i]);}
}
for (const e of doc.elements) {
  if (elements.has(e.uuid)) throw Error('Duplicate element UUID');
  const cube=new Cube(e); elements.set(e.uuid,cube); Cube.all.push(cube);
}
class Group {static all=[];}
const owners=new Set(), names=new Set();
function visit(nodes,parent={type:'root'}) {
  return nodes.map(node=>{
    if (typeof node==='string') {
      if (!elements.has(node)||owners.has(node)||parent.type!=='group') throw Error('Missing/duplicate/unowned cube');
      owners.add(node); return elements.get(node);
    }
    if (!vector(node.origin)||!vector(node.rotation||[0,0,0])||node.export===false||names.has(node.name)) throw Error('Invalid group');
    names.add(node.name);
    const group=Object.assign(new Group(),structuredClone(node),{type:'group',parent,export:true});
    group.rotation ||= [0,0,0]; Group.all.push(group);
    group.children=visit(node.children||[],group); return group;
  });
}
const roots=visit(doc.outliner);
if (owners.size!==elements.size) throw Error('Unowned geometry would disappear');
Object.defineProperty(Array.prototype,'allEqual',{value(v){return this.every(e=>e===v);}});
Object.defineProperty(Array.prototype,'allAre',{value(fn){return this.every(fn);}});
const fd=fs.openSync(archivePath,'r');
function read(size,offset) {const b=Buffer.alloc(size); if(fs.readSync(fd,b,0,size,offset)!==size)throw Error('Short archive read');return b;}
let map, mapBytes, blockbenchVersion;
try {
  const h=read(16,0), tree=JSON.parse(read(h.readUInt32LE(12),16));
  function entry(parts) {let e=tree; for(const p of parts)e=e.files[p];return read(e.size,8+h.readUInt32LE(4)+Number(e.offset));}
  blockbenchVersion=JSON.parse(entry(['package.json'])).version;
  if(!['5.1.6','5.2.2'].includes(blockbenchVersion))throw Error('Recheck installed Blockbench version');
  mapBytes=entry(['dist','bundle.js.map']);map=JSON.parse(mapBytes);
} finally {fs.closeSync(fd);}
const code=map.sourcesContent[map.sources.indexOf('../js/formats/bedrock/bedrock.js')];
function slice(start,end) {const a=code.indexOf(start),b=code.indexOf(end,a);if(a<0||b<=a)throw Error('Official codec changed');return code.slice(a,b);}
const project={texture_width:doc.resolution.width,texture_height:doc.resolution.height,box_uv:false,display_settings:{}};
class Empty {}
class OneLiner {constructor(value){Object.assign(this,value);}}
const bindings={Project:project,Cube,Group,BoundingBox:Empty,Locator:Empty,NullObject:Empty,TextureMesh:Empty,
  oneLiner:OneLiner,settings:{export_empty_groups:{value:true}}};
const fragments=slice('function compileCube(cube, bone)', 'let entity_file_codec');
const helpers=new Function(...Object.keys(bindings),fragments+';return {compileGroup};')(...Object.values(bindings));
const versionFn=new Function('Format','DisplayMode','Project','Cube','Group',
  slice('function getFormatVersion()', 'function applyOffset')+';return getFormatVersion;')(
    {display_mode:false},{slots:[]},project,Cube,Group);
const plugin=fs.readFileSync(pluginPath,'utf8');
if (!plugin.includes('const codec = Codecs.bedrock;')) throw Error('GeckoLib codec association changed');
const p0=plugin.indexOf('function onBedrockCompile(e)'),p1=plugin.indexOf('function monkeypatchProjectWindowClick()',p0);
if(p0<0||p1<=p0)throw Error('GeckoLib compile hook changed');
const hook=new Function(plugin.slice(p0,p1)+';return onBedrockCompile;')();
const dependencies={...bindings,getAllGroups:()=>Group.all,Outliner:{root:roots},OutlinerElement:Empty,
  getFormatVersion:versionFn,DisplayMode:{slots:[]},compileGroup:helpers.compileGroup};
const compileBody=slice('\n\tcompile(options)', '\n\toverwrite(').trim().replace(/,$/,'');
const compile=new Function(...Object.keys(dependencies),'return function '+compileBody)(...Object.values(dependencies));
const identifier=path.basename(outputPath).replace(/\.geo\.json$/,'').replace(/[^a-z0-9_]/gi,'_').toLowerCase();
const result=compile.call({context:{model_identifier:identifier},dispatchEvent(name,event){if(name==='compile')hook(event);}},
  {raw:true,visible_box:false});
const count=result['minecraft:geometry'][0].bones.reduce((n,b)=>n+(b.cubes?.length||0),0);
if(count!==elements.size)throw Error('Official codec lost geometry');
fs.mkdirSync(path.dirname(outputPath),{recursive:true});
fs.writeFileSync(outputPath,JSON.stringify(result,null,2),{flag:'wx'});
const hash=b=>createHash('sha256').update(b).digest('hex');
console.log(JSON.stringify({cubes:count,bones:Group.all.length,format:result.format_version,
  blockbench_version:blockbenchVersion,
  source_sha256:hash(raw),blockbench_source_sha256:hash(mapBytes),plugin_sha256:hash(plugin),
  editor_ui_verified:false,animation_exported:false,visible_bounds_computed:false}));
