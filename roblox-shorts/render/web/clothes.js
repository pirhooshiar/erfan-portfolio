// Roblox-style clothing painted in code: every body part gets box-projected UVs into a 6-face atlas
// (front, back, top / right, left, bottom), like a classic Roblox shirt/pants template, and a painter
// draws seams, pockets, drawstrings, lapels, belts, laces... in stud units. No image files.
import * as THREE from 'three';

const AT = 1024, COLS = 3, RW = Math.floor(AT / COLS), RH = AT / 2;
// face index -> [col,row]; 0 front(+z) 1 back(-z) 2 top(+y) 3 right(+x, the character's left) 4 left(-x) 5 bottom(-y)
const CELL = [[0, 0], [1, 0], [2, 0], [0, 1], [1, 1], [2, 1]];

/** Rewrite a geometry as non-indexed with per-triangle box-projected UVs into the atlas. Returns face dims. */
export function boxUV(geo) {
  const g = geo.index ? geo.toNonIndexed() : geo.clone();
  g.computeBoundingBox();
  const { min, max } = g.boundingBox, s = new THREE.Vector3().subVectors(max, min);
  const p = g.attributes.position, uv = new Float32Array(p.count * 2);
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
  const pad = 3 / AT;
  for (let i = 0; i < p.count; i += 3) {
    a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1); c.fromBufferAttribute(p, i + 2);
    n.subVectors(c, b).cross(a.clone().sub(b)).normalize();
    const ax = Math.abs(n.x), ay = Math.abs(n.y), az = Math.abs(n.z);
    const f = az >= ax && az >= ay ? (n.z > 0 ? 0 : 1) : ax >= ay ? (n.x > 0 ? 3 : 4) : (n.y > 0 ? 2 : 5);
    for (let k = 0; k < 3; k++) {
      const v = [a, b, c][k];
      let u, w;
      const X = (v.x - min.x) / s.x, Y = (max.y - v.y) / s.y, Z = (v.z - min.z) / s.z;
      if (f === 0) { u = X; w = Y; } else if (f === 1) { u = 1 - X; w = Y; } else if (f === 3) { u = 1 - Z; w = Y; }
      else if (f === 4) { u = Z; w = Y; } else if (f === 2) { u = X; w = Z; } else { u = X; w = 1 - Z; }
      u = THREE.MathUtils.clamp(u, 0, 1); w = THREE.MathUtils.clamp(w, 0, 1);
      const [col, row] = CELL[f];
      uv[(i + k) * 2] = (col * RW) / AT + pad + u * (RW / AT - 2 * pad);
      uv[(i + k) * 2 + 1] = 1 - ((row * RH) / AT + pad + w * (RH / AT - 2 * pad));
    }
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return { geo: g, size: s };
}

// face -> surface size in studs (u, v)
const faceDims = (s, f) => (f < 2 ? [s.x, s.y] : f === 2 || f === 5 ? [s.x, s.z] : [s.z, s.y]);

/** Paint an atlas for one part. painter(g, face, W, H) draws in stud units, origin top-left of that face. */
export function atlas(size, painter, seed = 1) {
  const cv = document.createElement('canvas'); cv.width = cv.height = AT;
  const g = cv.getContext('2d');
  for (let f = 0; f < 6; f++) {
    const [col, row] = CELL[f], [W, H] = faceDims(size, f);
    g.save();
    g.beginPath(); g.rect(col * RW, row * RH, RW, RH); g.clip();
    g.translate(col * RW, row * RH); g.scale(RW / W, RH / H);
    g.lineCap = 'round'; g.lineJoin = 'round';
    painter(g, f, W, H, rng(seed * 31 + f));
    g.restore();
  }
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return tex;
}

