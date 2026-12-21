#!/usr/bin/env node
// Bake a shot for the Blender (Eevee) render path. Runs the normal Three.js stage in headless Chromium (no rendering)
// and writes what blender/eevee_shot.py replays:
//   <out>/scene.glb     the dressed scene (cast with painted clothes + hair, set, props, crowd), no sky/ground/FX
//   <out>/frames.json   per frame: local matrices of every moving node, camera (pos, quat, fov, focus distance),
//                       face / counter image per decal, gray + glow per actor, glove glow, FX quads (sprites/points)
//   <out>/images/*.png  every face (and counter) image the range uses
//   node blender/bake_shot.js shots/part1_v2/l04p_bat_promo.json [--frames 0-115] [--look sunny_day|keep] [--no-cast] [--no-powers]
//                             [--out out/bake/<name>]
// Needs the same things as render.js: node, playwright (+ its Chromium), three + postprocessing (npm install).
const http = require('http'), fs = require('fs'), path = require('path');
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require(require.resolve('playwright', { paths: [process.env.NODE_PATH || ''] }))); }

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i < 0 ? d : args[i + 1]; };
const shotPath = path.resolve(args[0]);
const shot = JSON.parse(fs.readFileSync(shotPath, 'utf8'));
const ROOT = path.join(__dirname, '..');
const NM = process.env.RENDER_NODE_MODULES || path.join(ROOT, 'node_modules');
const total = Math.round(shot.duration * shot.fps);
const [f0, f1] = opt('frames', `0-${total - 1}`).split('-').map(Number);
const look = opt('look', 'sunny_day'); // the Blender path is a daytime look; 'keep' keeps the shot's own light (city etc.)
const cast = args.includes('--no-cast') ? '0' : '1'; // swap core actors for their assets/cast/ versions (default)
const out = path.resolve(opt('out', path.join(ROOT, 'out', 'bake', shot.name)));

const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  const file = u.startsWith('/node_modules/') ? path.join(NM, u.slice(14))
    : u.startsWith('/shots/') ? path.join(path.dirname(shotPath), u.slice(7))
    : u.startsWith('/assets/') ? path.join(ROOT, u) : path.join(ROOT, 'web', u === '/' ? 'bake.html' : u);
  fs.readFile(file, (e, d) => { if (e) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' }); res.end(d); });
}).listen(0);

(async () => {
  const t0 = Date.now();
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 64, height: 64 } });
  page.on('console', (m) => { if (m.type() === 'error') console.log('[page]', m.text()); });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  const q = (look === 'keep' ? '' : `&look=${look}`) + `&cast=${cast}` + (args.includes('--no-powers') ? '&powers=0' : '');
  await page.goto(`http://localhost:${server.address().port}/bake.html?shot=${path.basename(shotPath, '.json')}${q}`);
  await page.waitForFunction('window.ready === true || window.failed === true', null, { timeout: 300000 });
  if (await page.evaluate('window.failed === true')) throw new Error('scene failed to build (see [pageerror] above)');
  const info = await page.evaluate('window.bakeInfo()');
  console.log(`stage ready in ${((Date.now() - t0) / 1000).toFixed(1)} s (${info.nodes} nodes, look ${info.light}`
    + `${info.castSwapped.length ? ', cast swap: ' + info.castSwapped.join(' ') : ''})`);
  fs.mkdirSync(path.join(out, 'images'), { recursive: true });
  const glb = await page.evaluate((t) => window.bakeExport(t), f0 / shot.fps);
  fs.writeFileSync(path.join(out, 'scene.glb'), Buffer.from(glb, 'base64'));
  const data = await page.evaluate(([a, b]) => window.bakeFrames(a, b), [f0, f1]);
  const images = {};
  for (const [id, url] of Object.entries(data.images)) {
    fs.writeFileSync(path.join(out, 'images', id + '.png'), Buffer.from(url.split(',')[1], 'base64'));
    images[id] = `images/${id}.png`;
  }
  const fxTex = {};
  for (const [id, url] of Object.entries(data.fxTex || {})) {
    fs.writeFileSync(path.join(out, 'images', id + '.png'), Buffer.from(url.split(',')[1], 'base64'));
    fxTex[id] = `images/${id}.png`;
  }
  const res = { ...info, f0, f1, look: info.light, cast: cast === '1', shotFile: path.relative(ROOT, shotPath), moving: data.moving, meta: data.meta,
    images, fxTex, actorsFx: data.actorsFx, frames: data.frames };
  fs.writeFileSync(path.join(out, 'frames.json'), JSON.stringify(res));
  const mb = (f) => (fs.statSync(path.join(out, f)).size / 1e6).toFixed(1);
  console.log(`baked frames ${f0}-${f1}: ${data.moving.length} moving nodes, ${Object.keys(images).length} face images, `
    + `scene.glb ${mb('scene.glb')} MB, frames.json ${mb('frames.json')} MB in ${((Date.now() - t0) / 1000).toFixed(1)} s -> ${out}`);
  const nq = data.frames.reduce((m, F) => Math.max(m, F.sprites.length), 0);
  if (Object.keys(data.actorsFx).length || nq) console.log(`FX baked as quads (up to ${nq} per frame, ${Object.keys(fxTex).length} textures):`, JSON.stringify(data.actorsFx));
  await browser.close(); server.close();
})().catch((e) => { console.error(e); process.exit(1); });
