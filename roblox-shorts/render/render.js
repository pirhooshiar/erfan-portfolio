#!/usr/bin/env node
// Render a shot JSON to MP4 with headless Chromium (WebGL2 via SwiftShader on CPU) + ffmpeg.
//   node render.js shots/test_fair_pushin.json --out out/test.mp4 [--blur 2] [--stills 0,60,119] [--frames 0-119]
const http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i < 0 ? d : args[i + 1]; };
const shotPath = path.resolve(args[0]);
const shot = JSON.parse(fs.readFileSync(shotPath, 'utf8'));
const out = path.resolve(opt('out', `out/${shot.name}.mp4`));
const blur = +opt('blur', 1);              // sub-frames per frame, averaged = motion blur
const stills = (opt('stills', '') || '').split(',').filter(Boolean).map(Number);
const ROOT = __dirname;
const NM = process.env.RENDER_NODE_MODULES || path.join(ROOT, 'node_modules');
const total = Math.round(shot.duration * shot.fps);
const [f0, f1] = (opt('frames', `0-${total - 1}`)).split('-').map(Number);

const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  const file = u.startsWith('/node_modules/') ? path.join(NM, u.slice(14))
    : u.startsWith('/shots/') ? path.join(path.dirname(shotPath), u.slice(7))
    : u.startsWith('/assets/') ? path.join(ROOT, u) : path.join(ROOT, 'web', u === '/' ? 'index.html' : u);
  fs.readFile(file, (e, d) => { if (e) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' }); res.end(d); });
}).listen(0);

(async () => {
  const port = server.address().port;
  const [W, H] = shot.size;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.text()); });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  const tl = Date.now();
  await page.goto(`http://localhost:${port}/?shot=${path.basename(shotPath, '.json')}`);
  await page.waitForFunction('window.ready === true || window.failed === true', null, { timeout: 300000 });
  if (await page.evaluate('window.failed === true')) throw new Error('scene failed to build (see [pageerror] above)');
  console.log(`scene ready in ${((Date.now() - tl) / 1000).toFixed(1)} s`);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const vf = blur > 1 ? ['-vf', `tmix=frames=${blur},framestep=${blur}`] : [];
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(shot.fps * blur), '-i', '-',
    ...vf, '-r', String(shot.fps), '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = f0; f <= f1; f++) {
    for (let s = 0; s < blur; s++) {
      // sub-frames span half a frame (180° shutter), centred on the frame time
      const t = (f + (blur > 1 ? (s / (blur - 1) - 0.5) * 0.5 : 0)) / shot.fps;
      await page.evaluate((tt) => window.renderAt(tt), t);
      const png = await page.screenshot({ type: 'png' });
      if (!ff.stdin.write(png)) await new Promise((r) => ff.stdin.once('drain', r));
      if (stills.includes(f) && s === Math.floor(blur / 2)) fs.writeFileSync(out.replace(/\.mp4$/, `_f${String(f).padStart(3, '0')}.png`), png);
    }
    if (f % 10 === 0) console.log(`frame ${f}/${f1}  ${((Date.now() - t0) / 1000 / (f - f0 + 1)).toFixed(2)} s/frame`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  const n = f1 - f0 + 1, sec = (Date.now() - t0) / 1000;
  console.log(`done: ${n} frames in ${sec.toFixed(1)} s = ${(sec / n).toFixed(2)} s/frame -> ${out}`);
  await browser.close(); server.close();
})().catch((e) => { console.error(e); process.exit(1); });