// ------------------------------------------------------------------ painting helpers (stud units)
export function rng(a) { return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function shade(hex, k) { // k<0 darker, k>0 lighter
  const c = new THREE.Color(hex); const t = k < 0 ? new THREE.Color(0, 0, 0) : new THREE.Color(1, 1, 1);
  return '#' + c.lerp(t, Math.abs(k)).getHexString();
}
function fabric(g, W, H, col, r, grain = 0.05) {
  g.fillStyle = col; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 260 * W * H; i++) { // knit speckle
    g.fillStyle = r() < 0.5 ? `rgba(0,0,0,${grain * r()})` : `rgba(255,255,255,${grain * 0.8 * r()})`;
    g.fillRect(r() * W, r() * H, 0.025, 0.025);
  }
}
function vshade(g, W, H, top = 0.0, bot = 0.12) { // soft baked shading like Roblox clothing templates
  const gr = g.createLinearGradient(0, 0, 0, H);
  gr.addColorStop(0, `rgba(255,255,255,${top})`); gr.addColorStop(1, `rgba(0,0,0,${bot})`);
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
}
function edgeShade(g, W, H, a = 0.12) {
  for (const [x0, x1] of [[0, 0.16], [W, W - 0.16]]) {
    const gr = g.createLinearGradient(x0, 0, x1, 0);
    gr.addColorStop(0, `rgba(0,0,0,${a})`); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(Math.min(x0, x1), 0, 0.16, H);
  }
}
function line(g, pts, col, w, dash) {
  g.strokeStyle = col; g.lineWidth = w; g.setLineDash(dash || []);
  g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); g.setLineDash([]);
}
const stitch = (g, pts, col) => line(g, pts, col, 0.022, [0.06, 0.045]);
function ribs(g, x, y, w, h, col) {
  g.fillStyle = col; g.fillRect(x, y, w, h);
  for (let k = x + 0.04; k < x + w; k += 0.07) line(g, [[k, y + 0.02], [k, y + h - 0.02]], 'rgba(0,0,0,0.16)', 0.02);
  line(g, [[x, y], [x + w, y]], 'rgba(0,0,0,0.25)', 0.025);
}
function rrect(g, x, y, w, h, r, fill, stroke, sw = 0.03) {
  g.beginPath(); g.roundRect(x, y, w, h, r);
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (stroke) { g.strokeStyle = stroke; g.lineWidth = sw; g.stroke(); }
}
function dot(g, x, y, r, col) { g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); }
function pinstripe(g, W, H, col, step = 0.16, a = 0.12) {
  g.strokeStyle = col; g.globalAlpha = a; g.lineWidth = 0.014;
  for (let x = step / 2; x < W; x += step) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
  g.globalAlpha = 1;
}
function herringbone(g, W, H, col, a = 0.07) {
  g.strokeStyle = col; g.globalAlpha = a; g.lineWidth = 0.02;
  for (let x = 0; x < W; x += 0.12) for (let y = 0; y < H; y += 0.1) {
    const d = (Math.round(x / 0.12) % 2) ? 1 : -1;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + 0.1, y + 0.05 * d); g.stroke();
  }
  g.globalAlpha = 1;
}
function star5(g, cx, cy, ro, ri, col) {
  g.fillStyle = col; g.beginPath();
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? ri : ro; g.lineTo(cx + r * Math.cos(a), cy + r * Math.sin(a)); }
  g.closePath(); g.fill();
}
function belt(g, W, y, col, buckle, front) {
  g.fillStyle = col; g.fillRect(0, y, W, 0.17);
  line(g, [[0, y + 0.03], [W, y + 0.03]], 'rgba(255,255,255,0.12)', 0.015);
  if (front) {
    rrect(g, W / 2 - 0.16, y - 0.02, 0.32, 0.21, 0.04, buckle, shade(buckle, -0.35), 0.025);
    rrect(g, W / 2 - 0.08, y + 0.04, 0.16, 0.09, 0.02, col);
  } else for (const x of [W * 0.2, W * 0.5, W * 0.8]) g.fillStyle = shade(col, -0.3), g.fillRect(x - 0.04, y - 0.02, 0.08, 0.21);
}

