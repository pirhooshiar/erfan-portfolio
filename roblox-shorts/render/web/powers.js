// Cinematic power FX for the Blender (Eevee) path, baked per frame as quads by bake.html (all deterministic in t,
// code-drawn, no text). Max (gold hero): aura glow, light rays, rising wisps, swirling glints, flight trail, landing
// shockwave + dust, crackling glove arcs. Gloom (gray villain): smoke tendrils, pulsing shadow aura, violet eyes,
// ash falling off while he drains gray, a gold chest spark when cheered. Boo puffs: little dark clouds that pop.
// Row: [tex, blend, x, y, z, sizeX, sizeY, r, g, b, opacity, orient, dx, dy, dz, rot]  (Three.js world space)
//   blend 0 = alpha-over of an unlit colour (values > 1 glow + bloom), 1 = glow (tinted additive)
//   orient 0 = camera-facing, rotated by rot; 1 = flat, normal = d, rotated by rot; 2 = camera-facing, long axis along d
import * as THREE from 'three';

const hash = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const sstep = (a, b, v) => { const x = clamp((v - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

function tex(draw, size = 128) {
  const c = document.createElement('canvas'); c.width = c.height = size; draw(c.getContext('2d'), size); return { image: c };
}
const radial = (g, x, y, r, stops) => { const gr = g.createRadialGradient(x, y, 0, x, y, r); stops.forEach(([o, c]) => gr.addColorStop(o, c)); return gr; };
export const T = {
  soft: tex((g, s) => { g.fillStyle = radial(g, s / 2, s / 2, s / 2, [[0, 'rgba(255,255,255,1)'], [0.35, 'rgba(255,255,255,0.5)'], [1, 'rgba(255,255,255,0)']]); g.fillRect(0, 0, s, s); }),
  wisp: tex((g, s) => {
    const gr = g.createLinearGradient(0, s, 0, 0);
    gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.3, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.beginPath(); g.ellipse(s / 2, s / 2, s * 0.2, s * 0.5, 0, 0, 7); g.fill();
  }),
  ray: tex((g, s) => { // a tapered beam from the centre upwards (lower half empty: the quad is centred on the source)
    const gr = g.createLinearGradient(0, s / 2, 0, 0);
    gr.addColorStop(0, 'rgba(255,255,255,0.0)'); gr.addColorStop(0.12, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.beginPath(); g.moveTo(s * 0.5 - s * 0.06, s / 2); g.lineTo(s * 0.5, 0); g.lineTo(s * 0.5 + s * 0.06, s / 2); g.fill();
  }, 256),
  ring: tex((g, s) => { for (const [w, a] of [[16, 0.15], [8, 0.4], [3, 1]]) { g.strokeStyle = `rgba(255,255,255,${a})`; g.lineWidth = w; g.beginPath(); g.arc(s / 2, s / 2, s * 0.42, 0, 7); g.stroke(); } }, 256),
  star: tex((g, s) => {
    g.fillStyle = radial(g, s / 2, s / 2, s / 2, [[0, 'rgba(255,255,255,1)'], [0.18, 'rgba(255,255,255,0.7)'], [1, 'rgba(255,255,255,0)']]); g.fillRect(0, 0, s, s);
    g.fillStyle = '#fff';
    for (const rot of [0, Math.PI / 2]) { g.save(); g.translate(s / 2, s / 2); g.rotate(rot); g.beginPath(); g.moveTo(-s / 2, 0); g.quadraticCurveTo(0, -4, s / 2, 0); g.quadraticCurveTo(0, 4, -s / 2, 0); g.fill(); g.restore(); }
  }),
  smoke: tex((g, s) => {
    for (let i = 0; i < 7; i++) {
      const x = s * (0.3 + hash(i, 1) * 0.4), y = s * (0.3 + hash(i, 2) * 0.4), r = s * (0.18 + hash(i, 3) * 0.14);
      g.fillStyle = radial(g, x, y, r, [[0, 'rgba(255,255,255,0.8)'], [0.6, 'rgba(255,255,255,0.45)'], [1, 'rgba(255,255,255,0)']]); g.fillRect(0, 0, s, s);
    }
  }),
  cloud: tex((g, s) => { // toon boo cloud: dark outline, body shaded light on top
    const B = [[0.33, 0.6, 0.2], [0.58, 0.56, 0.23], [0.46, 0.4, 0.22], [0.72, 0.66, 0.15], [0.25, 0.7, 0.14], [0.5, 0.7, 0.18]];
    g.fillStyle = 'rgb(70,70,80)'; for (const [x, y, r] of B) { g.beginPath(); g.arc(x * s, y * s, r * s + 6, 0, 7); g.fill(); }
    const gr = g.createLinearGradient(0, s * 0.2, 0, s * 0.85); gr.addColorStop(0, 'rgb(255,255,255)'); gr.addColorStop(1, 'rgb(150,150,165)');
    g.fillStyle = gr; for (const [x, y, r] of B) { g.beginPath(); g.arc(x * s, y * s, r * s, 0, 7); g.fill(); }
  }, 256),
  ash: tex((g, s) => { g.fillStyle = '#fff'; g.beginPath(); g.moveTo(s * 0.2, s * 0.35); g.lineTo(s * 0.7, s * 0.15); g.lineTo(s * 0.85, s * 0.6); g.lineTo(s * 0.45, s * 0.85); g.lineTo(s * 0.15, s * 0.65); g.fill(); }, 32),
  arc: [0, 1, 2].map((v) => tex((g, s) => { // jagged energy arc from the centre outwards
    g.lineCap = 'round'; g.lineJoin = 'round';
    const pts = [[s / 2, s / 2]]; let x = s / 2, y = s / 2;
    for (let i = 0; i < 7; i++) { x += (hash(v * 9 + i, 4) - 0.5) * s * 0.14; y -= s * 0.06; pts.push([x, y]); }
    for (const [w, a] of [[10, 0.25], [5, 0.6], [2, 1]]) { g.strokeStyle = `rgba(255,255,255,${a})`; g.lineWidth = w; g.beginPath(); pts.forEach(([px, py], i) => (i ? g.lineTo(px, py) : g.moveTo(px, py))); g.stroke(); }
  })),
};

// deep colours near 1: under AgX brighter ones bleach to cream (only the hot cores go above 1, for bloom)
/** Gray boo puffs (numeric start time, default gray colour) are redrawn as dark popping clouds; other puffs (white
 *  breath/steam with a puffColor, keyed lists) stay the plain Three.js sprites. */
export const isBoo = (A) => !!A.fx.puffs && typeof A.spec.puffs === 'number' && !A.spec.puffColor;
const GOLD = [0.9, 0.36, 0.02], WARM = [1.0, 0.6, 0.15], VIOLET = [0.55, 0.22, 1.0], SMOKE = [0.07, 0.04, 0.1];
const mul = (c, k) => [c[0] * k, c[1] * k, c[2] * k];
const _v = new THREE.Vector3(), _d = new THREE.Vector3();

/** history: per actor id, per frame { c: torso world [x,y,z], g: ground y, gray } from frame 0 (filled by bake.html). */
export function powerRows({ t, f, fps, actors, camera, hist, texId }) {
  const rows = [];
  const R = (tx, blend, p, sx, sy, col, op, orient = 0, d = [0, 1, 0], rot = 0) => {
    if (!(op > 0.004) || sx < 1e-3) return;
    const r4 = (v) => Math.round(v * 1e4) / 1e4;
    rows.push([texId(tx), blend, ...p.map(r4), r4(sx), r4(sy), ...col.map(r4), r4(Math.min(1, op)), orient, ...d.map(r4), r4(rot)]);
  };
  const back = (p, k) => { _d.set(...p).sub(camera.position).setY(0).normalize(); return [p[0] + _d.x * k, p[1], p[2] + _d.z * k]; };
  for (const id in actors) {
    const A = actors[id], H = hist[id];
    // ---- boo puffs as dark toon clouds that pop (same timing as fx.js makePuffs)
    if (isBoo(A)) {
      const grp = A.fx.puffs, t0 = A.spec.puffs + A.seed * 0.3, ws = grp.getWorldScale(_v).y;
      grp.updateWorldMatrix(true, false);
      for (let i = 0; i < 6; i++) {
        const st = t0 + i * 0.18 + hash(i, 9) * 0.1, ph = t < st ? -1 : ((t - st) % 1.3) / 1.1;
        if (ph < 0 || ph > 1) continue;
        const p = new THREE.Vector3((hash(i, 5) - 0.5) * 1.6, ph * 2.2, (hash(i, 6) - 0.5) * 0.6).applyMatrix4(grp.matrixWorld).toArray();
        const k = (0.85 + ph * 1.4) * ws, pop = sstep(0.72, 1, ph);
        R(T.cloud, 0, p, k * 1.5 * (1 + pop * 0.5), k * (1 + pop * 0.5), [0.3, 0.3, 0.36], 0.97 * sstep(0, 0.1, ph) * (1 - pop));
        if (pop > 0) for (let j = 0; j < 6; j++) { // pop: little bits fly out and fade
          const a = j / 6 * 6.283 + hash(i, j), rr = (0.4 + pop * 1.4) * ws;
          R(T.cloud, 0, [p[0] + Math.cos(a) * rr, p[1] + Math.sin(a) * rr * 0.8, p[2]], 0.6 * ws * (1 - pop * 0.5), 0.42 * ws * (1 - pop * 0.5), [0.3, 0.3, 0.36], 0.9 * (1 - pop));
        }
      }
    }
    if (!H) continue;
    const S = H[f], c = S.c, gy = S.g, sc = S.s;
    const hero = !!A.fx.glove || id === 'max', villain = id === 'gloom';
    if (hero) {
      const halo = A.fx.halo ? A.fx.halo.material.opacity / 0.55 : 0;
      const k = clamp(Math.max(halo, A.U.glow.value * 1.5, 0.4), 0, 1), pulse = 0.9 + 0.1 * Math.sin(t * 5.3);
      const cb = back(c, 0.7);
      // aura: saturated gold body glow + hot core, light rays turning slowly behind him
      R(T.soft, 0, cb, 7.0 * sc, 9.5 * sc, mul(GOLD, 1.0), 0.75 * k * pulse);
      R(T.soft, 0, cb, 4.6 * sc, 7.4 * sc, WARM, 0.7 * k * pulse);
      R(T.soft, 1, cb, 3.2 * sc, 6.0 * sc, WARM, 0.6 * k * pulse);
      for (let i = 0; i < 10; i++) {
        const a = i / 10 * 6.283 + t * 0.35 + hash(i, 7) * 0.3, op = k * 0.75 * (0.55 + 0.45 * Math.sin(t * 2.2 + i * 1.7));
        R(T.ray, 0, back(c, 1.0), 2.4 * sc, (8 + 4 * hash(i, 8)) * sc, mul(WARM, 1.0), op, 0, [0, 1, 0], a);
      }
      // rising energy wisps swirling round the body
      for (let i = 0; i < 32; i++) {
        const life = 0.8 + hash(i, 1) * 0.5, ph = ((t + hash(i, 2) * life) % life) / life;
        const a = hash(i, 3) * 6.283 + t * 1.1, r = (1.0 + hash(i, 4) * 0.6) * sc;
        const p = [c[0] + Math.cos(a) * r, gy + (0.4 + ph * 5.6) * sc, c[2] + Math.sin(a) * r * 0.7];
        R(T.wisp, 0, p, 0.7 * sc, (2.0 + 1.2 * hash(i, 5)) * sc * (1 - ph * 0.4), i % 2 ? mul(GOLD, 1.1) : WARM, Math.min(1, k * 1.3) * Math.sin(Math.PI * ph), 2, [0, 1, 0]);
      }
      // glints spiralling round him (helix, twinkling)
      for (let i = 0; i < 28; i++) {
        const a = hash(i, 11) * 6.283 + t * 2.4, h = (hash(i, 12) + t * 0.28) % 1, r = (1.5 + 0.35 * Math.sin(t * 1.3 + i)) * sc;
        const tw = 0.55 + 0.45 * Math.sin(t * 8 + i * 2.1);
        const gp = [c[0] + Math.cos(a) * r, gy + (0.2 + h * 6.4) * sc, c[2] + Math.sin(a) * r * 0.75];
        R(T.star, 0, gp, (0.4 + 0.4 * tw) * sc, (0.4 + 0.4 * tw) * sc, [1.0, 0.62, 0.1], Math.min(1, k * 1.3 * Math.sin(Math.PI * h)), 0, [0, 1, 0], t * 1.5 + i);
        R(T.star, 1, gp, (0.25 + 0.25 * tw) * sc, (0.25 + 0.25 * tw) * sc, [2.0, 1.4, 0.6], k * Math.sin(Math.PI * h), 0, [0, 1, 0], t * 1.5 + i);
      }
      // flight / leap trail: fading gold ghosts + streaks along the path of the last ~10 frames
      const sp = (j) => { const A0 = H[Math.max(0, f - j)].c, A1 = H[Math.max(0, f - j - 1)].c; return Math.hypot(A0[0] - A1[0], A0[1] - A1[1], A0[2] - A1[2]) * fps; };
      const kt = sstep(5, 12, Math.max(sp(0), sp(1)));
      if (kt > 0) for (let j = 1; j <= 10 && f - j >= 0; j++) {
        const P = H[f - j].c, Q = H[Math.max(0, f - j + 1)].c, fade = kt * (1 - j / 11);
        const d = [Q[0] - P[0], Q[1] - P[1], Q[2] - P[2]], L = Math.hypot(...d);
        R(T.soft, 0, P, (3.4 - j * 0.16) * sc, (4.8 - j * 0.22) * sc, mul(GOLD, 1.1), 0.6 * fade);
        if (L > 0.05) R(T.wisp, 0, P, 1.6 * sc * (1 - j / 14), L * 3.2 + 1.0, WARM, 0.75 * fade, 2, d);
      }
      // landing: shockwave rings on the ground + dust
      for (const L of H.landings) {
        const dt = (f - L.f) / fps; if (dt < 0 || dt > 0.9) continue;
        for (const [del, kk] of [[0, 1], [0.12, 0.6]]) {
          const x = clamp((dt - del) / 0.7, 0, 1); if (x <= 0) continue;
          const R1 = (1.5 + 15 * (1 - Math.pow(1 - x, 3))) * sc;
          R(T.ring, 1, [L.c[0], L.g + 0.08, L.c[2]], R1, R1, mul(GOLD, 1.5), kk * Math.pow(1 - x, 1.5), 1, [0, 1, 0]);
          R(T.ring, 0, [L.c[0], L.g + 0.06, L.c[2]], R1, R1, WARM, kk * 0.9 * Math.pow(1 - x, 1.5), 1, [0, 1, 0]);
        }
        for (let i = 0; i < 16; i++) {
          const a = i / 16 * 6.283 + hash(i, 13), x = sstep(0, 0.9, dt), r = (1.2 + x * (4 + 2 * hash(i, 14))) * sc;
          R(T.smoke, 0, [L.c[0] + Math.cos(a) * r, L.g + (0.3 + x * 0.9) * sc, L.c[2] + Math.sin(a) * r], (1.0 + 1.8 * x) * sc, (0.8 + 1.4 * x) * sc,
            [0.85, 0.78, 0.66], 0.75 * (1 - x) * sstep(0, 0.06, dt), 0, [0, 1, 0], hash(i, 15) * 6);
        }
      }
      // glove: hot core + crackling arcs (two arc sets cross-fade every 0.1 s: crackle without popping)
      const hand = A.root.getObjectByName('GloveHand');
      if (A.fx.glove && hand) {
        const g = clamp((A.fx.glove.mats[0].emissiveIntensity - 0.2) / 5.5, 0, 1);
        if (g > 0.05) {
          const hp = hand.getWorldPosition(new THREE.Vector3()).toArray();
          R(T.soft, 1, hp, (0.8 + 1.4 * g) * sc, (0.8 + 1.4 * g) * sc, [1.0, 0.9, 0.6], 0.8 * g);
          const u = t * 10, s0 = Math.floor(u), fr = u - s0;
          for (const [step, w] of [[s0, 1 - fr], [s0 + 1, fr]]) for (let i = 0; i < 4; i++) {
            R(T.arc[(step + i) % 3], 1, hp, (0.7 + 0.9 * g) * sc, (0.7 + 0.9 * g) * sc, [1.6, 1.0, 0.3], g * w * 1.2, 0, [0, 1, 0], hash(step, i) * 6.283);
          }
        }
      }
    }
    if (villain) {
      const gold = clamp(A.U.glow.value / 0.7, 0, 1), d = 1 - 0.75 * gold, gray = A.U.gray.value, pulse = 0.8 + 0.2 * Math.sin(t * 3.1);
      const cb = back(c, 0.8);
      // pulsing shadow aura (dark violet haze + faint violet rim light)
      R(T.soft, 0, cb, 6.4 * sc, 9.0 * sc, [0.12, 0.04, 0.2], 0.6 * d * pulse);
      R(T.soft, 0, cb, 4.4 * sc, 7.2 * sc, mul(VIOLET, 0.5), 0.3 * d * pulse);
      // smoke tendrils curling up off his shoulders and back
      for (let i = 0; i < 26; i++) {
        const life = 1.5 + hash(i, 1), ph = ((t + hash(i, 2) * life) % life) / life;
        const a = hash(i, 3) * 6.283, curl = Math.sin(ph * 5 + i) * 0.7 * ph;
        const p = back([c[0] + Math.cos(a) * 0.9 * sc + curl, gy + (2.2 + ph * 4.2) * sc, c[2] + Math.sin(a) * 0.5 * sc], 0.3);
        R(T.smoke, 0, p, (0.9 + 2.0 * ph) * sc, (1.1 + 2.4 * ph) * sc, i % 3 ? SMOKE : [0.22, 0.07, 0.34], 0.95 * d * Math.sin(Math.PI * ph), 0, [0, 1, 0], ph * 2 + i);
      }
      // violet eyes (on the face, like scene.js eyeGlow), dimmed as he turns gold
      const head = A.parts.Head;
      for (const x of [-0.24, 0.24]) {
        const p = head.localToWorld(new THREE.Vector3(x, 0.66, 0.7)).toArray();
        const ek = d * (0.85 + 0.15 * Math.sin(t * 2.3));
        R(T.soft, 0, p, 0.5 * sc, 0.38 * sc, [0.55, 0.2, 1.0], 0.8 * ek);
        R(T.soft, 1, p, 0.22 * sc, 0.17 * sc, [1.2, 0.8, 2.0], 0.8 * ek);
      }
      // colour draining off as ash while he goes gray (rate follows how fast the gray rises; a little while gray)
      const g6 = H[Math.max(0, f - 8)].gray, rate = clamp((gray - g6) * 12, 0, 1), amt = clamp(rate + (gray > 0.3 ? 0.3 * gray : 0), 0, 1) * (1 - gold);
      if (amt > 0.01) for (let i = 0; i < 60; i++) {
        const life = 1.3 + hash(i, 21) * 0.6, ph = ((t + hash(i, 22) * life) % life) / life;
        const x0 = (hash(i, 23) - 0.5) * 2.0, y0 = 0.6 + hash(i, 24) * 4.6, z0 = (hash(i, 25) - 0.5) * 0.8;
        const p = [c[0] + (x0 * (1 + ph * 0.8) + ph * (hash(i, 26) - 0.3) * 2.0) * sc, gy + (y0 - ph * ph * 3.0) * sc, c[2] + z0 * sc];
        if (p[1] < gy + 0.05) continue;
        const col = [0.5 + (0.5 - 0.5) * ph, 0.18 + (0.5 - 0.18) * ph, 0.85 + (0.52 - 0.85) * ph]; // violet colour fading to ash gray
        R(T.ash, 0, p, 0.32 * sc, 0.32 * sc, col, amt * 0.95 * Math.sin(Math.PI * Math.min(1, ph * 1.3)), 0, [0, 1, 0], ph * 9 + i);
      }
      // cheered: one gold spark in his chest that grows into a glow
      if (gold > 0.02) {
        const p = back(c, -0.7);
        R(T.star, 1, p, (0.5 + 0.9 * gold) * sc, (0.5 + 0.9 * gold) * sc, [1.6, 0.9, 0.25], gold * 1.3, 0, [0, 1, 0], t * 0.8);
        for (let i = 0; i < 6; i++) R(T.ray, 1, p, 0.9 * sc, (2.0 + 2.4 * gold) * sc, mul(GOLD, 1.3), gold * 0.5 * (0.6 + 0.4 * Math.sin(t * 3 + i * 2)), 0, [0, 1, 0], i / 6 * 6.283 + t * 0.5);
        R(T.soft, 0, back(c, 0.7), 5 * sc, 7.5 * sc, mul(GOLD, 1.0), 0.25 * gold);
      }
    }
  }
  return rows;
}

/** Pre-pass state for powered actors (Max-like heroes, Gloom): torso centre, ground, scale, gray; landings found. */
export function powerActors(actors) { return Object.keys(actors).filter((id) => actors[id].fx.glove || id === 'max' || id === 'gloom'); }
export function sampleState(A) {
  const T0 = A.parts.Torso.getWorldPosition(new THREE.Vector3()), R0 = A.root.getWorldPosition(new THREE.Vector3());
  return { c: T0.toArray(), g: R0.y, s: A.root.getWorldScale(new THREE.Vector3()).y, gray: A.U.gray.value };
}
export function findLandings(H, fps) { // came down fast (eased or not) and has now settled: a landing
  const out = [], sp = (f) => { const a = H[f].c, b = H[Math.max(0, f - 1)].c; return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) * fps; };
  for (let f = 12; f < H.length; f++) {
    if (sp(f) > 1.5 || sp(f - 1) <= 1.5) continue;
    let vmax = 0; for (let j = f - 12; j < f; j++) vmax = Math.max(vmax, sp(j));
    if (vmax > 4 && H[f - 12].c[1] - H[f].c[1] > 1 && (!out.length || f - out[out.length - 1].f > 20)) out.push({ f, c: H[f].c, g: H[f].g });
  }
  return out;
}
