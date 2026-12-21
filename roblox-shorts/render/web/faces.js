// Roblox-style face decals painted in code (no image files, no AI).
// A face = eyes + brows + mouth (+ extras), drawn on a 512x512 canvas that wraps the front of the head.
// Per frame the actor picks: expression, blink phase, mouth viseme (when talking) and a brow lift.
import * as THREE from 'three';

const INK = '#1b1414';
const cache = new Map();

// ---------------------------------------------------------------- expressions
// eyes: dot | big | wide | scared | angry | half | sad | squeeze | happy | soft | side | focus | confused | wink
// mouth: flat | smile | grin | o | small_o | frown | wobble | smirk | teeth | shout | wail | soft | squiggle | tight | awe
// brows: [y (neg = up), tilt (pos = inner ends up / worried, neg = angry V), asym (right brow extra y)]
export const EXPRESSIONS = {
  neutral:    { eyes: 'dot', brows: [0, 0], mouth: 'flat' },
  happy:      { eyes: 'dot', brows: [-8, 0.05], mouth: 'smile', blush: 1 },
  awe:        { eyes: 'big', brows: [-22, 0.12], mouth: 'awe', blush: 1 },
  shocked:    { eyes: 'wide', brows: [-40, 0.25], mouth: 'o' },
  scared:     { eyes: 'scared', brows: [-26, 0.45], mouth: 'wobble', sweat: 1 },
  angry:      { eyes: 'angry', brows: [12, -0.42], mouth: 'frown' },
  smug:       { eyes: 'half', brows: [0, -0.1, -22], mouth: 'smirk' },
  sad:        { eyes: 'sad', brows: [-6, 0.42], mouth: 'frown' },
  crying:     { eyes: 'squeeze', brows: [-10, 0.5], mouth: 'wail', tears: 1 },
  determined: { eyes: 'focus', brows: [8, -0.3], mouth: 'tight' },
  whisper:    { eyes: 'side', brows: [-6, 0.0, -14], mouth: 'small_o', mouthX: 18 },
  cheering:   { eyes: 'happy', brows: [-24, 0.1], mouth: 'shout', blush: 1 },
  shouting:   { eyes: 'angry', brows: [6, -0.3], mouth: 'shout' },
  confused:   { eyes: 'confused', brows: [-6, 0.0, -26], mouth: 'squiggle' },
  relieved:   { eyes: 'soft', brows: [-10, 0.2], mouth: 'soft', blush: 1 },
  gritted:    { eyes: 'angry', brows: [10, -0.45], mouth: 'teeth', sweat: 1 },
  wink:       { eyes: 'wink', brows: [-8, 0, 10], mouth: 'grin', blush: 1 },
  boo:        { eyes: 'angry', brows: [10, -0.4], mouth: 'o' },
  tired:      { eyes: 'half', brows: [14, 0.12], mouth: 'flat' },
  smile_small:{ eyes: 'dot', brows: [-4, 0], mouth: 'soft' },
  grin:       { eyes: 'dot', brows: [-10, 0.05], mouth: 'grin', blush: 1 },
};
export const FACE_NAMES = Object.keys(EXPRESSIONS);

// ---------------------------------------------------------------- parts
const EX = [198, 314], EY = 228;

function oval(g, x, y, w, h, col = INK) { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, w, h, 0, 0, Math.PI * 2); g.fill(); }
function glints(g, x, y, w, h, look = [0, 0]) {
  oval(g, x - w * 0.3 + look[0], y - h * 0.36 + look[1], w * 0.36, h * 0.24, '#fff');
  oval(g, x + w * 0.3 + look[0], y + h * 0.3 + look[1], w * 0.14, w * 0.14, '#fff');
}
function arc(g, x, y, r, a0, a1, lw = 15) { g.strokeStyle = INK; g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); g.arc(x, y, r, a0, a1); g.stroke(); }
function stroke(g, pts, lw = 14, col = INK) {
  g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round';
  g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
}

