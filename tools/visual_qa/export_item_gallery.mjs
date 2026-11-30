// Headless PNG export for the UMR item gallery (Modelle/Blockbench/item_gallery).
//
// Starts its own static HTTP server on 127.0.0.1 and its own headless Chromium (Playwright's
// chrome-headless-shell / chromium from %LOCALAPPDATA%\ms-playwright, or CHROME_PATH), drives the
// page through the DevTools protocol and writes PNGs. No shared browser tab, no network besides the
// three.js CDN script the page loads.
//
// Usage:
//   node tools/visual_qa/export_item_gallery.mjs [--out DIR] [--preset audit|sheets|items]
//        [--items id1,id2] [--views gui,third,first,ground,fixed,head] [--size 800x500] [--gui 128]
//   python tools/visual_qa/build_item_gallery.py must have been run first (writes data/items.js).
//
// Presets: sheets = per-set contact sheets for every view + armor sets front/back/side;
//          items  = one PNG per item and view; audit = sheets + items (default).
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "..", "..");
const GALLERY = path.join(ROOT, "Modelle", "Blockbench", "item_gallery");

function arg(name, def) {
  const i = process.argv.indexOf("--" + name);
  return i >= 0 ? process.argv[i + 1] : def;
}
const OUT = path.resolve(arg("out", path.join(GALLERY, "shots")));
const PRESET = arg("preset", "audit");
const ONLY = arg("items", "") ? arg("items").split(",") : null;
const VIEWS = arg("views", "gui,third,third_side,first,ground,fixed").split(",");
const [W, H] = arg("size", "800x500").split("x").map(Number);
const GUI = Number(arg("gui", "128"));

function findChrome() {
  if (process.env.CHROME_PATH && fs.existsSync(process.env.CHROME_PATH)) return process.env.CHROME_PATH;
  const base = path.join(process.env.LOCALAPPDATA || path.join(os.homedir(), "AppData", "Local"), "ms-playwright");
  if (fs.existsSync(base)) {
    const dirs = fs.readdirSync(base).filter(d => /^chromium(_headless_shell)?-\d+$/.test(d)).sort((a, b) =>
      Number(b.split("-")[1]) - Number(a.split("-")[1]) || (a.includes("headless") ? -1 : 1));
    for (const d of dirs) {
      for (const rel of ["chrome-headless-shell-win64/chrome-headless-shell.exe", "chrome-win64/chrome.exe",
                         "chrome-headless-shell-linux64/chrome-headless-shell", "chrome-linux/chrome"]) {
        const p = path.join(base, d, rel);
        if (fs.existsSync(p)) return p;
      }
    }
  }
  throw new Error("no Chromium found: set CHROME_PATH or install Playwright browsers");
}

const MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png" };
function serve(dir) {
  const server = http.createServer((req, res) => {
    const rel = decodeURIComponent(new URL(req.url, "http://x").pathname).replace(/^\/+/, "") || "index.html";
    const file = path.resolve(dir, rel);
    if (!file.startsWith(path.resolve(dir)) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
      res.writeHead(404); res.end(); return;
    }
    res.writeHead(200, { "Content-Type": MIME[path.extname(file)] || "application/octet-stream" });
    fs.createReadStream(file).pipe(res);
  });
  return new Promise(r => server.listen(0, "127.0.0.1", () => r(server)));
}

class CDP {
  constructor(url) { this.ws = new WebSocket(url); this.id = 0; this.pending = new Map();
    this.ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && this.pending.has(m.id)) {
      const { res, rej } = this.pending.get(m.id); this.pending.delete(m.id); m.error ? rej(new Error(m.error.message)) : res(m.result); } };
    this.open = new Promise((r, j) => { this.ws.onopen = r; this.ws.onerror = j; }); }
  send(method, params = {}) { const id = ++this.id; this.ws.send(JSON.stringify({ id, method, params }));
    return new Promise((res, rej) => this.pending.set(id, { res, rej })); }
  async eval(expr) {
    const r = await this.send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  }
}

