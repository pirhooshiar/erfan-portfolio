// Hits that feel heavy: star flash, shock ring, flying chunks (real meshes: lit, shadowed, bouncing), dust that rolls along the
// ground, streaks and floor cracks. Shot JSON: "impacts": [{ t, pos, kind: "stomp"|"punch"|"step"|"smash", size, floor, colors, dir, chunks, shape,
// dust, seed, crack }]. A pure function of t, so any frame range renders the same. shakesOf() gives the camera its kick.
import * as THREE from 'three';
const hash = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const tex = (draw, s = 256) => { const c = document.createElement('canvas'); c.width = c.height = s; draw(c.getContext('2d'), s); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const clamp01 = (x) => Math.min(1, Math.max(0, x));
// four painted dust clouds: many soft lobes, lighter on top and darker underneath, so they read as volume, not as flat discs
const CLOUDS = [1, 2, 3, 4].map((sd) => tex((g, s) => {
  const lobes = Array.from({ length: 26 }, (_, i) => { const a = hash(i, sd) * 6.283, r = Math.sqrt(hash(i, sd + 9)) * 0.25; return [0.5 + Math.cos(a) * r * 1.15, 0.53 + Math.sin(a) * r * 0.8, 0.075 + hash(i, sd + 17) * 0.1]; }).sort((a, b) => b[1] - a[1]);
  for (const [x, y, r] of lobes) {
    const l = Math.round(255 - 62 * clamp01((y - 0.3) / 0.42)), q = g.createRadialGradient(x * s, y * s, 0, x * s, y * s, r * s);
    q.addColorStop(0, `rgba(${l},${l},${l},0.85)`); q.addColorStop(0.55, `rgba(${l},${l},${l},0.55)`); q.addColorStop(1, `rgba(${l},${l},${l},0)`);
    g.fillStyle = q; g.beginPath(); g.arc(x * s, y * s, r * s, 0, 7); g.fill();
  }
}));
const STAR = tex((g, s) => {
  g.translate(s / 2, s / 2); const q = g.createRadialGradient(0, 0, 0, 0, 0, s * 0.3); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(-s / 2, -s / 2, s, s);
  g.fillStyle = '#fff'; const n = 11;
  for (let i = 0; i < n; i++) { const a = (i / n) * 6.283 + hash(i, 5) * 0.3, L = s * (0.24 + 0.25 * hash(i, 6)), w = 0.1 + 0.07 * hash(i, 7), b = s * 0.07; g.beginPath(); g.moveTo(Math.cos(a - w * 3) * b, Math.sin(a - w * 3) * b); g.lineTo(Math.cos(a) * L, Math.sin(a) * L); g.lineTo(Math.cos(a + w * 3) * b, Math.sin(a + w * 3) * b); g.fill(); }
});
const RING = tex((g, s) => { const q = g.createRadialGradient(s / 2, s / 2, s * 0.36, s / 2, s / 2, s * 0.5); q.addColorStop(0, 'rgba(255,255,255,0)'); q.addColorStop(0.72, 'rgba(255,255,255,0.95)'); q.addColorStop(0.82, 'rgba(255,255,255,0.9)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, s, s); }, 512);
const FLAKE = tex((g, s) => { const q = g.createRadialGradient(s / 2, s / 2, s * 0.08, s / 2, s / 2, s * 0.48); q.addColorStop(0, '#fff'); q.addColorStop(0.55, 'rgba(255,255,255,0.95)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, s, s); }, 64);
const STREAK = tex((g, s) => { g.fillStyle = '#fff'; g.beginPath(); g.moveTo(s / 2, 0); g.quadraticCurveTo(s * 0.56, s * 0.6, s / 2, s); g.quadraticCurveTo(s * 0.44, s * 0.6, s / 2, 0); g.fill(); });
const CRACK = tex((g, s) => {
  g.strokeStyle = '#1c1714'; g.lineCap = 'round'; g.lineJoin = 'round';
  const go = (x, y, a, L, w, d, k) => { let n = 5; g.lineWidth = w; g.beginPath(); g.moveTo(x, y); for (let i = 0; i < n; i++) { a += (hash(k + i, 3) - 0.5) * 0.9; x += Math.cos(a) * L / n; y += Math.sin(a) * L / n; g.lineTo(x, y); if (d && hash(k + i, 8) > 0.45) { g.stroke(); go(x, y, a + (hash(k + i, 4) > 0.5 ? 0.7 : -0.7), L * 0.45, w * 0.55, d - 1, k * 3 + i + 7); g.lineWidth = w; g.beginPath(); g.moveTo(x, y); } } g.stroke(); };
  for (let i = 0; i < 9; i++) go(s / 2, s / 2, (i / 9) * 6.283 + hash(i, 2) * 0.4, s * (0.3 + 0.15 * hash(i, 1)), s * 0.014, 2, i * 13 + 1);
}, 1024);

const KIND = { // counts and speeds at size 1 (a person-sized hit); lengths scale with size
  stomp: { chunks: 26, dust: 34, up: 9, out: 7, star: 0.9, ring: 1, crack: 1, streaks: 10, shake: 0.5 },
  punch: { chunks: 30, dust: 18, up: 6, out: 9, star: 1.2, ring: 0.8, crack: 0, streaks: 14, shake: 0.4 },
  smash: { chunks: 64, dust: 30, up: 8, out: 11, star: 1.3, ring: 1, crack: 0, streaks: 16, shake: 0.6 },
  step: { chunks: 5, dust: 9, up: 3.5, out: 2.5, star: 0, ring: 0, crack: 0, streaks: 0, shake: 0.12 },
};
export const shakesOf = (list) => (list || []).filter((h) => h.shake !== 0).map((h) => ({ t: h.t, amp: h.shake ?? KIND[h.kind || 'punch'].shake, dur: 0.6 }));

// Wind you can see: { kind: "gust", t, dur, pos (centre of the box), box: [w,h,d], dir: [x,y,z], speed, color, n, follow, shake: 0 } = rolling sand near the
// ground, long wind lines, flying grains and tumbling leaves. Particles wrap through the box, staggered, and fade at both ends.
function makeGust(h) {
  const grp = new THREE.Group(), sd = h.seed ?? 1, H = (i, k) => hash(i + sd * 83, k), [px, py, pz] = h.pos, [bw, bh, bd] = h.box || [18, 6, 14], n = h.n ?? 1, V = new THREE.Vector3(...h.dir).normalize(), sp = h.speed ?? 20, col = h.color || '#dcc195', rot = h.rot ?? (V.x >= 0 ? -1 : 1) * (Math.PI / 2 - 0.06), P = [];
  const spr = (map, c) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, color: c, transparent: true, depthWrite: false, opacity: 0 })); grp.add(s); return s; };
  const add = (kind, i, o) => P.push({ o, kind, L: { sand: 0.95, line: 0.42, grain: 0.6, leaf: 1.2, flake: 3.2 }[kind] * (0.8 + 0.5 * H(i, 1)), ph: H(i, 2), x: (H(i, 3) - 0.5) * bw, z: (H(i, 4) - 0.5) * bd, y: H(i, 5), k: H(i, 6), r: H(i, 7) });
  if (h.snow) for (let i = 0; i < 420 * n; i++) add('flake', i + 1000, spr(FLAKE, '#ffffff')); // falling snow: the box is filled with small soft flakes, nothing else
  else { for (let i = 0; i < 34 * n * (h.sand ?? 1); i++) add('sand', i, spr(CLOUDS[i % 4], col)); for (let i = 0; i < 16 * n; i++) add('line', i + 200, spr(STREAK, '#fffaf0')); for (let i = 0; i < 70 * n; i++) add('grain', i + 400, spr(STREAK, h.winter ? '#ffffff' : '#e8d2a6')); }
  const lm = ['#e8862e', '#d9a520', '#6fae3a'].map((c, i) => { const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, side: THREE.DoubleSide }); m.name = `leaf_${sd}_${i}`; return m; });
  if (!h.snow && !h.winter) for (let i = 0; i < 16 * n; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.02, 0.19), lm[i % 3]); m.name = 'debris'; m.castShadow = true; grp.add(m); add('leaf', i + 700, m); }
  grp.userData.update = (time) => {
    const t = time - h.t, env = clamp01(t / 0.25) * clamp01((h.dur - t) / 0.4);
    for (const p of P) {
      const c = (t + 5) / p.L + p.ph, u = c - Math.floor(c), cyc = Math.floor(c), trav = (u - 0.5) * p.L * sp * (0.8 + 0.4 * p.k), jx = (hash(cyc, p.ph * 90) - 0.5) * 3, fade = Math.min(1, u * 5, (1 - u) * 3) * env, o = p.o;
      const x = px + p.x + jx + V.x * trav, z = pz + (h.follow || 0) * t + (p.kind === 'line' ? -Math.abs(p.z) - 2 : p.z) + V.z * trav; // follow: the wind box travels with a runner (studs/s along z); lines stay behind so they never cross a face
      if (p.kind === 'leaf') { o.position.set(x, env > 0 ? 0.3 + p.y * bh * 0.7 + Math.sin(t * 7 + p.r * 9) * 0.5 : -50, z); o.rotation.set(t * (6 + 7 * p.k), p.r * 6 + t * 5, t * 4); o.scale.setScalar(Math.max(1e-4, fade)); continue; }
      if (p.kind === 'flake') { const w = 0.2 + 0.22 * p.k; o.position.set(px + p.x + Math.sin(t * 1.3 + p.r * 9) * 0.5 + (u - 0.5) * 2.5, py + (0.5 - u) * bh, pz + p.z); o.scale.set(w, w, 1); o.material.opacity = 0.95 * Math.min(1, u * 8, (1 - u) * 8) * env; continue; }
      const sw = Math.sin(u * 5 + p.r * 6) * 0.35; let w, l, y, op, ro = rot;
      if (p.kind === 'sand') { w = (1.7 + 2.3 * p.k) * (0.6 + 0.7 * u); l = w * 0.62; y = 0.25 + l * 0.3 + p.y * 0.5; op = 0.78; ro = (p.r - 0.5) * 0.8 + u * 0.6; } else if (p.kind === 'line') { w = 0.2 + 0.16 * p.k; l = 3.5 + 4 * p.r; y = 0.6 + p.y * bh; op = 0.7; } else { w = 0.11; l = 0.4 + 0.5 * p.k; y = 0.15 + p.y * p.y * bh * 0.6; op = 0.9; }
      o.position.set(x, py + y + (p.kind === 'line' ? sw : 0) + (py ? (p.y - 0.5) * bh * 0.8 + V.y * trav : 0), z); o.scale.set(w, l, 1); o.userData.rot = ro; o.material.rotation = ro; o.material.opacity = op * fade;
    }
  };
  return grp;
}