// ------------------------------------------------------------------ outfits
// wear.top.style: hoodie | tee | suit | cardigan | vest | track | coat | hero | dress
export function paintTorso(wear) {
  const t = wear.top, P = wear.pants;
  return (g, f, W, H, r) => {
    fabric(g, W, H, t.color, r, t.style === 'hero' ? 0.02 : 0.06);
    if (t.style === 'tank') { // sleeveless tank top (grape dub): bare shoulders, scoop neck, ribbed trim on every edge
      const skin = wear.skin, tr = shade(t.trim || t.color, -0.1);
      if (f === 2) { g.fillStyle = skin; g.fillRect(0, 0, W, H); g.fillStyle = t.color; g.fillRect(W * 0.22, 0, W * 0.14, H); g.fillRect(W * 0.64, 0, W * 0.14, H); return; }
      if (f === 5) return;
      if (f === 3 || f === 4) { g.fillStyle = skin; g.beginPath(); g.ellipse(W / 2, 0, W * 0.62, 0.42, 0, 0, Math.PI); g.fill();
        g.strokeStyle = tr; g.lineWidth = 0.07; g.beginPath(); g.ellipse(W / 2, 0, W * 0.62, 0.42, 0, 0, Math.PI); g.stroke(); }
      else {
        g.fillStyle = skin; g.beginPath(); g.ellipse(W / 2, 0, W * 0.14, f === 0 ? 0.42 : 0.22, 0, 0, Math.PI); g.fill(); // neck scoop
        for (const x of [0, W]) { g.beginPath(); g.ellipse(x, 0, W * 0.22, 0.55, 0, 0, Math.PI * 2); g.fill(); }          // armholes
        g.strokeStyle = tr; g.lineWidth = 0.07;
        g.beginPath(); g.ellipse(W / 2, 0, W * 0.14, f === 0 ? 0.42 : 0.22, 0, 0, Math.PI); g.stroke();
        for (const x of [0, W]) { g.beginPath(); g.ellipse(x, 0, W * 0.22, 0.55, 0, 0, Math.PI * 2); g.stroke(); }
        if (f === 0) for (let y = 0.75; y < H - 0.35; y += 0.3) line(g, [[W * 0.36, y], [W * 0.5, y + 0.12], [W * 0.64, y]], shade(t.color, -0.22), 0.03); // stitched chevrons
      }
      belt(g, W, H - 0.17, P.belt || shade(P.color, -0.4), '#c9c9cf', f === 0);
      vshade(g, W, H, 0.04, 0.1);
      return;
    }
    if (t.pattern === 'pinstripe') pinstripe(g, W, H, shade(t.color, 0.5));
    if (t.pattern === 'herringbone') herringbone(g, W, H, shade(t.color, -0.5));
    if (t.pattern === 'knit') for (let x = 0.05; x < W; x += 0.1) line(g, [[x, 0], [x, H]], 'rgba(0,0,0,0.07)', 0.03);
    if (f === 2 || f === 5) return;
    const front = f === 0, back = f === 1;
    const S = t.style;
    if (S === 'hoodie') {
      if (front) {
        g.fillStyle = shade(t.color, -0.25); g.beginPath(); g.ellipse(W / 2, 0, 0.55, 0.3, 0, 0, Math.PI); g.fill(); // neckline
        line(g, [[W / 2 - 0.55, 0.02], [W / 2, 0.3], [W / 2 + 0.55, 0.02]], shade(t.color, -0.4), 0.035);
        for (const dx of [-0.24, 0.24]) {
          line(g, [[W / 2 + dx, 0.22], [W / 2 + dx * 1.05, 0.82]], t.string || '#f3efe6', 0.06);
          rrect(g, W / 2 + dx * 1.05 - 0.04, 0.8, 0.08, 0.12, 0.02, shade(t.string || '#f3efe6', -0.3));
        }
        // kangaroo pocket
        const y0 = 1.12, y1 = 1.72;
        g.fillStyle = shade(t.color, -0.07); g.beginPath();
        g.moveTo(W / 2 - 0.55, y0); g.lineTo(W / 2 + 0.55, y0); g.lineTo(W / 2 + 0.78, y1); g.lineTo(W / 2 - 0.78, y1); g.closePath(); g.fill();
        line(g, [[W / 2 - 0.55, y0], [W / 2 + 0.55, y0]], shade(t.color, -0.3), 0.03);
        stitch(g, [[W / 2 - 0.5, y0 + 0.06], [W / 2 + 0.5, y0 + 0.06]], shade(t.color, 0.3));
        for (const sx of [-1, 1]) {
          line(g, [[W / 2 + sx * 0.55, y0], [W / 2 + sx * 0.78, y1]], shade(t.color, -0.35), 0.03);
          stitch(g, [[W / 2 + sx * 0.5, y0 + 0.08], [W / 2 + sx * 0.7, y1 - 0.02]], shade(t.color, 0.3));
        }
        if (t.badge) star5(g, W * 0.72, 0.55, 0.13, 0.055, t.badge);
      }
      if (back) { g.fillStyle = shade(t.color, -0.15); g.beginPath(); g.ellipse(W / 2, 0, 0.62, 0.55, 0, 0, Math.PI); g.fill();
        line(g, [[W / 2, 0], [W / 2, 0.5]], shade(t.color, -0.35), 0.025); }
      ribs(g, 0, H - 0.2, W, 0.2, shade(t.color, -0.12));
    } else if (S === 'tee' || S === 'dress') {
      if (front || back) {
        g.strokeStyle = shade(t.trim || t.color, -0.2); g.lineWidth = 0.09;
        g.beginPath(); g.ellipse(W / 2, 0, 0.42, front ? 0.24 : 0.12, 0, 0, Math.PI); g.stroke();
        if (S === 'dress' && front) { // peter-pan collar + buttons + waist seam
          for (const sx of [-1, 1]) { g.fillStyle = '#fbfaf5'; g.beginPath(); g.ellipse(W / 2 + sx * 0.25, 0.12, 0.27, 0.16, sx * 0.3, 0, Math.PI * 2); g.fill(); }
          for (const y of [0.45, 0.7]) dot(g, W / 2, y, 0.05, '#fbfaf5');
        }
        if (front && t.graphic) graphic(g, W / 2, 0.95, t.graphic, t.trim || '#fff');
      }
      if (S === 'dress') { line(g, [[0, 1.3], [W, 1.3]], shade(t.color, -0.3), 0.04); for (let x = 0.1; x < W; x += 0.22) line(g, [[x, 1.32], [x - 0.04, H]], 'rgba(0,0,0,0.1)', 0.03); }
      else belt(g, W, H - 0.17, P.belt || shade(P.color, -0.4), '#c9c9cf', front);
    } else if (S === 'suit') {
      if (front) {
        g.fillStyle = '#efede7'; g.beginPath(); g.moveTo(W / 2 - 0.36, 0); g.lineTo(W / 2 + 0.36, 0); g.lineTo(W / 2, 0.95); g.closePath(); g.fill();
        g.fillStyle = t.tie || '#2a2d3a'; g.beginPath(); g.moveTo(W / 2 - 0.07, 0.06); g.lineTo(W / 2 + 0.07, 0.06); g.lineTo(W / 2 + 0.1, 0.7);
        g.lineTo(W / 2, 0.86); g.lineTo(W / 2 - 0.1, 0.7); g.closePath(); g.fill();
        for (const sx of [-1, 1]) { // notched lapels
          g.fillStyle = shade(t.color, -0.18); g.beginPath();
          g.moveTo(W / 2 + sx * 0.36, 0); g.lineTo(W / 2 + sx * 0.6, 0); g.lineTo(W / 2 + sx * 0.52, 0.28); g.lineTo(W / 2 + sx * 0.66, 0.36);
          g.lineTo(W / 2 + sx * 0.04, 1.0); g.closePath(); g.fill();
          line(g, [[W / 2 + sx * 0.6, 0], [W / 2 + sx * 0.52, 0.28], [W / 2 + sx * 0.66, 0.36], [W / 2 + sx * 0.04, 1.0]], shade(t.color, -0.45), 0.025);
          line(g, [[W / 2 + sx * 0.82, 1.42], [W / 2 + sx * 0.42, 1.42]], shade(t.color, -0.4), 0.04); // flap pockets
        }
        line(g, [[W / 2, 1.0], [W / 2, H]], shade(t.color, -0.4), 0.025);
        for (const y of [1.18, 1.5]) dot(g, W / 2 + 0.05, y, 0.055, shade(t.color, -0.55));
        g.fillStyle = t.square || '#c9a5c8'; g.beginPath(); g.moveTo(W * 0.73, 0.62); g.lineTo(W * 0.86, 0.62); g.lineTo(W * 0.8, 0.52); g.closePath(); g.fill();
        line(g, [[W * 0.7, 0.62], [W * 0.88, 0.62]], shade(t.color, -0.4), 0.03);
      }
      if (back) line(g, [[W / 2, 0.2], [W / 2, H]], shade(t.color, -0.3), 0.02);
      belt(g, W, H - 0.17, '#1b1b20', '#b8b8c0', front);
    } else if (S === 'cardigan') {
      if (front) {
        g.fillStyle = t.shirt || '#efe8da'; g.beginPath(); g.moveTo(W / 2 - 0.4, 0); g.lineTo(W / 2 + 0.4, 0); g.lineTo(W / 2, 0.85); g.closePath(); g.fill();
        line(g, [[W / 2 - 0.4, 0], [W / 2, 0.85], [W / 2 + 0.4, 0]], shade(t.color, -0.35), 0.06);
        line(g, [[W / 2, 0.85], [W / 2, H]], shade(t.color, -0.35), 0.03);
        for (let y = 0.95; y < H - 0.2; y += 0.24) dot(g, W / 2 + 0.06, y, 0.055, t.button || '#e8d7a8');
        for (const sx of [-1, 1]) rrect(g, W / 2 + sx * 0.6 - 0.22, 1.2, 0.44, 0.38, 0.05, shade(t.color, -0.08), shade(t.color, -0.35), 0.025);
      }
      ribs(g, 0, H - 0.2, W, 0.2, shade(t.color, -0.12));
    } else if (S === 'vest') { // hi-vis over a white shirt
      g.fillStyle = t.shirt || '#f4f4f0'; g.fillRect(0, 0, W, H);
      g.fillStyle = t.color;
      if (front) { g.fillRect(0, 0, W / 2 - 0.12, H); g.fillRect(W / 2 + 0.12, 0, W / 2 - 0.12, H); g.beginPath(); g.moveTo(W / 2 - 0.12, 0); g.lineTo(W / 2 - 0.34, 0); g.lineTo(W / 2 - 0.12, 0.5); g.fill(); }
      else g.fillRect(0, 0, W, H);
      for (const y of [0.95, 1.4]) { g.fillStyle = '#e8eef2'; g.fillRect(0, y, W, 0.16); g.fillStyle = 'rgba(255,255,255,0.6)'; g.fillRect(0, y + 0.03, W, 0.03); }
      if (front) for (const x of [W / 2 - 0.55, W / 2 + 0.55]) { g.fillStyle = '#e8eef2'; g.fillRect(x - 0.08, 0, 0.16, 0.95); }
      if (back) { g.fillStyle = '#e8eef2'; g.beginPath(); g.moveTo(0.3, 0); g.lineTo(W / 2, 0.85); g.lineTo(W - 0.3, 0); g.lineTo(W - 0.5, 0); g.lineTo(W / 2, 0.6); g.lineTo(0.5, 0); g.fill(); }
      belt(g, W, H - 0.17, '#22252e', '#c9c9cf', front);
    } else if (S === 'track') {
      if (front) {
        line(g, [[W / 2, 0], [W / 2, H]], shade(t.color, -0.4), 0.04);
        stitch(g, [[W / 2 - 0.06, 0], [W / 2 - 0.06, H]], shade(t.color, 0.35)); stitch(g, [[W / 2 + 0.06, 0], [W / 2 + 0.06, H]], shade(t.color, 0.35));
        rrect(g, W / 2 - 0.05, 0.2, 0.1, 0.22, 0.03, '#d8dde3');
        g.fillStyle = shade(t.color, -0.2); g.fillRect(W / 2 - 0.45, 0, 0.9, 0.14);
      }
      if (f === 3 || f === 4) for (const dx of [-0.1, 0.1]) line(g, [[W / 2 + dx, 0], [W / 2 + dx, H]], t.trim || '#fff', 0.07);
      ribs(g, 0, H - 0.18, W, 0.18, shade(t.color, -0.15));
    } else if (S === 'zip_jacket') { // Niko: black zip jacket, open over a white tee, orange side stripes
      if (front) {
        g.fillStyle = t.tee || '#f4f4f2'; g.beginPath(); g.moveTo(W / 2 - 0.42, 0); g.lineTo(W / 2 + 0.42, 0); g.lineTo(W / 2 + 0.2, H); g.lineTo(W / 2 - 0.2, H); g.closePath(); g.fill();
        for (let k = 0; k < 30; k++) { g.fillStyle = 'rgba(0,0,0,0.03)'; g.fillRect(W / 2 - 0.3 + r() * 0.6, r() * H, 0.03, 0.03); }
        g.strokeStyle = 'rgba(0,0,0,0.12)'; g.lineWidth = 0.05; g.beginPath(); g.ellipse(W / 2, 0, 0.3, 0.16, 0, 0, Math.PI); g.stroke(); // tee neckline
        for (const sx of [-1, 1]) { // jacket edges with zipper teeth
          const x0 = W / 2 + sx * 0.42, x1 = W / 2 + sx * 0.2;
          line(g, [[x0, 0], [x1, H]], shade(t.color, 0.25), 0.05);
          for (let y = 0.05; y < H - 0.2; y += 0.07) { const x = x0 + (x1 - x0) * (y / H); line(g, [[x, y], [x - sx * 0.05, y]], '#9a9ca4', 0.02); }
          rrect(g, W / 2 + sx * 0.74 - 0.2, 1.05, 0.4, 0.06, 0.02, shade(t.color, 0.15)); // slash pocket zip
        }
        rrect(g, W / 2 + 0.5, 0.42, 0.06, 0.2, 0.02, '#c8cad0'); // zip pull
      }
      if (f === 3 || f === 4) for (const dx of [-0.12, 0.12]) line(g, [[W / 2 + dx, 0], [W / 2 + dx, H]], t.stripe || '#f08a1e', 0.08);
      ribs(g, 0, H - 0.2, W, 0.2, shade(t.color, 0.08));
    } else if (S === 'hoodie_zip') { // Ren: navy zip hoodie, teal piping, drawstrings, slash pockets
      if (front) {
        line(g, [[W / 2, 0.15], [W / 2, H]], shade(t.color, -0.45), 0.05);
        for (let y = 0.2; y < H - 0.2; y += 0.07) line(g, [[W / 2 - 0.04, y], [W / 2 + 0.04, y]], '#7f8796', 0.018);
        line(g, [[W / 2 - 0.08, 0.15], [W / 2 - 0.08, H]], t.piping || '#2fd6c4', 0.025); line(g, [[W / 2 + 0.08, 0.15], [W / 2 + 0.08, H]], t.piping || '#2fd6c4', 0.025);
        for (const sx of [-1, 1]) { line(g, [[W / 2 + sx * 0.5, 1.0], [W / 2 + sx * 0.78, 1.6]], shade(t.color, -0.4), 0.04); stitch(g, [[W / 2 + sx * 0.46, 1.02], [W / 2 + sx * 0.74, 1.62]], shade(t.color, 0.3)); }
        rrect(g, W / 2 - 0.05, 0.22, 0.1, 0.2, 0.03, '#c6ccd6');
      }
      if (back) line(g, [[W / 2, 0], [W / 2, 0.4]], shade(t.color, -0.35), 0.025);
      if (f === 3 || f === 4) line(g, [[W / 2, 0], [W / 2, H]], t.piping || '#2fd6c4', 0.03);
      ribs(g, 0, H - 0.2, W, 0.2, shade(t.color, -0.12));
    } else if (S === 'armor_coat') { // Halo: white armoured coat, gold piping and panel lines
      const tr = t.trim || '#e8b443';
      if (front) {
        line(g, [[W / 2, 0.95], [W / 2, H]], tr, 0.06);
        for (const sx of [-1, 1]) { line(g, [[W / 2 + sx * 0.9, 0.25], [W / 2 + sx * 0.25, 1.0], [W / 2 + sx * 0.12, H]], tr, 0.05);
          line(g, [[W / 2 + sx * 0.92, 1.25], [W / 2 + sx * 0.45, 1.25]], shade(t.color, -0.25), 0.03); }
      }
      if (back) { line(g, [[W / 2, 0.2], [W / 2, H]], shade(t.color, -0.2), 0.03); line(g, [[0.15, 0.35], [W - 0.15, 0.35]], tr, 0.05); }
      if (f === 3 || f === 4) line(g, [[W / 2, 0], [W / 2, H]], tr, 0.05);
      g.fillStyle = 'rgba(255,255,255,0.18)'; g.beginPath(); g.ellipse(W * 0.3, 0.45, 0.3, 0.1, -0.4, 0, Math.PI * 2); g.fill(); // sheen
    } else if (S === 'coat') {
      if (front) {
        g.fillStyle = shade(t.color, -0.2); g.beginPath(); g.moveTo(W / 2 - 0.5, 0); g.lineTo(W / 2 + 0.5, 0); g.lineTo(W / 2 + 0.2, 0.55); g.lineTo(W / 2 - 0.2, 0.55); g.fill();
        g.fillStyle = '#efe8da'; g.beginPath(); g.moveTo(W / 2 - 0.2, 0); g.lineTo(W / 2 + 0.2, 0); g.lineTo(W / 2, 0.35); g.fill();
        for (const sx of [-0.32, 0.32]) for (let y = 0.75; y < 1.7; y += 0.3) dot(g, W / 2 + sx, y, 0.06, shade(t.color, -0.5));
        line(g, [[W / 2 + 0.15, 0.55], [W / 2 + 0.15, H]], shade(t.color, -0.35), 0.03);
        for (const sx of [-1, 1]) line(g, [[W / 2 + sx * 0.85, 1.45], [W / 2 + sx * 0.5, 1.45]], shade(t.color, -0.4), 0.04);
      }
      g.fillStyle = shade(t.color, -0.3); g.fillRect(0, 1.75, W, 0.14); // coat belt
      if (front) rrect(g, W / 2 - 0.12, 1.73, 0.24, 0.18, 0.03, null, '#cfa75a', 0.04);
    } else if (S === 'hero') { // Max: shiny gold suit with panel lines and a big belt
      const dk = shade(t.color, -0.45);
      if (front) {
        line(g, [[0.05, 0.15], [W / 2, 0.55], [W - 0.05, 0.15]], dk, 0.04);
        line(g, [[W / 2 - 0.7, 1.0], [W / 2 - 0.5, 1.6]], dk, 0.03); line(g, [[W / 2 + 0.7, 1.0], [W / 2 + 0.5, 1.6]], dk, 0.03);
        g.fillStyle = shade(t.color, 0.35); g.beginPath(); g.ellipse(W * 0.3, 0.35, 0.35, 0.12, -0.4, 0, Math.PI * 2); g.globalAlpha = 0.35; g.fill(); g.globalAlpha = 1;
      }
      if (f === 3 || f === 4) line(g, [[W / 2, 0], [W / 2, H]], dk, 0.04);
      if (back) { line(g, [[0.1, 0.1], [W / 2, 0.7], [W - 0.1, 0.1]], dk, 0.035); }
      belt(g, W, H - 0.22, t.trim || '#fff4c8', '#ffe066', front);
      if (front) { rrect(g, W / 2 - 0.22, H - 0.27, 0.44, 0.3, 0.06, '#fff2a8', dk, 0.03); star5(g, W / 2, H - 0.12, 0.1, 0.045, '#e0a81e'); }
    }
    if (S !== 'hero') edgeShade(g, W, H);
    vshade(g, W, H, 0.03, 0.12);
  };
}