async function main() {
  if (!fs.existsSync(path.join(GALLERY, "data", "items.js"))) throw new Error("run python tools/visual_qa/build_item_gallery.py first");
  fs.mkdirSync(OUT, { recursive: true });
  const server = await serve(GALLERY);
  const port = server.address().port;
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "umr-item-gallery-"));
  const chrome = spawn(findChrome(), ["--headless", "--remote-debugging-port=0", `--user-data-dir=${profile}`,
    "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--no-first-run",
    "--window-size=1280,900", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  const wsUrl = await new Promise((res, rej) => {
    let buf = ""; const t = setTimeout(() => rej(new Error("chrome did not start")), 30000);
    chrome.stderr.on("data", d => { buf += d; const m = buf.match(/DevTools listening on (ws:\/\/\S+)/); if (m) { clearTimeout(t); res(m[1]); } });
  });
  const httpBase = wsUrl.replace(/^ws:\/\/([^/]+).*/, "http://$1");
  const targets = await (await fetch(httpBase + "/json/list")).json();
  const page = new CDP(targets.find(t => t.type === "page").webSocketDebuggerUrl);
  await page.open;
  await page.send("Runtime.enable");
  const errors = [];
  page.ws.addEventListener("message", e => { const m = JSON.parse(e.data);
    if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); });
  await page.send("Page.navigate", { url: `http://127.0.0.1:${port}/index.html` });
  for (let i = 0; i < 200; i++) {
    if (await page.eval("!!(window.gallery && window.gallery.ready)").catch(() => false)) break;
    await new Promise(r => setTimeout(r, 150));
  }
  await page.eval("window.gallery.ready");
  const info = await page.eval(`(() => ({ items: gallery.data.items.map(i => ({ id: i.id, set: i.set, kind: i.kind, frame_of: i.frame_of || null,
     armor: !!i.armor, crown: !!((i.curio && /crown|krone|king/.test(i.id)) || (i.armor && i.armor.model_key === 'crown')), group: i.armor ? gallery.armorGroup(i.id) : null })), sets: gallery.data.sets }))()`);
  const save = (name, dataUrl) => { const f = path.join(OUT, name); fs.mkdirSync(path.dirname(f), { recursive: true });
    fs.writeFileSync(f, Buffer.from(dataUrl.split(",")[1], "base64")); written.push(path.relative(OUT, f).split(path.sep).join("/")); };
  const written = [];
  const items = info.items.filter(i => ONLY ? ONLY.includes(i.id) : !i.frame_of); // override models (e.g. *_blocking) only when listed
  const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
  if (PRESET === "audit" || PRESET === "sheets") {
    for (const set of info.sets) {
      const ids = items.filter(i => i.set === set).map(i => i.id);
      if (!ids.length) continue;
      for (const v of VIEWS) {
        const opts = v === "gui" ? { cell: 96, cols: 8 } : { cell: 180, cols: 4 };
        save(`sheets/${slug(set)}__${v}.png`, await page.eval(`gallery.sheet(${JSON.stringify(Object.assign({ ids, view: v, title: set + " · " + v }, opts))})`));
      }
    }
    const groups = new Map();
    for (const i of items.filter(i => i.armor)) groups.set(i.group.join("+"), i.group);
    for (const [, g] of groups) for (const v of ["armor_front", "armor_back", "armor_side"])
      save(`armor/${g[0].replace(/_(helmet|chestplate|leggings|boots)$/, "")}__${v}.png`,
        await page.eval(`gallery.render({ item: ${JSON.stringify(g[0])}, view: ${JSON.stringify(v)}, items: ${JSON.stringify(g)}, w: 520, h: 640 })`));
    for (const i of items.filter(i => i.crown))
      for (const yaw of [-30, 150]) save(`head/${i.id}__head_${yaw < 0 ? "front" : "back"}.png`,
        await page.eval(`gallery.render({ item: ${JSON.stringify(i.id)}, view: 'head', yaw: ${yaw}, w: 520, h: 520 })`));
  }
  if (PRESET === "armorqa") { // one sheet per worn armor set: front, back, side, walk frame, close-up
    const groups = new Map();
    for (const i of items.filter(i => i.armor && !i.crown)) groups.set(i.group.join("+"), i.group.filter(id => !ONLY || ONLY.includes(id)));
    const walk = { right_leg: [0.5, 0, 0], left_leg: [-0.5, 0, 0], right_arm: [-0.5, 0, 0.05], left_arm: [0.5, 0, -0.05], head: [0.05, -0.3, 0] };
    const shots = [["front", { view: "armor_front", dist: 5.4 }], ["back", { view: "armor_back", dist: 5.4 }],
      ["side", { view: "armor_side", dist: 5.4 }], ["walk", { view: "armor_front", yaw: -55, dist: 5.4, poses: walk }],
      ["close-up", { view: "armor_front", yaw: -28, dist: 3.0, camY: 1.45, lookY: 1.22 }]];
    for (const [, g] of groups) {
      const name = g[0].replace(/_(helmet|chestplate|leggings|boots|brustpanzer)$/, "");
      save(`armorqa/${name}.png`, await page.eval(`(async () => {
        const shots = ${JSON.stringify(shots)}, cw = 300, ch = 400, th = 28;
        const c = document.createElement("canvas"); c.width = cw * shots.length; c.height = ch + th + 22;
        const g = c.getContext("2d"); g.fillStyle = "#2b2f33"; g.fillRect(0, 0, c.width, c.height); g.imageSmoothingEnabled = false;
        g.fillStyle = "#fff"; g.font = "bold 16px Consolas, monospace"; g.fillText(${JSON.stringify(g.join(" + "))}, 8, 20);
        for (let i = 0; i < shots.length; i++) {
          const url = await gallery.render(Object.assign({ item: ${JSON.stringify(g[0])}, items: ${JSON.stringify(g)}, w: cw, h: ch }, shots[i][1]));
          const img = new Image(); img.src = url; await img.decode(); g.drawImage(img, i * cw, th);
          g.fillStyle = "#e8e8e8"; g.font = "12px Consolas, monospace"; g.fillText(shots[i][0], i * cw + 6, th + ch + 16);
        }
        return c.toDataURL("image/png"); })()`));
    }
  }
  if (PRESET === "audit" || PRESET === "items") {
    for (const i of items) for (const v of VIEWS) {
      const dims = v === "gui" ? `w: ${GUI}, h: ${GUI}` : `w: ${W}, h: ${H}`;
      save(`items/${i.id}/${v}.png`, await page.eval(`gallery.render({ item: ${JSON.stringify(i.id)}, view: ${JSON.stringify(v)}, ${dims} })`));
    }
  }
  fs.writeFileSync(path.join(OUT, "index.json"), JSON.stringify({ written, errors }, null, 1));
  console.log(`item gallery export: ${written.length} PNGs -> ${OUT}${errors.length ? `, ${errors.length} page errors (see index.json)` : ""}`);
  page.ws.close(); chrome.kill(); server.close();
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch { /* chrome may still hold files */ }
}
main().catch(e => { console.error(e); process.exit(1); });