export function makeImpact(h) {
  if (h.kind === 'gust') return makeGust(h);
  const K = { ...KIND[h.kind || 'punch'] }, S = h.size ?? 1, sd = h.seed ?? 1, G = 26 * Math.sqrt(S), sp = Math.sqrt(S);
  const grp = new THREE.Group(), [px, py, pz] = h.pos, floor = h.floor ?? 0, H = (i, k) => hash(i + sd * 57, k);
  const dir = h.dir ? new THREE.Vector3(...h.dir).normalize() : null, colors = h.colors || ['#8d8478', '#a59a8a', '#6f675d'];
  const mats = colors.map((c, i) => { const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.85, flatShading: true }); m.name = `debris_${sd}_${i}`; return m; });
  const chunks = [];
  for (let i = 0; i < (h.chunks ?? K.chunks); i++) {
    const big = H(i, 1) ** 3, r = S * (0.09 + 0.36 * big) * (h.chunkSize ?? 1);
    let g; if (h.shape === 'brick') { const c = 0.75 + 0.4 * H(i, 30); g = new THREE.BoxGeometry(1.5 * c * S * 0.55 * (h.chunkSize ?? 1), 0.62 * S * 0.55 * (h.chunkSize ?? 1), 0.75 * S * 0.55 * (h.chunkSize ?? 1)); } else {
      g = new THREE.IcosahedronGeometry(r, 0); const p = g.attributes.position, jit = new Map();
      for (let v = 0; v < p.count; v++) { const key = [p.getX(v), p.getY(v), p.getZ(v)].map((x) => x.toFixed(3)).join(); if (!jit.has(key)) jit.set(key, 0.68 + 0.6 * H(i * 31 + jit.size, 2)); const j = jit.get(key); p.setXYZ(v, p.getX(v) * j * 1.15, p.getY(v) * j, p.getZ(v) * j * 0.9); }
      g.computeVertexNormals();
    }
    const m = new THREE.Mesh(g, mats[i % mats.length]); m.name = 'debris'; m.castShadow = m.receiveShadow = true;
    const a = H(i, 4) * 6.283, k = 0.35 + 0.85 * H(i, 5), v = new THREE.Vector3(Math.cos(a) * K.out * k, K.up * (0.4 + 0.9 * H(i, 6)), Math.sin(a) * K.out * k);
    if (dir) v.multiplyScalar(0.5).addScaledVector(dir, K.out * (0.5 + 1.1 * H(i, 7)));
    v.multiplyScalar(sp * (h.power ?? 1) * (1.15 - 0.45 * big));
    const spread = h.spread || [0.3 * S, 0.15 * S, 0.3 * S], p0 = new THREE.Vector3(px + (H(i, 8) - 0.5) * 2 * spread[0], Math.max(floor + r, py + (H(i, 9) - 0.5) * 2 * spread[1]), pz + (H(i, 10) - 0.5) * 2 * spread[2]);
    // flight with up to three bounces, solved in closed form
    const rest = floor + (h.shape === 'brick' ? 0.17 * S * (h.chunkSize ?? 1) : r * 0.7), segs = []; let t0 = 0, y = p0.y, vy = v.y, x = p0.x, z = p0.z, vx = v.x, vz = v.z;
    for (let b = 0; b < 4; b++) { const T = (vy + Math.sqrt(Math.max(0, vy * vy + 2 * G * (y - rest)))) / G; segs.push({ t0, T, x, y, z, vx, vy, vz }); x += vx * T; z += vz * T; t0 += T; y = rest; vy = (G * T - vy) * 0.36; vx *= 0.52; vz *= 0.52; }
    segs.end = [x, rest, z, t0]; m.scale.setScalar(1e-4); m.position.set(px, floor - 50, pz); grp.add(m);
    chunks.push({ m, segs, ax: new THREE.Vector3(H(i, 11) - 0.5, H(i, 12) - 0.5, H(i, 13) - 0.5).normalize(), w: (5 + 11 * H(i, 14)) * (1 - 0.5 * big), a0: H(i, 15) * 6.28 });
  }
  const sprite = (map, color, additive) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, color, transparent: true, depthWrite: false, opacity: 0, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending })); grp.add(s); return s; };
  const dust = [], dc = h.dust || '#e9dcc6';
  for (let i = 0; i < (h.dustN ?? K.dust); i++) {
    const s = sprite(CLOUDS[i % 4], dc), a = (i + H(i, 20)) * 2.399, low = h.kind === 'stomp' || h.kind === 'step' ? H(i, 21) < 0.8 : H(i, 21) < 0.4;
    dust.push({ s, a, low, R: S * (low ? 2.2 + 2.6 * H(i, 22) : 0.6 + 1.5 * H(i, 22)) * (h.kind === 'step' ? 0.6 : 1), y: low ? 0.25 + 0.25 * H(i, 23) : 0.4 + 1.5 * H(i, 23), sz: S * (0.9 + 1.2 * H(i, 24)) * (h.kind === 'step' ? 0.6 : 1), L: 0.75 + 0.75 * H(i, 25), rot: (H(i, 26) - 0.5) * 1.6, d: 0.05 * H(i, 27) });
  }
  const star = K.star ? sprite(STAR, h.flash || h.fx || '#fffbe8', true) : null, ring = K.ring ? sprite(RING, h.fx || '#ffffff', false) : null, flat = K.ring && h.kind !== 'punch' ? sprite(RING, h.fx || '#fff6e4', false) : null, crack = (h.crack ?? K.crack) ? sprite(CRACK, '#ffffff', false) : null;
  if (flat) flat.userData.flat = true; if (crack) crack.userData.flat = true;
  for (const s of [star, ring, flat, crack]) if (s) s.userData.big = true;
  const streaks = Array.from({ length: K.streaks }, (_, i) => { const s = sprite(STREAK, h.fx || '#ffffff', false), a = (i / K.streaks) * 6.283 + H(i, 40) * 0.4; s.userData.dir = new THREE.Vector3(Math.cos(a), Math.sin(a) * (h.kind === 'stomp' ? Math.sign(Math.sin(a)) : 1), 0.15); return s; });
  grp.userData.update = (time) => {
    const t = time - h.t;
    for (const c of chunks) {
      if (t < 0) { c.m.scale.setScalar(1e-4); c.m.position.set(px, floor - 50, pz); continue; }
      const q = c.segs.find((s) => t < s.t0 + s.T); let spin;
      if (q) { const u = t - q.t0; c.m.position.set(q.x + q.vx * u, q.y + q.vy * u - 0.5 * G * u * u, q.z + q.vz * u); spin = t; } else { const e = c.segs.end; c.m.position.set(e[0], e[1], e[2]); spin = e[3]; }
      const first = c.segs[0].T; c.m.quaternion.setFromAxisAngle(c.ax, c.a0 + c.w * (Math.min(spin, first) + 0.4 * Math.max(0, spin - first))); c.m.scale.setScalar(1);
    }
    for (const d of dust) {
      const u = (t - d.d) / d.L, o = d.s; if (t < d.d || u > 1) { o.material.opacity = 0; continue; }
      const k = 1 - (1 - u) ** 4, sz = d.sz * (0.45 + 1.15 * k); o.scale.set(sz, sz * 0.9, 1);
      const x = Math.cos(d.a) * d.R * k, z = Math.sin(d.a) * d.R * k; o.position.set(px + x + (dir ? dir.x * d.R * k * 0.7 : 0), (d.low ? floor : py) + (d.low ? sz * 0.28 : d.y * S * k * 0.6) + 0.35 * S * u, pz + z + (dir ? dir.z * d.R * k * 0.7 : 0));
      o.userData.rot = d.rot * (0.5 + k); o.material.rotation = o.userData.rot; o.material.opacity = 0.8 * Math.min(1, u * 14) * (1 - u) ** 1.5;
    }
    const show = (o, L, size, op, y = 0) => { if (!o) return; const u = t / L; if (t < 0 || u >= 1) { o.material.opacity = 0; return; } const s = size(1 - (1 - u) ** 3); o.scale.set(s, s, 1); o.position.set(px, y || py, pz); o.material.opacity = op(u); };
    show(star, 0.12, (k) => S * K.star * (2.8 + 1.9 * k), (u) => 0.6 * (1 - u ** 3));
    show(ring, 0.3, (k) => S * (1.5 + 8.5 * k), (u) => 0.75 * (1 - u) ** 1.4);
    show(flat, 0.45, (k) => S * (2 + 14 * k), (u) => 0.7 * (1 - u) ** 1.3, floor + 0.12);
    if (crack) { crack.scale.set(S * 7.5, S * 7.5, 1); crack.position.set(px, floor + 0.07, pz); crack.material.opacity = t >= 0 ? 0.9 : 0; }
    streaks.forEach((s, i) => { const u = t / (0.16 + 0.08 * H(i, 41)); if (t < 0 || u >= 1) { s.material.opacity = 0; return; } const k = 1 - (1 - u) ** 2, r = S * (0.9 + 3.6 * k), L = S * (1.6 + 1.4 * H(i, 42)) * (1 - 0.6 * u), v = s.userData.dir; s.position.set(px + v.x * r, py + v.y * r, pz + v.z * r); s.scale.set(S * 0.16, L, 1); s.material.opacity = 0.95 * (1 - u ** 2); });
  };
  return grp;
}