function drawEye(g, type, i, blink, look, opts) {
  const x = EX[i], y = EY, s = i ? 1 : -1;
  if (blink === 2 && !['happy', 'squeeze', 'soft'].includes(type)) { arc(g, x, y - 10, 30, Math.PI * 0.15, Math.PI * 0.85, 13); return; }
  g.save();
  if (blink === 1) { g.beginPath(); g.rect(x - 70, y - 2, 140, 120); g.clip(); }
  switch (type) {
    case 'big': oval(g, x, y - 6, 34, 50); glints(g, x, y - 6, 34, 50, look); oval(g, x - 10, y + 22, 6, 6, '#fff'); break;
    case 'wide': case 'scared': {
      const w = type === 'wide' ? 44 : 38, h = type === 'wide' ? 54 : 46;
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 10;
      g.beginPath(); g.ellipse(x, y - 6, w, h, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      oval(g, x - s * 6 + look[0], y - 10 + look[1], type === 'wide' ? 15 : 12, type === 'wide' ? 15 : 12);
      break;
    }
    case 'angry': oval(g, x, y + 4, 24, 32); glints(g, x, y + 4, 24, 32, look);
      g.fillStyle = '#000'; g.globalCompositeOperation = 'destination-out';
      g.beginPath(); g.moveTo(x - 40, y - 40); g.lineTo(x + 40, y - 40); g.lineTo(x + 40, y + (s > 0 ? -16 : 6)); g.lineTo(x - 40, y + (s > 0 ? 6 : -16)); g.fill();
      g.globalCompositeOperation = 'source-over'; break;
    case 'half': oval(g, x, y + 6, 26, 30); glints(g, x, y + 6, 26, 30, look);
      g.globalCompositeOperation = 'destination-out'; g.fillRect(x - 40, y - 40, 80, 42); g.globalCompositeOperation = 'source-over';
      stroke(g, [[x - 32, y + 2], [x + 32, y + 2]], 11); break;
    case 'sad': oval(g, x, y + 8, 22, 30); glints(g, x, y + 8, 22, 30, [look[0], 6]); break;
    case 'squeeze': stroke(g, [[x - s * 26, y - 22], [x + s * 22, y], [x - s * 26, y + 20]], 14); break;
    case 'happy': g.strokeStyle = INK; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 27, y + 12); g.quadraticCurveTo(x, y - 34, x + 27, y + 12); g.stroke(); break;
    case 'soft': g.strokeStyle = INK; g.lineWidth = 14; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 26, y - 6); g.quadraticCurveTo(x, y + 24, x + 26, y - 6); g.stroke(); break;
    case 'side': oval(g, x, y, 24, 34); glints(g, x + 12, y, 18, 30, [8, 0]); break;
    case 'focus': oval(g, x, y + 4, 24, 32); glints(g, x, y + 4, 24, 32, look);
      g.globalCompositeOperation = 'destination-out'; g.fillRect(x - 40, y - 40, 80, 30); g.globalCompositeOperation = 'source-over';
      stroke(g, [[x - 30, y - 10], [x + 30, y - 10]], 10); break;
    case 'confused': { const k = i ? 1.15 : 0.8; oval(g, x, y, 24 * k, 34 * k); glints(g, x, y, 24 * k, 34 * k, look); break; }
    case 'wink': if (i) { g.strokeStyle = INK; g.lineWidth = 15; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 26, y + 12); g.quadraticCurveTo(x, y - 30, x + 26, y + 12); g.stroke(); } else { oval(g, x, y, 25, 36); glints(g, x, y, 25, 36, look); } break;
    default: oval(g, x, y, 25, 36); glints(g, x, y, 25, 36, look);
  }
  g.restore();
  if (blink === 1 && !['happy', 'squeeze', 'soft', 'half'].includes(type)) stroke(g, [[x - 32, y - 2], [x + 32, y - 2]], 11);
  if (opts.lashes && !['happy', 'squeeze', 'soft'].includes(type) && blink !== 2) {
    stroke(g, [[x + s * 22, y - 30], [x + s * 36, y - 42]], 7); stroke(g, [[x + s * 28, y - 20], [x + s * 44, y - 26]], 7);
  }
  if (opts.tired && ['dot', 'side', 'big'].includes(type) && blink === 0) stroke(g, [[x - 30, y - 12], [x + 30, y - 12]], 9);
}

function drawBrows(g, [y0 = 0, tilt = 0, asym = 0], lift, opts) {
  const thick = opts.brow || 15;
  for (const i of [0, 1]) {
    const x = EX[i], y = 150 + y0 + (i ? asym : 0) - lift * 14;
    const ang = (i ? 1 : -1) * tilt;
    g.save(); g.translate(x, y); g.rotate(ang);
    g.fillStyle = opts.browColor || INK; g.beginPath(); g.roundRect(-32, -thick / 2, 64, thick, thick / 2); g.fill();
    g.restore();
  }
}

