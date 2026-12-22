// A bright, busy Roblox daytime city built in code (no assets): street grid, brick sidewalks, lawns, shops with striped
// awnings, houses with coloured gable roofs, a park, block trees, parked cars, lamps, and a ring of office towers.
// Used by the droste zoom loop (web/droste.js). Also builds the big yellow hydrant whose top opening is the portal.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng } from './clothes.js';

const ROAD_W = 12, PITCH = 50;            // road width, grid pitch (road centre to road centre)
const span = (c0, sg) => Array.from({ length: 11 }, (_, i) => c0 + sg * (i - 5) * PITCH);
export const XROADS = span(-8.5, 1);      // N-S road centres (the hydrant stands on the sidewalk east of x = -8.5)
export const ZROADS = span(22, -1);       // E-W road centres, north (-z) is up the screen

/** Collects coloured geometry, merges per material at the end (a few dozen draw calls for the whole city). */
class Kit {
  constructor() { this.parts = new Map(); this.mats = new Map(); }
  mat(key, make) { if (!this.mats.has(key)) this.mats.set(key, make()); return this.mats.get(key); }
  color(c, o = {}) {
    const key = c + JSON.stringify(o);
    return this.mat(key, () => new THREE.MeshStandardMaterial({ color: c, roughness: o.rough ?? 0.72, metalness: o.metal ?? 0,
      map: o.map || null, emissive: o.emissive || '#000000', emissiveIntensity: o.ei ?? 0 }));
  }
  add(geo, m, pos = [0, 0, 0], rot = [0, 0, 0], scale) {
    const g = geo.clone();
    const M = new THREE.Matrix4().compose(new THREE.Vector3(...pos), new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)),
      new THREE.Vector3(...(scale || [1, 1, 1])));
    g.applyMatrix4(M);
    const ng = g.index ? g.toNonIndexed() : g;
    if (!ng.attributes.uv) ng.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(ng.attributes.position.count * 2), 2));
    for (const k of Object.keys(ng.attributes)) if (!['position', 'normal', 'uv'].includes(k)) ng.deleteAttribute(k);
    if (!this.parts.has(m)) this.parts.set(m, []);
    this.parts.get(m).push(ng);
  }
  box(c, x0, y0, z0, x1, y1, z1, o) { // axis-aligned box from min/max corners
    this.add(BOX, typeof c === 'string' ? this.color(c, o) : c, [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [0, 0, 0], [x1 - x0, y1 - y0, z1 - z0]);
  }
  build(name) {
    const g = new THREE.Group(); g.name = name;
    for (const [m, gs] of this.parts) {
      const mesh = new THREE.Mesh(mergeGeometries(gs), m); mesh.castShadow = mesh.receiveShadow = true; g.add(mesh);
    }
    return g;
  }
}
const BOX = new THREE.BoxGeometry(1, 1, 1);

function canvasTex(w, h, draw, rep) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8; if (rep) t.repeat.set(...rep); return t;
}
// world-space UVs on the top faces of flat ground pieces (so tiles line up across merged pieces)
function planarUV(geo, s) {
  const p = geo.attributes.position, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { uv[i * 2] = p.getX(i) / s; uv[i * 2 + 1] = p.getZ(i) / s; }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return geo;
}

