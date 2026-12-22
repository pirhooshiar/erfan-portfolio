#!/usr/bin/env node
// QC probe driver: opens web/qc.html for each shot in headless Chromium (a few pages at once), runs window.qcRun()
// and writes the raw measurements to <out>/<shot>.json. qc_check.py turns them into a glitch report; run that instead:
//   python3 qc_check.py shots/honey
// Direct use: node qc_probe.js shots/honey/*.json [--out out/qc/probe/honey] [--workers 3] [--step 3] [--nonsolid regex] [--force]
// A probe is reused while it is newer than the shot file and the web/*.js + qc.html sources (--force re-probes).
const http = require('http'), fs = require('fs'), path = require('path');
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require(require.resolve('playwright', { paths: [process.env.NODE_PATH || '/opt/node22/lib/node_modules'] }))); }

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i < 0 ? d : args[i + 1]; };
const flags = new Set(['--force']);
const shots = [];
for (let i = 0; i < args.length; i++) { if (args[i].startsWith('--')) { if (!flags.has(args[i])) i++; continue; } shots.push(path.resolve(args[i])); }
const ROOT = __dirname, NM = process.env.RENDER_NODE_MODULES || path.join(ROOT, 'node_modules');
const out = path.resolve(opt('out', path.join(ROOT, 'out', 'qc', 'probe')));
const workers = +opt('workers', 3), step = +opt('step', 3), nonsolid = opt('nonsolid', '');
fs.mkdirSync(out, { recursive: true });
const srcTime = Math.max(...fs.readdirSync(path.join(ROOT, 'web')).map((f) => fs.statSync(path.join(ROOT, 'web', f)).mtimeMs));

const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  const file = u.startsWith('/node_modules/') ? path.join(NM, u.slice(14)) : u.startsWith('/qcshot/') ? shots[+u.slice(8).replace('.json', '')]
    : u.startsWith('/assets/') ? path.join(ROOT, u) : path.join(ROOT, 'web', u === '/' ? 'qc.html' : u);
  if (!file) { res.writeHead(404); return res.end(); }
  fs.readFile(file, (e, d) => { if (e) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' }); res.end(d); });
}).listen(0);

(async () => {
  const port = server.address().port, t0 = Date.now();
  const todo = shots.map((s, i) => [s, i]).filter(([s]) => {
    const o = path.join(out, path.basename(s, '.json') + '.json');
    if (args.includes('--force') || !fs.existsSync(o) || fs.statSync(o).mtimeMs < Math.max(fs.statSync(s).mtimeMs, srcTime)) return true;
    try { const h = JSON.parse(fs.readFileSync(o, 'utf8')); return !!h.error || h.step !== step || h.nonsolid !== nonsolid; } catch { return true; }
  });
  console.log(`qc probe: ${todo.length} of ${shots.length} shots to probe (${shots.length - todo.length} cached), ${workers} pages`);
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  let next = 0, done = 0, failed = 0;
  async function worker() {
    while (next < todo.length) {
      const [s, i] = todo[next++], name = path.basename(s, '.json');
      const page = await browser.newPage({ viewport: { width: 120, height: 200 } });
      const errs = [];
      page.on('pageerror', (e) => errs.push(e.message));
      try {
        const q = `src=/qcshot/${i}.json&step=${step}&nonsolid=${encodeURIComponent(nonsolid)}`;
        await page.goto(`http://localhost:${port}/qc.html?${q}`);
        await page.waitForFunction('window.ready === true || window.failed === true', null, { timeout: 300000 });
        if (await page.evaluate('window.failed === true')) throw new Error('scene failed: ' + errs.join(' | '));
        const r = await page.evaluate(() => window.qcRun());
        r.file = path.relative(ROOT, s); r.step = step; r.nonsolid = nonsolid;
        fs.writeFileSync(path.join(out, name + '.json'), JSON.stringify(r));
        done++;
        process.stdout.write(`  [${done + failed}/${todo.length}] ${name} (${((Date.now() - t0) / 1000).toFixed(0)} s)\n`);
      } catch (e) {
        failed++;
        fs.writeFileSync(path.join(out, name + '.json'), JSON.stringify({ shot: name, file: path.relative(ROOT, s), error: String(e.message || e).slice(0, 400) }));
        console.log(`  [${done + failed}/${todo.length}] ${name}: PROBE FAILED ${String(e.message || e).slice(0, 200)}`);
      }
      await page.close();
    }
  }
  await Promise.all(Array.from({ length: Math.max(1, workers) }, worker));
  await browser.close(); server.close();
  console.log(`qc probe: ${done} ok, ${failed} failed in ${((Date.now() - t0) / 1000).toFixed(0)} s -> ${out}`);
})().catch((e) => { console.error(e); process.exit(2); });
