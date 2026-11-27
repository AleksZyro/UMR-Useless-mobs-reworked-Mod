/** Explicit opt-in, millisecond-grid LINEAR diagnostic. Not runtime promotion.
 * Derived from unchanged blockbench_animation_export.mjs SHA256
 * 768fc571005b9fbe40c370f6d70094887cfd2cbefa6904109f14d2b91e68a4ac.
 * Same installed compiler; a distinct time domain, not relaxed audit tolerances.
 */
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const [inputPath, outputPath, archivePath, pluginPath, optIn] = process.argv.slice(2);
if (!pluginPath || optIn !== '--millisecond-linear-v01' || process.argv.length !== 7)
  throw Error('Explicit --millisecond-linear-v01 required after four paths');
if (fs.existsSync(outputPath)) throw Error('Never overwrite animation output');
const input = fs.readFileSync(inputPath);
const doc = JSON.parse(input);
const groups = new Map(), names = new Set();
function walk(nodes) {
  for (const node of nodes) {
    if (typeof node === 'string') continue;
    if (groups.has(node.uuid) || names.has(node.name)) throw Error('Duplicate bone');
    groups.set(node.uuid, node); names.add(node.name); walk(node.children || []);
  }
}
walk(doc.outliner || []);
if (!doc.animations?.length) throw Error('No authored animation');
const fd = fs.openSync(archivePath, 'r');
function read(size, offset) {
  const data = Buffer.alloc(size);
  if (fs.readSync(fd, data, 0, size, offset) !== size) throw Error('Short archive read');
  return data;
}
let map, mapBytes;
try {
  const h = read(16, 0), tree = JSON.parse(read(h.readUInt32LE(12), 16));
  function entry(parts) {
    let item = tree;
    for (const part of parts) item = item.files[part];
    return read(item.size, 8+h.readUInt32LE(4)+Number(item.offset));
  }
  if (JSON.parse(entry(['package.json'])).version !== '5.1.6') throw Error('Recheck editor version');
  mapBytes = entry(['dist', 'bundle.js.map']); map = JSON.parse(mapBytes);
} finally { fs.closeSync(fd); }
function source(name) {
  const i = map.sources.indexOf(name);
  if (i < 0) throw Error('Missing installed source');
  return map.sourcesContent[i];
}
function between(text, start, end) {
  const a = text.indexOf(start), b = text.indexOf(end, a+start.length);
  if (a < 0 || b < a) throw Error('Installed method boundary changed');
  return text.slice(a, b).trim().replace(/,$/, '');
}
const pluginBytes = fs.readFileSync(pluginPath);
const plugin = pluginBytes.toString('utf8').replaceAll('\r\n', '\n');
if (!plugin.includes('const GECKOLIB_MODEL_ID = "geckolib_model"')) throw Error('Changed plugin format');
const geckoMethods = between(plugin, 'function geckolibGetArray(', '\nfunction keyframeCompileBedrock(')
  + '\n' + between(plugin, 'function keyframeCompileBedrock(', '\nfunction ');
const compilerEnd = geckoMethods.indexOf('\n}', geckoMethods.indexOf('function keyframeCompileBedrock('));
if (compilerEnd < 0) throw Error('Missing plugin compiler end');
const compileKey = new Function('Format', '_constants__WEBPACK_IMPORTED_MODULE_4__',
  '_easing__WEBPACK_IMPORTED_MODULE_3__', 'invertMolang',
  geckoMethods.slice(0, compilerEnd+3)+'\nreturn keyframeCompileBedrock;')(
  {id:'geckolib_model'}, {GECKOLIB_MODEL_ID:'geckolib_model'}, {isArgsEasing:()=>false}, v=>-Number(v));
const math = Object.create(Math);
math.roundTo = (v, places) => Math.round(v*10**places)/10**places;
const codecText = source('../js/formats/bedrock/bedrock_animation.js');
const compileAnimation = new Function('Math', 'Animator', 'EffectAnimator', 'settings', 'Blockbench',
  'return function '+between(codecText, 'compileAnimation(animation) {', '\n\tcompileFile('))(
  math, {possible_channels:{rotation:true,position:true,scale:true}}, class {},
  {animation_sample_rate:{value:20}}, {dispatchEvent(){}});
const compileFile = new Function('return function '+between(codecText, 'compileFile(animations) {', '\n\tsaveAnimation('))();
Object.defineProperty(Array.prototype, 'allEqual', {value(v){return this.every(x=>x===v);}});
const animationNames = new Set();
const animations = doc.animations.map(raw => {
  if (animationNames.has(raw.name) || !raw.name || !Number.isFinite(raw.length) || raw.length <= 0
      || !['once','loop','hold'].includes(raw.loop) || ![20,40].includes(raw.snapping)
      || raw.anim_time_update || raw.blend_weight || raw.start_delay || raw.loop_delay) throw Error('Unsupported animation properties');
  animationNames.add(raw.name);
  const animation = structuredClone(raw);
  animation.getMaxLength = () => animation.length;
  animation.sampleIK = () => ({});
  for (const [id, animator] of Object.entries(animation.animators)) {
    if (animator.type !== 'bone' || !groups.has(id) || animator.name !== groups.get(id).name
        || animator.rotation_global) throw Error('Missing bone or unsupported animator');
    animator.getGroup = () => groups.get(id);
    const times = new Set();
    for (const channel of ['rotation','position','scale']) animator[channel] = [];
    for (const key of animator.keyframes) {
      if (!['rotation','position','scale'].includes(key.channel) || key.interpolation !== 'linear'
          || !Number.isFinite(key.time) || key.time < 0 || key.time > raw.length
          || Math.abs(key.time*1000-Math.round(key.time*1000)) > 1e-7
          || key.data_points?.length !== 1 || key.bezier || key.easingArgs?.length
          || (key.easing || 'linear') !== 'linear') throw Error('Unsupported millisecond-linear keyframe');
      const values = ['x','y','z'].map(a=>key.data_points[0][a]);
      if (!values.every(v=>typeof v === 'number' && Number.isFinite(v))) throw Error('Numeric values only; no expressions');
      const timeKey = key.channel+':'+key.time;
      if (times.has(timeKey)) throw Error('Duplicate channel time');
      times.add(timeKey);
      key.transform = true;
      key.easing ||= 'linear';
      key.getArray = () => values.slice();
      key.getTimecodeString = () => Number.isInteger(key.time) ? key.time+'.0' : String(key.time);
      key.compileBedrockKeyframe = compileKey;
      animator[key.channel].push(key);
    }
  }
  return animation;
});
const output = compileFile.call({compileAnimation}, animations);
fs.writeFileSync(outputPath, JSON.stringify(output, null, 2), {flag:'wx'});
console.log(JSON.stringify({clips:Object.keys(output.animations), source_sha256:createHash('sha256').update(input).digest('hex'),
  editor_sha256:createHash('sha256').update(mapBytes).digest('hex'), plugin_sha256:createHash('sha256').update(pluginBytes).digest('hex'),
  editor_ui_verified:false, scope:'installed_official_millisecond_linear_animation_export_v01'}));