// Hand-keyed animation for moves that need weight. Actor "anim": [{ t, ease, Torso, LeftArm, RightArm, LeftLeg, RightLeg, Head: [deg], hip: studs the hips
// drop, pos: [x,y,z], rotY }]. The ease belongs to the arriving key. Replaces poses, springs and idle for that actor.
const EZ = { lin: (x) => x, io: (x) => x * x * (3 - 2 * x), in: (x) => x ** 3, out: (x) => 1 - (1 - x) ** 3, snap: (x) => 1 - (1 - x) ** 5, slam: (x) => x ** 4, back: (x) => 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2 };
// Silky: every channel is averaged over a few hundredths of a second (no velocity corners), the head and arms trail the hips a touch
// (follow-through), and a slow breath keeps holds alive.
const LAG = { Head: 0.045, LeftArm: 0.03, RightArm: 0.03, Torso: 0.01 }, WIN = [[-0.026, 0.2], [-0.013, 0.2], [0, 0.2], [0.013, 0.2], [0.026, 0.2]];
export function applyAnim(A, t) {
  const K = A.spec.anim, D = Math.PI / 180, P = A.parts, a = K[0];
  const raw = (k, d, s) => { let i = 0; while (i < K.length - 1 && s >= K[i + 1].t) i++; const a = K[i], b = K[Math.min(i + 1, K.length - 1)], u = b === a ? 0 : EZ[b.ease || 'io'](clamp01((s - a.t) / (b.t - a.t))), p = a[k] ?? d, q = b[k] ?? d; return Array.isArray(p) ? p.map((x, j) => x + (q[j] - x) * u) : p + (q - p) * u; };
  const v = (k, d) => { const o = [0, 0, 0], L = LAG[k] || 0; for (const [e, w] of WIN) raw(k, d, t - L + e).forEach((x, j) => { o[j] += x * w; }); if (A.spec.breath) { const m = Math.sin(t * 3.4 + L * 30) * A.spec.breath; if (k === 'Torso') o[0] += m; if (k === 'LeftArm') o[2] += m; if (k === 'RightArm') o[2] -= m; if (k === 'Head') o[0] -= m * 0.7; } return o; };
  const n = (k, d) => WIN.reduce((s, [e, w]) => s + w * raw(k, d, t + e), 0);
  if (a.pos) A.root.position.set(...v('pos', [0, 0, 0])); if (a.rotY !== undefined) A.root.rotation.y = D * n('rotY', 0);
  const hip = n('hip', 0), T = v('Torso', [0, 0, 0]);
  for (const j of ['Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg', 'Head']) { const o = P[j], r = o.userData.rest || { x: 0, y: 0, z: 0 }, e = v(j, [0, 0, 0]); o.rotation.set(r.x + D * e[0], r.y + D * e[1], r.z + D * e[2]); }
  P.Torso.position.copy(P.Torso.userData.restPos); P.Torso.position.y -= hip + 1 - Math.cos(D * T[0]); P.Torso.position.z += Math.sin(D * T[0]);
  for (const j of ['LeftLeg', 'RightLeg']) { const o = P[j]; o.rotation.x -= D * T[0]; o.rotation.y -= D * T[1]; o.rotation.z -= D * T[2]; const L = A.spec.legLen || 2, c = Math.max(0.6, Math.cos(D * v(j, [0, 0, 0])[0]) * Math.cos(D * v(j, [0, 0, 0])[2])); o.scale.y = Math.min(1.2, Math.max(0.4, (L - hip) / (L * c))); } // feet stay on the floor: the leg fits the distance
}
