#!/usr/bin/env node
// Motion QA: steps a shot frame by frame WITHOUT rendering (scene.probe) and flags glitches:
//   pop      a body part jumps relative to its body (pose snap), or its angular velocity spikes (angular acceleration)
//   teleport an actor's root moves too far in one frame (walkers wrapping off-screen are ignored)
//   sink     a shoe goes below the floor           slide  a planted shoe skids along the ground
//   overlap  two bodies interpenetrate              camjerk camera moves / turns too much or too suddenly (cuts excluded)
//   node qa_motion.js shots/greywick/dark_test.json [--json out.json] [--strict]
// Exit code 1 when anything is flagged (with --strict) so it can gate renders.
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i < 0 ? d : args[i + 1]; };
const shotPath = path.resolve(args[0]);
const shot = JSON.parse(fs.readFileSync(shotPath, 'utf8'));
const ROOT = __dirname, NM = process.env.RENDER_NODE_MODULES || path.join(ROOT, 'node_modules');
const TH = { // thresholds per frame at 30 fps (studs, degrees)
  popPos: 0.32, popAcc: 0.22, angVel: 14, angAcc: 9, teleport: 1.2, sink: -0.09, slide: 0.09, camPos: 1.4, camAng: 3.2, camAngAcc: 1.1, overlap: 0.35,
};

const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  const file = u.startsWith('/node_modules/') ? path.join(NM, u.slice(14)) : u.startsWith('/shots/') ? path.join(path.dirname(shotPath), u.slice(7))
    : u.startsWith('/assets/') ? path.join(ROOT, u) : path.join(ROOT, 'web', u === '/' ? 'index.html' : u);
  fs.readFile(file, (e, d) => { if (e) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' }); res.end(d); });
}).listen(0);

const sub = (a, b) => a.map((v, i) => v - b[i]);
const len = (a) => Math.hypot(...a);
const qAng = (a, b) => { const d = Math.abs(a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]); return (2 * Math.acos(Math.min(1, d)) * 180) / Math.PI; };