function graphic(g, x, y, kind, col) {
  if (kind === 'star') star5(g, x, y, 0.3, 0.13, col);
  else if (kind === 'circle') { dot(g, x, y, 0.28, col); dot(g, x, y, 0.15, 'rgba(0,0,0,0.15)'); }
  else if (kind === 'stripes') for (let k = -1; k <= 1; k++) { g.fillStyle = col; g.fillRect(0, y + k * 0.18 - 0.05, 2, 0.08); }
  else if (kind === 'bolt') { g.fillStyle = col; g.beginPath(); g.moveTo(x + 0.08, y - 0.32); g.lineTo(x - 0.16, y + 0.04); g.lineTo(x, y + 0.04); g.lineTo(x - 0.08, y + 0.32); g.lineTo(x + 0.18, y - 0.06); g.lineTo(x + 0.02, y - 0.06); g.closePath(); g.fill(); }
  else if (kind === 'heart') { g.fillStyle = col; g.beginPath(); g.moveTo(x, y + 0.25); g.bezierCurveTo(x - 0.45, y - 0.05, x - 0.15, y - 0.35, x, y - 0.12); g.bezierCurveTo(x + 0.15, y - 0.35, x + 0.45, y - 0.05, x, y + 0.25); g.fill(); }
}

export function paintArm(wear, side) {
  const t = wear.top, skin = wear.skin;
  return (g, f, W, H, r) => {
    const S = t.style;
    const sleeve = S === 'tank' ? 0 : S === 'tee' || S === 'dress' ? 0.62 : S === 'vest' ? H : H;
    const col = S === 'vest' ? (t.shirt || '#f4f4f0') : t.sleeve || t.color;
    fabric(g, W, H, col, r, S === 'hero' ? 0.02 : 0.06);
    if (t.pattern === 'pinstripe' && f !== 2) pinstripe(g, W, H, shade(t.color, 0.5));
    if (t.pattern === 'herringbone') herringbone(g, W, H, shade(t.color, -0.5));
    if (f === 2) return;
    const outer = (side === 'L' && f === 3) || (side === 'R' && f === 4);
    if (sleeve < H) { // short sleeve: skin below
      g.fillStyle = skin; g.fillRect(0, sleeve, W, H - sleeve);
      if (sleeve > 0) { g.fillStyle = shade(t.trim || t.color, -0.15); g.fillRect(0, sleeve - 0.1, W, 0.1); }
      g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(0, sleeve, W, 0.05);
      return;
    }
    if (outer && S !== 'track') stitch(g, [[W / 2, 0.05], [W / 2, H - 0.25]], shade(col, -0.3));
    if (S === 'track' && outer) for (const dx of [-0.1, 0.1]) line(g, [[W / 2 + dx, 0], [W / 2 + dx, H]], t.trim || '#fff', 0.07);
    if (S === 'zip_jacket' && outer) for (const dx of [-0.12, 0.12]) line(g, [[W / 2 + dx, 0], [W / 2 + dx, H]], t.stripe || '#f08a1e', 0.09);
    if (S === 'hoodie_zip' && outer) line(g, [[W / 2, 0], [W / 2, H]], t.piping || '#2fd6c4', 0.03);
    if (S === 'armor_coat') { g.fillStyle = t.trim || '#e8b443'; g.fillRect(0, H - 0.32, W, 0.08); if (outer) line(g, [[W / 2, 0], [W / 2, H]], t.trim || '#e8b443', 0.04); }
    for (const k of [0.75, 0.86]) line(g, [[0.2, k + (f % 2) * 0.03], [W - 0.25, k - 0.05]], 'rgba(0,0,0,0.08)', 0.03); // elbow creases
    if (S === 'hoodie' || S === 'cardigan' || S === 'track' || S === 'zip_jacket' || S === 'hoodie_zip') ribs(g, 0, H - 0.2, W, 0.2, shade(col, -0.12));
    else if (S === 'suit') { g.fillStyle = '#efede7'; g.fillRect(0, H - 0.1, W, 0.1); for (const x of [0.3, 0.5]) if (f === 0 || outer) dot(g, x, H - 0.22, 0.04, shade(col, -0.5)); }
    else if (S === 'hero') { g.fillStyle = t.trim || '#fff4c8'; g.fillRect(0, 0.15, W, 0.1); line(g, [[W / 2, 0], [W / 2, H]], shade(col, -0.45), 0.03); }
    else if (S === 'coat') { g.fillStyle = shade(col, -0.25); g.fillRect(0, H - 0.22, W, 0.22); }
    if (S === 'cardigan' && f === 1) rrect(g, W / 2 - 0.22, 0.65, 0.44, 0.36, 0.15, shade(col, -0.25)); // elbow patch
    if (S !== 'hero') edgeShade(g, W, H, 0.1);
    vshade(g, W, H, 0.04, 0.1);
  };
}

