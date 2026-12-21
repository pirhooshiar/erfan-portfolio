#!/usr/bin/env node
// Render many shots with N render.js workers at once (each headless Chromium uses ~1.1 CPU core).
// Every shot is split into frame chunks, chunks run in a pool, then each shot's pieces are joined (ffmpeg concat, no re-encode).
//   node parallel.js --workers 4 --out out/part1 [--chunk 24] [--stills mid] shots/part1/*.json
// --stills mid also writes one JPG per shot (middle frame) to <out>/stills/.
const fs = require('fs'), path = require('path'), { spawn, execFileSync } = require('child_process');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const workers = +opt('workers', 4), outDir = path.resolve(opt('out', 'out')), chunk = +opt('chunk', 24), stills = opt('stills', '');
const shots = args.map((p) => path.resolve(p));
fs.mkdirSync(path.join(outDir, '.parts'), { recursive: true });

const jobs = [];
for (const sp of shots) {
  const s = JSON.parse(fs.readFileSync(sp, 'utf8'));
  const total = Math.round(s.duration * s.fps);
  const n = Math.max(1, Math.round(total / chunk));
  const mid = Math.floor(total / 2);
  s._parts = [];
  for (let k = 0; k < n; k++) {
    const a = Math.floor((k * total) / n), b = Math.floor(((k + 1) * total) / n) - 1;
    const part = path.join(outDir, '.parts', `${s.name}_${String(k).padStart(3, '0')}.mp4`);
    s._parts.push(part);
    const st = stills && mid >= a && mid <= b ? ['--stills', String(mid)] : [];
    jobs.push({ shot: s, sp, a, b, part, st, frames: b - a + 1 });
  }
  jobs.sort((x, y) => y.frames - x.frames);
  s._path = sp;
  jobs.shots = (jobs.shots || []).concat(s);
}

const t0 = Date.now();
let next = 0, frames = 0;
const runOne = (j) => new Promise((ok, err) => {
  const p = spawn('node', [path.join(__dirname, 'render.js'), j.sp, '--out', j.part, '--frames', `${j.a}-${j.b}`, ...j.st], { stdio: ['ignore', 'pipe', 'pipe'] });
  let log = '';
  p.stdout.on('data', (d) => (log += d)); p.stderr.on('data', (d) => (log += d));
  p.on('close', (c) => (c ? err(new Error(`${j.part}\n${log}`)) : ok()));
});
const worker = async () => { while (next < jobs.length) { const j = jobs[next++]; await runOne(j); frames += j.frames;
  console.log(`[${((Date.now() - t0) / 1000).toFixed(0)} s] ${path.basename(j.part)} (${j.frames} f)`); } };

(async () => {
  // stagger the Chromium launches: 4 SwiftShader browsers booting in the same instant can stall scene start-up past the timeout
  await Promise.all(Array.from({ length: workers }, (_, i) => new Promise((r) => setTimeout(r, i * 2500)).then(worker)));
  fs.mkdirSync(path.join(outDir, 'stills'), { recursive: true });
  for (const s of jobs.shots) {
    const list = path.join(outDir, '.parts', `${s.name}.txt`);
    fs.writeFileSync(list, s._parts.map((p) => `file '${p}'\n`).join(''));
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', path.join(outDir, `${s.name}.mp4`)]);
    for (const p of s._parts) {
      for (const f of fs.readdirSync(path.dirname(p)).filter((f) => f.startsWith(path.basename(p, '.mp4') + '_f') && f.endsWith('.png'))) {
        execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(path.dirname(p), f), '-q:v', '3', path.join(outDir, 'stills', `${s.name}.jpg`)]);
      }
    }
  }
  const sec = (Date.now() - t0) / 1000;
  console.log(`TOTAL ${jobs.shots.length} shots, ${frames} frames, ${workers} workers: ${sec.toFixed(1)} s wall = ${(sec / frames).toFixed(2)} s/frame effective`);
})().catch((e) => { console.error(e.message); process.exit(1); });