export function buildCity(seed = 7) {
  const R = rng(seed), pick = (a) => a[Math.floor(R() * a.length)], K = new Kit(), G = new Kit();
  // ---- materials with texture: grass speckle, brick pavers, asphalt
  const grassTex = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#5fb043'; g.fillRect(0, 0, w, h); const r = rng(3);
    for (let i = 0; i < 900; i++) { const v = r(); g.fillStyle = v < 0.5 ? 'rgba(80,150,50,0.55)' : v < 0.85 ? 'rgba(120,196,84,0.5)' : 'rgba(170,110,70,0.35)';
      g.fillRect(r() * w, r() * h, 2 + r() * 3, 2 + r() * 3); }
  });
  const brickTex = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#77726a'; g.fillRect(0, 0, w, h); const r = rng(5), bh = 32, bw = 64;
    for (let y = 0; y < h; y += bh) for (let x = -bw; x < w; x += bw) {
      const off = (y / bh) % 2 ? bw / 2 : 0, v = 146 + r() * 20;
      g.fillStyle = `rgb(${v},${v - 4},${v - 10})`; g.fillRect(x + off + 2, y + 2, bw - 4, bh - 4);
    }
  });
  const roadTex = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#4a4c53'; g.fillRect(0, 0, w, h); const r = rng(9);
    for (let i = 0; i < 1400; i++) { const v = 62 + r() * 22; g.fillStyle = `rgba(${v},${v},${v + 4},0.5)`; g.fillRect(r() * w, r() * h, 2, 2); }
  });
  const mGrass = new THREE.MeshStandardMaterial({ color: '#ffffff', map: grassTex, roughness: 0.95 });
  const mBrick = new THREE.MeshStandardMaterial({ color: '#ffffff', map: brickTex, roughness: 0.85 });
  const mRoad = new THREE.MeshStandardMaterial({ color: '#ffffff', map: roadTex, roughness: 0.9 });
  const flat = (m, x0, y, z0, x1, z1, s, th = 0.2) => { // ground slab with world UVs
    const g = planarUV(new THREE.BoxGeometry(x1 - x0, th, z1 - z0).translate((x0 + x1) / 2, y - th / 2, (z0 + z1) / 2), s);
    if (!G.parts.has(m)) G.parts.set(m, []); G.parts.get(m).push(g.toNonIndexed());
  };
  // ---- ground: grass everywhere, roads, sidewalks
  flat(mGrass, -900, 0, -900, 900, 900, 7, 0.4);
  const XR = XROADS, ZR = ZROADS, half = ROAD_W / 2, SW = 3.5;
  const xLo = XR[0] - 30, xHi = XR[XR.length - 1] + 30, zLo = ZR[ZR.length - 1] - 30, zHi = ZR[0] + 30;
  for (const x of XR) { flat(mRoad, x - half, 0.06, zLo, x + half, zHi, 9, 0.1); }
  for (const z of ZR) { flat(mRoad, xLo, 0.07, z - half, xHi, z + half, 9, 0.1); }
  // sidewalks (brick) along every road, raised curb
  // (cut at the crossings: E-W walks run corner to corner, N-S walks fill in between them)
  const xs = [xLo - half, ...XR, xHi + half], zs = [zHi + half, ...ZR, zLo - half];
  for (let i = 0; i + 1 < xs.length; i++) for (const z of ZR) for (const s of [-1, 1])
    flat(mBrick, xs[i] + half, 0.3, s < 0 ? z - half - SW : z + half, xs[i + 1] - half, s < 0 ? z - half : z + half + SW, 5, 0.3);
  for (let j = 0; j + 1 < zs.length; j++) for (const x of XR) for (const s of [-1, 1])
    flat(mBrick, s < 0 ? x - half - SW : x + half, 0.3, zs[j + 1] + half + SW, s < 0 ? x - half : x + half + SW, zs[j] - half - SW, 5, 0.3);
  // lane dashes + crosswalks
  for (const x of XR) for (let z = zLo; z < zHi; z += 9) { if (ZR.some((zz) => Math.abs(z + 2 - zz) < half + 2)) continue; K.box('#f4f2ea', x - 0.25, 0.06, z, x + 0.25, 0.1, z + 4.5); }
  for (const z of ZR) for (let x = xLo; x < xHi; x += 9) { if (XR.some((xx) => Math.abs(x + 2 - xx) < half + 2)) continue; K.box('#f4f2ea', x, 0.07, z - 0.25, x + 4.5, 0.11, z + 0.25); }
  for (const x of XR) for (const z of ZR) for (let i = -4; i <= 4; i++) {
    K.box('#f4f2ea', x + i * 1.3 - 0.4, 0.07, z + half + 0.6, x + i * 1.3 + 0.4, 0.12, z + half + 3.4);
    K.box('#f4f2ea', x - half - 3.4, 0.07, z + i * 1.3 - 0.4, x - half - 0.6, 0.12, z + i * 1.3 + 0.4);
  }

  // ---- props
  const TREE_G = ['#3f9a35', '#4caf3c', '#58b947', '#3a8f3a'];
  const tree = (x, z, s = 1, round = R() < 0.5) => {
    K.box('#7a5332', x - 0.45 * s, 0, z - 0.45 * s, x + 0.45 * s, 3.2 * s, z + 0.45 * s);
    const c = pick(TREE_G);
    if (round) K.add(new THREE.IcosahedronGeometry(2.6 * s, 1), K.color(c, { rough: 0.9 }), [x, 4.6 * s, z]);
    else { K.box(c, x - 2.4 * s, 2.8 * s, z - 2.4 * s, x + 2.4 * s, 5.6 * s, z + 2.4 * s, { rough: 0.9 }); K.box(c, x - 1.5 * s, 5.6 * s, z - 1.5 * s, x + 1.5 * s, 7 * s, z + 1.5 * s, { rough: 0.9 }); }
  };
  const lamp = (x, z) => { K.box('#2d3038', x - 0.18, 0, z - 0.18, x + 0.18, 7, z + 0.18); K.box('#2d3038', x - 0.2, 6.8, z - 0.2, x + 1.4, 7.1, z + 0.2); K.box('#fff1c2', x + 0.7, 6.55, z - 0.3, x + 1.5, 6.8, z + 0.3, { emissive: '#ffe9a8', ei: 0.4 }); };
  const CAR = ['#e2402e', '#2f6fd6', '#f2c230', '#f4f4f2', '#2b2f38', '#38b36a', '#ff8a1e'];
  const car = (x, z, alongZ) => {
    const c = pick(CAR), [w, l] = alongZ ? [2.4, 4.8] : [4.8, 2.4];
    K.box(c, x - w / 2, 0.45, z - l / 2, x + w / 2, 1.55, z + l / 2, { rough: 0.45 });
    const [cw, cl] = alongZ ? [2.0, 2.6] : [2.6, 2.0];
    K.box('#2a3442', x - cw / 2, 1.55, z - cl / 2, x + cw / 2, 2.4, z + cl / 2, { rough: 0.3 });
    K.box(c, x - cw / 2 + 0.05, 2.4, z - cl / 2 + 0.05, x + cw / 2 - 0.05, 2.55, z + cl / 2 - 0.05, { rough: 0.45 });
    for (const a of [-1, 1]) for (const b of [-1, 1]) {
      const [wx, wz] = alongZ ? [x + a * (w / 2), z + b * 1.5] : [x + b * 1.5, z + a * (l / 2)];
      K.box('#1b1c22', wx - (alongZ ? 0.15 : 0.5), 0.05, wz - (alongZ ? 0.5 : 0.15), wx + (alongZ ? 0.15 : 0.5), 0.95, wz + (alongZ ? 0.5 : 0.15));
    }
  };

  // ---- buildings
  const AWN = [['#e2402e', '#ffffff'], ['#2f6fd6', '#ffffff'], ['#38b36a', '#ffffff'], ['#f2c230', '#ffffff'], ['#8b5cf6', '#ffffff'], ['#ff8a1e', '#ffffff'], ['#e2402e', '#f2c230']];
  const FRONT = ['#e2402e', '#2f6fd6', '#38b36a', '#f2c230', '#ff8a1e', '#8b5cf6', '#22a8c8', '#e85aa0'];
  // shop: footprint [x0,x1]x[z0,z1], facing one of 'n','s','e','w' (towards the street)
  const shop = (x0, z0, x1, z1, face) => {
    const h = 6 + R() * 3, [a, b] = pick(AWN), front = pick(FRONT);
    K.box('#e6e2da', x0, 0.3, z0, x1, h, z1);                                // walls
    K.box('#eeebe4', x0 - 0.3, h, z0 - 0.3, x1 + 0.3, h + 0.7, z1 + 0.3);     // parapet
    K.box('#d6d2ca', x0 + 0.6, h + 0.2, z0 + 0.6, x1 - 0.6, h + 0.75, z1 - 0.6); // roof
    { // rooftop clutter: AC units, a vent, sometimes a coloured roof patch or a water tank
      const rx = (x0 + x1) / 2, rz = (z0 + z1) / 2, wx = (x1 - x0) / 2 - 2, wz = (z1 - z0) / 2 - 2;
      if (R() < 0.45) K.box(pick(['#c8352b', '#2f5fae', '#3a8a4a', '#9a9fa8']), x0 + 0.8, h + 0.74, z0 + 0.8, x1 - 0.8, h + 0.8, z1 - 0.8);
      for (let n = 1 + Math.floor(R() * 3); n > 0; n--) { const ax = rx + (R() - 0.5) * 2 * wx, az = rz + (R() - 0.5) * 2 * wz;
        K.box('#b8bcc4', ax - 1.1, h + 0.7, az - 0.9, ax + 1.1, h + 2.1, az + 0.9); K.box('#7d838c', ax - 0.6, h + 2.1, az - 0.5, ax + 0.6, h + 2.25, az + 0.5); }
      if (R() < 0.25) K.add(new THREE.CylinderGeometry(1.4, 1.4, 2.6, 16), K.color('#8a6a4a'), [rx + wx * 0.5, h + 2.4, rz - wz * 0.4]);
    }
    // facade band, window and the striped awning
    const n = 8, D = 2.2;
    if (face === 'n' || face === 's') {
      const zf = face === 'n' ? z0 : z1, sg = face === 'n' ? -1 : 1;
      K.box(front, x0, h - 2.2, zf + sg * 0.05 - (sg < 0 ? 0.3 : 0), x1, h - 0.4, zf + sg * 0.3 + (sg < 0 ? 0 : 0));
      K.box('#9fd4ff', x0 + 1, 1.2, Math.min(zf, zf + sg * 0.15), x1 - 1, 3.8, Math.max(zf, zf + sg * 0.15), { rough: 0.15 });
      const w = (x1 - x0) / n;
      for (let i = 0; i < n; i++) K.add(BOX, K.color(i % 2 ? b : a), [x0 + (i + 0.5) * w, 4.6, zf + sg * D / 2], [sg * -0.42, 0, 0], [w, 0.25, D + 0.4]);
    } else {
      const xf = face === 'w' ? x0 : x1, sg = face === 'w' ? -1 : 1;
      K.box(front, Math.min(xf, xf + sg * 0.3), h - 2.2, z0, Math.max(xf, xf + sg * 0.3), h - 0.4, z1);
      K.box('#9fd4ff', Math.min(xf, xf + sg * 0.15), 1.2, z0 + 1, Math.max(xf, xf + sg * 0.15), 3.8, z1 - 1, { rough: 0.15 });
      const w = (z1 - z0) / n;
      for (let i = 0; i < n; i++) K.add(BOX, K.color(i % 2 ? b : a), [xf + sg * D / 2, 4.6, z0 + (i + 0.5) * w], [0, 0, sg * 0.42], [D + 0.4, 0.25, w]);
    }
  };
  const ROOF = ['#c8352b', '#2f5fae', '#3a8a4a', '#6b4426', '#2b2f38', '#d2632a'];
  const WALL = ['#f4f2ee', '#f2e6cf', '#dfe9f2', '#f6dede', '#e8f0dc', '#fff3c8'];
  const house = (cx, cz, w, d, ridgeX) => {
    const h = 5 + R() * 1.5, roof = pick(ROOF), wall = pick(WALL), x0 = cx - w / 2, x1 = cx + w / 2, z0 = cz - d / 2, z1 = cz + d / 2;
    K.box(wall, x0, 0, z0, x1, h, z1);
    const span = ridgeX ? d : w, len = ridgeX ? w : d, rise = span * 0.38, slope = Math.atan2(rise, span / 2), sl = Math.hypot(rise, span / 2) + 0.5;
    for (const s of [-1, 1]) {
      if (ridgeX) K.add(BOX, K.color(roof), [cx, h + rise / 2, cz + s * span / 4], [s * slope, 0, 0], [len + 1, 0.45, sl]);
      else K.add(BOX, K.color(roof), [cx + s * span / 4, h + rise / 2, cz], [0, 0, -s * slope], [sl, 0.45, len + 1]);
    }
    // gable ends: stacked shrinking boxes
    for (let i = 0; i < 4; i++) {
      const f = 1 - (i + 0.5) / 4, yy = h + (i / 4) * rise;
      if (ridgeX) K.box(wall, x0 + 0.1, yy, cz - f * span / 2, x1 - 0.1, yy + rise / 4, cz + f * span / 2);
      else K.box(wall, cx - f * span / 2, yy, z0 + 0.1, cx + f * span / 2, yy + rise / 4, z1 - 0.1);
    }
    if (R() < 0.6) K.box('#9a5a3a', cx + w / 4 - 0.6, h, cz - 0.6, cx + w / 4 + 0.6, h + rise + 1.2, cz + 0.6); // chimney
    K.box('#5a3a26', cx - 0.8, 0, z1, cx + 0.8, 3, z1 + 0.12);   // door (south side)
    for (const s of [-1, 1]) K.box('#9fd4ff', cx + s * w / 4 - 0.8, 2, z1, cx + s * w / 4 + 0.8, 3.4, z1 + 0.12, { rough: 0.15 });
  };
  const TOWER = ['#e9ecf0', '#cfd6df', '#b9c4d2', '#f4f2ee', '#d9dee6', '#a9b6c8', '#c6cfdb'];
  const tower = (x0, z0, x1, z1, h) => {
    const c = pick(TOWER), glass = pick(['#6fa6d8', '#5a8fc8', '#7fb8e0', '#4f7fae', '#86c0d8']);
    K.box(c, x0, 0, z0, x1, h, z1);
    for (let y = 4; y < h - 2; y += 3.2) K.box(glass, x0 - 0.12, y, z0 - 0.12, x1 + 0.12, y + 1.6, z1 + 0.12, { rough: 0.2, metal: 0.1 });
    K.box(c, x0 - 0.3, h, z0 - 0.3, x1 + 0.3, h + 0.8, z1 + 0.3);
    if (R() < 0.5) { const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2; K.box('#c9ccd2', cx - 2, h + 0.8, cz - 2, cx + 2, h + 3, cz + 2); }
    if (R() < 0.3) { const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2; K.box('#9aa3ad', cx - 0.2, h + 3, cz - 0.2, cx + 0.2, h + 9, cz + 0.2); }
  };

  // ---- blocks: the lot inside each grid cell (between sidewalks)
  const IN = half + SW; // road centre -> lot edge
  for (let i = 0; i < XR.length - 1; i++) for (let j = 0; j < ZR.length - 1; j++) {
    let x0 = XR[i] + IN; const x1 = XR[i + 1] - IN, z1 = ZR[j] - IN, z0 = ZR[j + 1] + IN; // z0 < z1 (ZR runs north = -z)
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    const id = `${i - 5},${j - 5}`; // block index relative to the hydrant's block (0,0); +j is north (up the screen)
    if (id === '0,0') { // the hydrant's block: a wide brick walk along the road (hydrant + Blokko), then lawn, trees, a house
      flat(mBrick, x0 - 0.01, 0.3, z0, x0 + 4.5, z1, 5, 0.3); x0 += 4.5;
      house(cx + 4, z0 + 8, 12, 9, true); for (const [tx, tz] of [[x1 - 6, z1 - 6], [x1 - 5, z0 + 6]]) tree(tx, tz, 1.0);
      continue;
    }
    if (Math.abs(cx - 0) > 45 && cz < 20 || cz < -70 || cz > 70) { // the outskirts: office towers, taller further out
      const far = Math.max(Math.abs(cx) - 45, -70 - cz, cz - 70, 0);
      for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) {
        const w = (x1 - x0) / 2, d = (z1 - z0) / 2, px = x0 + a * w, pz = z0 + b * d;
        if (R() < 0.15) { tree(px + w / 2, pz + d / 2, 1.0); continue; }
        tower(px + 1.5, pz + 1.5, px + w - 1.5, pz + d - 1.5, 14 + R() * 22 + far * 0.3);
      }
      continue;
    }
    if (id === '-1,1') { for (const [a, b] of [[0, 0], [1, 0], [0, 1]]) { const w = (x1 - x0) / 2, d = (z1 - z0) / 2; tower(x0 + a * w + 1.5, z0 + b * d + 1.5, x0 + (a + 1) * w - 1.5, z0 + (b + 1) * d - 1.5, 18 + R() * 16); } shop(x1 - 14, z1 - 12, x1 - 1, z1 - 1, 's'); continue; }
    const type = { '-1,0': 'park', '1,0': 'shops', '0,1': 'shops', '-1,1': 'houses', '1,1': 'houses', '0,2': 'houses', '-1,2': 'shops', '1,2': 'park',
      '0,-1': 'shops', '-1,-1': 'houses', '1,-1': 'shops', '0,3': 'shops', '-1,3': 'houses', '1,3': 'houses' }[id] || pick(['houses', 'shops', 'houses']);
    if (type === 'shops') { // a row of shops facing the street on the south and north edges, parking in between
      const n = 2, w = (x1 - x0) / n;
      for (let a = 0; a < n; a++) { shop(x0 + a * w + 0.6, z1 - 10, x0 + (a + 1) * w - 0.6, z1 - 0.5, 's'); shop(x0 + a * w + 0.6, z0 + 0.5, x0 + (a + 1) * w - 0.6, z0 + 10, 'n'); }
      K.box('#55575e', x0 + 1, 0.02, z0 + 12.5, x1 - 1, 0.12, z1 - 12.5); // parking strip
      for (let a = 0; a < 4; a++) if (R() < 0.6) car(x0 + 4 + a * ((x1 - x0 - 8) / 3), cz, true);
    } else if (type === 'park') {
      K.box('#d8c9a8', cx - 1.5, 0.02, z0, cx + 1.5, 0.12, z1); K.box('#d8c9a8', x0, 0.02, cz - 1.5, x1, 0.12, cz + 1.5); // paths
      K.add(new THREE.CylinderGeometry(6, 6, 0.3, 32), K.color('#5ab4e6', { rough: 0.15 }), [cx, 0.15, cz]);           // pond
      K.add(new THREE.CylinderGeometry(6.8, 6.8, 0.5, 32), K.color('#c9c6c0'), [cx, 0.1, cz]);
      for (let a = 0; a < 14; a++) { const tx = x0 + 3 + R() * (x1 - x0 - 6), tz = z0 + 3 + R() * (z1 - z0 - 6); if (Math.abs(tx - cx) < 4 || Math.abs(tz - cz) < 4) continue; tree(tx, tz, 0.9 + R() * 0.4); }
      for (const s of [-1, 1]) K.box('#a0643a', cx + s * 9 - 1.5, 0, cz + 3, cx + s * 9 + 1.5, 0.9, cz + 3.8); // benches
    } else { // houses: 2 x 2 with lawns, trees, fences
      for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) {
        const hx = x0 + (a + 0.5) * (x1 - x0) / 2, hz = z0 + (b + 0.5) * (z1 - z0) / 2;
        house(hx + (R() - 0.5) * 1.5, hz + (R() - 0.5) * 1.5, 8 + R() * 2, 7 + R() * 1.5, R() < 0.5);
        if (R() < 0.6) tree(hx + (a ? 5.5 : -5.5), hz + (b ? -5 : 5), 0.6 + R() * 0.2);
      }
    }
  }
  // the hydrant's sidewalk: a grass strip between the curb walk and the lawn (like the reference) + a lamp or two
  for (const z of [-12, 9]) lamp(-1.6, z);
  // street trees and lamps along sidewalks
  for (const x of XR) for (let z = zLo + 10; z < zHi; z += 18) {
    if (ZR.some((zz) => Math.abs(z - zz) < half + SW + 2)) continue; if (Math.abs(x + 8.5) < 1 && Math.abs(z) < 20) continue;
    if (R() < 0.35) tree(x + half + SW - 1.5, z, 0.6); if (R() < 0.25) lamp(x - half - 1, z);
  }
  // parked cars along some curbs, a couple of cars in the lanes
  for (const x of XR) for (let z = zLo + 14; z < zHi; z += 11) {
    if (ZR.some((zz) => Math.abs(z - zz) < half + 6)) continue; if (Math.abs(x + 8.5) < 1 && Math.abs(z) < 20) continue;
    if (R() < 0.22) car(x + (R() < 0.5 ? -3 : 3), z, true);
  }
  for (const z of ZR) for (let x = xLo + 14; x < xHi; x += 11) {
    if (XR.some((xx) => Math.abs(x - xx) < half + 6)) continue;
    if (R() < 0.2) car(x, z + (R() < 0.5 ? -3 : 3), false);
  }
  const g = new THREE.Group(); g.name = 'loopcity';
  g.add(K.build('city'), G.build('ground'));
  return g;
}