export function paintLeg(wear, side) {
  const P = wear.pants, t = wear.top;
  return (g, f, W, H, r) => {
    const S = P.style || 'jeans';
    fabric(g, W, H, P.color, r, S === 'hero' ? 0.02 : S === 'jeans' ? 0.1 : 0.06);
    if (S === 'jeans') for (let k = 0; k < 40; k++) line(g, [[r() * W, 0], [r() * W, H]], 'rgba(255,255,255,0.025)', 0.02);
    if (P.pattern === 'pinstripe' || t.pattern === 'pinstripe') pinstripe(g, W, H, shade(P.color, 0.5));
    if (f === 2 || f === 5) return;
    const outer = (side === 'L' && f === 3) || (side === 'R' && f === 4);
    if (S === 'jeans') {
      if (outer) stitch(g, [[W / 2, 0], [W / 2, H - 0.15]], '#d9a055');
      if (f === 0) { g.strokeStyle = '#d9a055'; g.lineWidth = 0.02; g.setLineDash([0.05, 0.04]); g.beginPath();
        g.arc(side === 'L' ? W : 0, 0, 0.42, side === 'L' ? Math.PI / 2 : 0, side === 'L' ? Math.PI : Math.PI / 2); g.stroke(); g.setLineDash([]); }
      if (f === 1) rrect(g, 0.25, 0.2, 0.5, 0.45, 0.06, null, '#d9a055', 0.02);
      g.fillStyle = shade(P.color, -0.15); g.fillRect(0, H - 0.14, W, 0.14);
    } else if (S === 'baggy' || S === 'cargo') { // loose denim / cargo: stacked folds at the ankle, side pockets on cargo
      if (S === 'baggy') for (let k = 0; k < 24; k++) line(g, [[r() * W, 0], [r() * W, H]], 'rgba(255,255,255,0.012)', 0.02);
      if (outer) stitch(g, [[W / 2, 0], [W / 2, H - 0.15]], S === 'baggy' ? '#b98a4a' : shade(P.color, 0.3));
      for (const y of [H - 0.42, H - 0.3, H - 0.2]) line(g, [[0.05, y + r() * 0.04], [W * 0.5, y + 0.05], [W - 0.05, y - 0.02]], 'rgba(0,0,0,0.18)', 0.035);
      if (S === 'cargo' && outer) { rrect(g, W / 2 - 0.3, 0.55, 0.6, 0.5, 0.05, shade(P.color, -0.06), shade(P.color, -0.4), 0.025);
        rrect(g, W / 2 - 0.32, 0.5, 0.64, 0.14, 0.03, shade(P.color, -0.12), shade(P.color, -0.4), 0.02); }
      if (S === 'baggy' && f === 0) { g.strokeStyle = '#b98a4a'; g.lineWidth = 0.02; g.setLineDash([0.05, 0.04]); g.beginPath();
        g.arc(side === 'L' ? W : 0, 0, 0.42, side === 'L' ? Math.PI / 2 : 0, side === 'L' ? Math.PI : Math.PI / 2); g.stroke(); g.setLineDash([]); }
    } else if (S === 'slacks') {
      if (f === 0) line(g, [[W / 2, 0.05], [W / 2, H]], shade(P.color, 0.18), 0.03); // crease
      if (outer) line(g, [[W / 2, 0], [W / 2, H]], shade(P.color, -0.3), 0.02);
    } else if (S === 'track' || S === 'hero') {
      if (outer) for (const dx of [-0.1, 0.1]) line(g, [[W / 2 + dx, 0], [W / 2 + dx, H]], P.trim || '#fff', 0.07);
      if (S === 'hero' && f === 0) rrect(g, 0.2, 0.75, 0.6, 0.35, 0.1, null, shade(P.color, -0.45), 0.03);
      if (S === 'track') ribs(g, 0, H - 0.15, W, 0.15, shade(P.color, -0.15));
    } else if (S === 'skirt') {
      g.fillStyle = P.skirt || t.color; g.fillRect(0, 0, W, 0.55);
      for (let x = 0.08; x < W; x += 0.2) line(g, [[x, 0], [x, 0.55]], 'rgba(0,0,0,0.12)', 0.03);
      line(g, [[0, 0.55], [W, 0.55]], shade(P.skirt || t.color, -0.3), 0.03);
    }
    if (t.style === 'coat') { g.fillStyle = t.color; g.fillRect(0, 0, W, 0.55); line(g, [[0, 0.55], [W, 0.55]], shade(t.color, -0.4), 0.04); }
    if (S !== 'hero') edgeShade(g, W, H, 0.12);
    vshade(g, W, H, 0.0, 0.14);
  };
}