(async () => {
  const port = server.address().port;
  const [W, H] = shot.size;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: Math.round(W / 4), height: Math.round(H / 4) } });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  await page.goto(`http://localhost:${port}/?shot=${path.basename(shotPath, '.json')}`);
  await page.waitForFunction('window.ready === true || window.failed === true', null, { timeout: 300000 });
  const N = Math.round(shot.duration * shot.fps), dt = 1 / shot.fps;
  const F = [];
  for (let f = 0; f < N; f++) F.push(await page.evaluate((t) => window.probe(t), f * dt));
  const dumpId = args.includes('--dump') ? args[args.indexOf('--dump') + 1] : null;
  if (dumpId) for (let f = 0; f < N; f++) { const a = F[f].actors[dumpId]; console.log(f, a.root.map((v) => v.toFixed(2)).join(','), 'cam', F[f].cam.pos.map((v) => v.toFixed(1)).join(','), 'toeDir', (() => { const L = a.feet.LeftShoe, R = a.feet.RightShoe; return ''; })(), Object.entries(a.feet).map(([k, b]) => `${k} y${b[1].toFixed(3)} c${((b[0] + b[3]) / 2).toFixed(2)},${((b[2] + b[5]) / 2).toFixed(2)}`).join('  ')); }
  await browser.close(); server.close();

  const cuts = new Set((F[0].cuts || []).map((t) => Math.round(t * shot.fps)));
  const issues = [];
  const flag = (f, kind, who, v, note = '') => issues.push({ f, t: +(f * dt).toFixed(3), kind, who, v: +v.toFixed(3), note });
  const ids = Object.keys(F[0].actors);
  for (let f = 1; f < N; f++) {
    const A0 = F[f - 1].actors, A1 = F[f].actors, Am = f > 1 ? F[f - 2].actors : null;
    for (const id of ids) {
      const a0 = A0[id], a1 = A1[id];
      const dRoot = len(sub(a1.root, a0.root));
      if (dRoot > TH.teleport) { if (!a1.walker) flag(f, 'teleport', id, dRoot); continue; }
      for (const j of Object.keys(a1.parts)) {
        const rel1 = sub(a1.parts[j], a1.root), rel0 = sub(a0.parts[j], a0.root), dv = len(sub(rel1, rel0));
        if (dv > TH.popPos) flag(f, 'pop', `${id}.${j}`, dv, 'part jumps vs body');
        if (Am && len(sub(Am[id].root, a0.root)) < TH.teleport) {
          const relm = sub(Am[id].parts[j], Am[id].root), acc = len(sub(sub(rel1, rel0), sub(rel0, relm)));
          if (acc > TH.popAcc) flag(f, 'pop', `${id}.${j}`, acc, 'position acceleration spike');
          const w1 = qAng(a1.quat[j], a0.quat[j]), w0 = qAng(a0.quat[j], Am[id].quat[j]);
          if (w1 > TH.angVel) flag(f, 'pop', `${id}.${j}`, w1, 'deg/frame');
          if (Math.abs(w1 - w0) > TH.angAcc) flag(f, 'pop', `${id}.${j}`, Math.abs(w1 - w0), 'angular acceleration deg/frame^2');
        }
      }
      for (const s of Object.keys(a1.feet)) {
        const b1 = a1.feet[s], b0 = a0.feet[s];
        if (b1[1] < TH.sink) flag(f, 'sink', `${id}.${s}`, b1[1]);
        // planted = touching AND the lower of the two shoes (a swing shoe grazing the floor at lift-off is not a skid)
        const other = Object.keys(a1.feet).find((o) => o !== s), low = (A) => !other || A.feet[s][1] <= A.feet[other][1] + 0.01;
        if (b1[1] < 0.05 && b0[1] < 0.05 && low(a1) && low(a0)) {
          const c1 = [(b1[0] + b1[3]) / 2, (b1[2] + b1[5]) / 2], c0 = [(b0[0] + b0[3]) / 2, (b0[2] + b0[5]) / 2];
          const d = Math.hypot(c1[0] - c0[0], c1[1] - c0[1]);
          if (d > TH.slide) flag(f, 'slide', `${id}.${s}`, d, 'planted foot moves');
        }
      }
    }
    // body overlaps (torso boxes in xz, shrunk a little)
    for (let i = 0; i < ids.length; i++) for (let k = i + 1; k < ids.length; k++) {
      const p = A1[ids[i]].body, q = A1[ids[k]].body;
      const ox = Math.min(p[1][0], q[1][0]) - Math.max(p[0][0], q[0][0]), oz = Math.min(p[1][2], q[1][2]) - Math.max(p[0][2], q[0][2]);
      const oy = Math.min(p[1][1], q[1][1]) - Math.max(p[0][1], q[0][1]);
      if (ox > TH.overlap && oz > TH.overlap && oy > 0) flag(f, 'overlap', `${ids[i]}+${ids[k]}`, Math.min(ox, oz));
    }
    // camera clipping: the lens inside (or brushing) a character's body or head
    for (const id of ids) {
      const b = A1[id].body, c = F[f].cam.pos, m = 0.5;
      if (c[0] > b[0][0] - m && c[0] < b[1][0] + m && c[2] > b[0][2] - m && c[2] < b[1][2] + m && c[1] > b[0][1] - m && c[1] < b[1][1] + 2.2) flag(f, 'camclip', id, 1, 'camera inside a character');
    }
    if (!cuts.has(f)) {
      const c0 = F[f - 1].cam, c1 = F[f].cam;
      const dp = len(sub(c1.pos, c0.pos)), da = qAng(c1.quat, c0.quat);
      if (dp > TH.camPos) flag(f, 'camjerk', 'camera', dp, 'studs/frame');
      if (da > TH.camAng) flag(f, 'camjerk', 'camera', da, 'deg/frame');
      if (f > 1 && !cuts.has(f - 1)) { const da0 = qAng(c0.quat, F[f - 2].cam.quat); if (Math.abs(da - da0) > TH.camAngAcc) flag(f, 'camjerk', 'camera', Math.abs(da - da0), 'angular accel deg/frame^2'); }
    }
  }
  const by = {};
  for (const i of issues) (by[i.kind] ||= []).push(i);
  console.log(`QA ${shot.name}: ${N} frames, ${ids.length} actors (${ids.filter((i) => !F[0].actors[i].crowd).length} leads)`);
  if (!issues.length) console.log('  clean: no pops, teleports, sinking or sliding feet, overlaps or camera jerks');
  for (const k in by) {
    const worst = by[k].sort((a, b) => b.v - a.v).slice(0, 6);
    console.log(`  ${k}: ${by[k].length}  worst: ` + worst.map((w) => `${w.who}@${w.t}s=${w.v}${w.note ? ' (' + w.note + ')' : ''}`).join(', '));
  }
  console.log('SUMMARY ' + shot.name + ' ' + ['pop', 'teleport', 'sink', 'slide', 'overlap', 'camjerk', 'camclip'].map((k) => `${k}=${(by[k] || []).length}`).join(' '));
  if (opt('json')) fs.writeFileSync(opt('json'), JSON.stringify({ shot: shot.name, thresholds: TH, issues }, null, 1));
  process.exit(args.includes('--strict') && issues.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