/** The big yellow hydrant at the origin. Its flat top ring is at y = TOP; the opening (radius HOLE) is the portal disc. */
export const TOP = 3.7, HOLE = 1.5;
export function buildHydrant() {
  const yel = new THREE.MeshStandardMaterial({ color: '#ffd21a', roughness: 0.38, metalness: 0.0 });
  const dark = new THREE.MeshStandardMaterial({ color: '#e0a800', roughness: 0.45 });
  const g = new THREE.Group(); g.name = 'hydrant';
  // body of revolution: flange, barrel, waist ring, bonnet, flat top ring around the opening (open in the middle)
  const prof = [[1.95, 0.3], [1.95, 0.62], [1.62, 0.72], [1.5, 0.9], [1.5, 2.2], [1.72, 2.3], [1.72, 2.62], [1.55, 2.72], [1.62, 2.85],
    [1.98, 3.05], [2.08, 3.3], [2.06, 3.52], [1.96, 3.66], [1.82, TOP], [HOLE, TOP]].map(([r, y]) => new THREE.Vector2(r, y));
  const body = new THREE.Mesh(new THREE.LatheGeometry(prof, 128), yel); body.castShadow = body.receiveShadow = true; g.add(body);
  // bolts on the flange and side nozzles with caps
  for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2 + 0.2; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.22, 12), dark);
    b.position.set(Math.cos(a) * 1.78, 0.72, Math.sin(a) * 1.78); g.add(b); }
  const noz = (ang, r, len) => {
    const n = new THREE.Group();
    const p = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 32), yel); p.rotation.z = Math.PI / 2; p.position.x = 1.4 + len / 2;
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(r * 1.18, r * 1.18, 0.35, 6), yel); cap.rotation.z = Math.PI / 2; cap.position.x = 1.4 + len + 0.12;
    const nut = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.45, r * 0.45, 0.22, 5), dark); nut.rotation.z = Math.PI / 2; nut.position.x = 1.4 + len + 0.4;
    n.add(p, cap, nut); n.position.y = 1.6; n.rotation.y = ang; n.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); g.add(n);
  };
  noz(0, 0.55, 0.7); noz(Math.PI, 0.55, 0.7); noz(-Math.PI / 2, 0.75, 0.55);
  return g;
}