const MY = 330;
function drawMouth(g, type, dx = 0, big = 1) {
  const x = 256 + dx, y = MY;
  switch (type) {
    case 'smile': arc(g, x, y - 52, 62, Math.PI * 0.2, Math.PI * 0.8, 16); break;
    case 'soft': arc(g, x, y - 40, 40, Math.PI * 0.27, Math.PI * 0.73, 14); break;
    case 'grin': case 'E': {
      const w = type === 'E' ? 44 * big : 58, h = type === 'E' ? 22 * big : 36;
      g.fillStyle = INK; g.beginPath(); g.moveTo(x - w, y - 10); g.quadraticCurveTo(x, y - 4, x + w, y - 10); g.quadraticCurveTo(x, y + h * 1.6, x - w, y - 10); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(x - w * 0.8, y - 8); g.quadraticCurveTo(x, y - 2, x + w * 0.8, y - 8); g.lineTo(x + w * 0.7, y + 4); g.quadraticCurveTo(x, y + 8, x - w * 0.7, y + 4); g.fill();
      break;
    }
    case 'o': oval(g, x, y + 10, 30, 40); oval(g, x, y + 32, 18, 11, '#c4505c'); break;
    case 'A': oval(g, x, y + 4, 30 * big, 30 * big); oval(g, x, y + 4 + 18 * big, 16 * big, 8 * big, '#c4505c'); break;
    case 'O': oval(g, x, y + 4, 20 * big, 26 * big); break;
    case 'U': oval(g, x, y + 2, 13 * big, 15 * big); break;
    case 'small_o': oval(g, x, y + 4, 15, 17); break;
    case 'awe': oval(g, x, y + 2, 28, 24); g.globalCompositeOperation = 'destination-out'; g.fillRect(x - 40, y - 30, 80, 28); g.globalCompositeOperation = 'source-over';
      oval(g, x, y + 14, 14, 7, '#d9606a'); break;
    case 'frown': arc(g, x, y + 46, 44, Math.PI * 1.25, Math.PI * 1.75, 15); break;
    case 'wobble': stroke(g, [[x - 40, y + 10], [x - 22, y - 2], [x - 6, y + 10], [x + 10, y - 2], [x + 26, y + 10], [x + 40, y]], 12); break;
    case 'smirk': stroke(g, [[x - 30, y + 2], [x + 10, y + 4], [x + 38, y - 12]], 14); break;
    case 'teeth':
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 10; g.beginPath(); g.roundRect(x - 50, y - 14, 100, 34, 10); g.fill(); g.stroke();
      stroke(g, [[x - 48, y + 3], [x + 48, y + 3]], 6); for (const k of [-25, 0, 25]) stroke(g, [[x + k, y - 12], [x + k, y + 18]], 5); break;
    case 'shout': {
      const k = big;
      g.fillStyle = INK; g.beginPath(); g.moveTo(x - 52 * k, y - 18); g.quadraticCurveTo(x, y - 30, x + 52 * k, y - 18); g.quadraticCurveTo(x + 40 * k, y + 62 * k, x, y + 66 * k);
      g.quadraticCurveTo(x - 40 * k, y + 62 * k, x - 52 * k, y - 18); g.fill();
      oval(g, x, y + 44 * k, 26 * k, 14 * k, '#d9606a');
      g.fillStyle = '#fff'; g.fillRect(x - 36 * k, y - 22, 72 * k, 12);
      break;
    }
    case 'wail': g.fillStyle = INK; g.beginPath(); g.ellipse(x, y + 14, 44, 32, 0, Math.PI, 0); g.lineTo(x + 44, y + 30); g.quadraticCurveTo(x, y + 52, x - 44, y + 30); g.fill();
      oval(g, x, y + 34, 22, 9, '#d9606a'); break;
    case 'squiggle': stroke(g, [[x - 34, y + 4], [x - 16, y - 6], [x, y + 4], [x + 16, y - 6], [x + 34, y + 4]], 12); break;
    case 'tight': stroke(g, [[x - 34, y + 6], [x, y + 2], [x + 34, y + 6]], 15); break;
    case 'M': stroke(g, [[x - 26, y + 4], [x + 26, y + 4]], 14); break;
    default: stroke(g, [[x - 30, y - 8], [x, y], [x + 30, y - 8]], 15); // flat
  }
}