export function paintShoe(wear) {
  const s = wear.shoes;
  return (g, f, W, H, r) => {
    fabric(g, W, H, s.color, r, 0.04);
    if (f === 2) { // laces on top
      rrect(g, W * 0.2, H * 0.12, W * 0.6, H * 0.55, 0.06, shade(s.color, -0.1));
      for (let y = H * 0.18; y < H * 0.62; y += 0.13) line(g, [[W * 0.28, y], [W * 0.72, y + 0.05]], s.lace || '#ffffff', 0.04);
      rrect(g, W * 0.15, H * 0.72, W * 0.7, H * 0.25, 0.1, s.toe || shade(s.color, 0.2));
      return;
    }
    if (f === 5) { g.fillStyle = shade(s.sole || '#ffffff', -0.3); g.fillRect(0, 0, W, H); return; }
    g.fillStyle = s.sole || '#ffffff'; g.fillRect(0, H * 0.62, W, H * 0.38);
    line(g, [[0, H * 0.62], [W, H * 0.62]], 'rgba(0,0,0,0.25)', 0.03);
    if (f === 0) rrect(g, W * 0.15, H * 0.1, W * 0.7, H * 0.45, 0.08, s.toe || shade(s.color, 0.2));
    if (f === 3 || f === 4) { g.fillStyle = s.stripe || shade(s.color, -0.3); g.beginPath(); g.moveTo(W * 0.3, H * 0.55); g.lineTo(W * 0.55, H * 0.05); g.lineTo(W * 0.68, H * 0.05); g.lineTo(W * 0.45, H * 0.55); g.fill(); }
  };
}