function extras(g, ex, opts) {
  if (ex.blush || opts.blushAlways) { g.fillStyle = 'rgba(232,90,90,0.25)'; for (const x of [140, 372]) { g.beginPath(); g.ellipse(x, 300, 34, 18, 0, 0, Math.PI * 2); g.fill(); } }
  if (opts.freckles) { g.fillStyle = 'rgba(120,60,40,0.55)'; for (const [x, y] of [[132, 286], [150, 300], [118, 304], [380, 286], [362, 300], [394, 304]]) { g.beginPath(); g.arc(x, y, 4.5, 0, Math.PI * 2); g.fill(); } }
  if (opts.stubble) { g.fillStyle = 'rgba(60,40,30,0.18)'; g.beginPath(); g.ellipse(256, 400, 150, 70, 0, Math.PI, 0, true); g.fill(); }
  if (ex.tears) { g.fillStyle = 'rgba(120,200,255,0.9)'; for (const x of [EX[0], EX[1]]) { g.beginPath(); g.roundRect(x - 10, 250, 20, 200, 10); g.fill(); } }
  if (ex.sweat) { g.fillStyle = 'rgba(140,210,255,0.95)'; g.beginPath(); g.moveTo(402, 110); g.quadraticCurveTo(428, 160, 402, 168); g.quadraticCurveTo(376, 160, 402, 110); g.fill(); }
  if (opts.glasses) { g.strokeStyle = '#3a2a22'; g.lineWidth = 9; for (const x of EX) { g.beginPath(); g.arc(x, EY, 50, 0, Math.PI * 2); g.stroke(); } stroke(g, [[EX[0] + 50, EY - 6], [EX[1] - 50, EY - 6]], 8, '#3a2a22'); }
  if (opts.mustache) {
    g.fillStyle = opts.mustache;
    for (const s of [-1, 1]) { g.beginPath(); g.ellipse(256 + s * 38, 292, 44, 22, s * 0.25, 0, Math.PI * 2); g.fill(); }
    g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 4; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(256 + s * 38, 292, 44, 22, s * 0.25, 0, Math.PI * 2); g.stroke(); }
  }
}

function paint(g, st) {
  const ex = EXPRESSIONS[st.expr] || EXPRESSIONS.neutral, o = st.opts || {};
  for (const i of [0, 1]) drawEye(g, ex.eyes, i, st.blink, st.look || [0, 0], o);
  drawBrows(g, ex.brows || [0, 0], st.lift || 0, o);
  const loud = ex.mouth === 'shout' || ex.mouth === 'wail';
  const m = st.viseme && st.viseme !== 'rest' ? (loud ? { A: 'shout', O: 'shout', E: 'shout', U: 'o', M: ex.mouth }[st.viseme] : st.viseme) : ex.mouth;
  drawMouth(g, m === 'M' && ex.mouth !== 'flat' ? ex.mouth === 'smile' || ex.mouth === 'grin' ? 'soft' : 'M' : m, ex.mouthX || 0,
    loud && st.viseme ? { A: 1.05, O: 0.85, E: 0.92 }[st.viseme] || 1 : 1);
  extras(g, ex, o);
}

export function faceTexture(st) {
  const key = JSON.stringify(st);
  if (cache.has(key)) return cache.get(key);
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d');
  // the decal spans 1.44 x 0.86 studs: squash x so circles stay round, and scale features up
  g.translate(256, 244); g.scale(0.62 * 1.36, 1.3); g.translate(-256, -256);
  paint(g, st);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  cache.set(key, tex);
  return tex;
}

// Front-wrapping decal for a head whose neck pivot is `head` (cylinder r=0.62, centre +0.62 up).
export function addFaceDecal(head, opts) {
  const geo = new THREE.CylinderGeometry(0.628, 0.628, 0.86, 48, 1, true, -1.15, 2.3);
  const m = new THREE.MeshStandardMaterial({ transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false });
  const mesh = new THREE.Mesh(geo, m);
  mesh.position.y = 0.6; mesh.name = 'FaceDecal'; mesh.renderOrder = 2;
  mesh.userData.opts = opts || {};
  head.add(mesh);
  return mesh;
}

export function setFace(decal, st) {
  st.opts = decal.userData.opts;
  const tex = faceTexture(st);
  if (decal.material.map === tex) return;
  decal.material.map = tex; decal.material.needsUpdate = true;
}

// ---------------------------------------------------------------- automatic blink + lip flap
/** 0 open, 1 half, 2 closed. Deterministic blink schedule per actor seed. */
export function blinkAt(t, seed) {
  let a = Math.floor(seed * 1000) + 7, tt = 0.4 + (seed % 1) * 1.5;
  const r = () => { a = (a * 16807) % 2147483647; return a / 2147483647; };
  while (tt < t + 1) {
    const d = t - tt;
    if (d >= 0 && d < 0.05) return 1; if (d >= 0.05 && d < 0.11) return 2; if (d >= 0.11 && d < 0.16) return 1;
    tt += 2.0 + r() * 2.6;
  }
  return 0;
}
const VIS = ['A', 'E', 'O', 'M', 'A', 'U', 'E', 'A', 'M', 'O'];
/** Simple viseme flap: changes every ~85 ms, closes briefly every few syllables. */
export function visemeAt(t, seed, ranges) {
  for (const [a, b] of ranges || []) {
    if (t >= a && t < b) {
      const k = Math.floor((t - a) / 0.085), h = Math.abs(Math.sin(k * 12.9898 + seed * 78.233) * 43758.5453) % 1;
      return VIS[Math.floor(h * VIS.length)];
    }
  }
  return null;
}
