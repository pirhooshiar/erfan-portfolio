// Roblox-style face decals painted in code (no image files, no AI).
// Each face is drawn on a 512x512 transparent canvas that wraps the front of the head.
import * as THREE from 'three';

const INK = '#1b1414';
const cache = new Map();

function eye(g, x, y, w, h, look = [0, 0], glint = true) {
  g.fillStyle = INK;
  g.beginPath(); g.ellipse(x, y, w, h, 0, 0, Math.PI * 2); g.fill();
  if (glint) {
    g.fillStyle = '#fff';
    g.beginPath(); g.ellipse(x - w * 0.3 + look[0], y - h * 0.38 + look[1], w * 0.36, h * 0.24, 0, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.arc(x + w * 0.32 + look[0], y + h * 0.3 + look[1], w * 0.14, 0, Math.PI * 2); g.fill();
  }
}

function brow(g, x, y, len, ang, thick = 16) {
  g.save(); g.translate(x, y); g.rotate(ang);
  g.fillStyle = INK; g.beginPath(); g.roundRect(-len / 2, -thick / 2, len, thick, thick / 2); g.fill();
  g.restore();
}

function blush(g) {
  g.fillStyle = 'rgba(232,90,90,0.22)';
  for (const x of [148, 364]) { g.beginPath(); g.ellipse(x, 316, 34, 18, 0, 0, Math.PI * 2); g.fill(); }
}

const FACES = {
  happy(g) {
    eye(g, 205, 228, 26, 40); eye(g, 307, 228, 26, 40);
    g.strokeStyle = INK; g.lineWidth = 17; g.lineCap = 'round';
    g.beginPath(); g.arc(256, 280, 64, Math.PI * 0.18, Math.PI * 0.82); g.stroke();
    blush(g);
  },
  awe(g) { // big sparkly eyes, small open smile
    eye(g, 200, 222, 34, 50); eye(g, 312, 222, 34, 50);
    brow(g, 198, 148, 62, -0.12, 13); brow(g, 314, 148, 62, 0.12, 13);
    g.fillStyle = INK; g.beginPath(); g.ellipse(256, 330, 32, 26, 0, 0, Math.PI); g.fill();
    g.beginPath(); g.ellipse(256, 330, 32, 7, 0, Math.PI, Math.PI * 2); g.fill();
    g.fillStyle = '#d9606a'; g.beginPath(); g.ellipse(256, 344, 16, 8, 0, 0, Math.PI * 2); g.fill();
    blush(g);
  },
  shocked(g) { // wide white eyes, tiny pupils, raised brows, big O mouth
    for (const x of [198, 314]) {
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 10;
      g.beginPath(); g.ellipse(x, 222, 46, 56, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      g.fillStyle = INK; g.beginPath(); g.arc(x + (x < 256 ? 6 : -6), 214, 16, 0, Math.PI * 2); g.fill();
    }
    brow(g, 196, 132, 70, 0.25, 15); brow(g, 316, 132, 70, -0.25, 15);
    g.fillStyle = INK; g.beginPath(); g.ellipse(256, 348, 34, 44, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#c4505c'; g.beginPath(); g.ellipse(256, 372, 20, 13, 0, 0, Math.PI * 2); g.fill();
  },
  neutral(g) {
    eye(g, 205, 232, 24, 36); eye(g, 307, 232, 24, 36);
    g.strokeStyle = INK; g.lineWidth = 15; g.lineCap = 'round';
    g.beginPath(); g.moveTo(226, 322); g.quadraticCurveTo(256, 330, 286, 322); g.stroke();
  },
  tired(g) { // Gloom: heavy lids, flat mouth, soft brows
    for (const x of [203, 309]) {
      eye(g, x, 238, 26, 34, [0, 6]);
      g.clearRect(x - 34, 190, 68, 32); // heavy lid: cut the top of the eye away
      g.strokeStyle = INK; g.lineWidth = 11; g.beginPath(); g.moveTo(x - 30, 222); g.lineTo(x + 30, 222); g.stroke();
    }
    brow(g, 200, 178, 64, 0.1, 13); brow(g, 312, 178, 64, -0.1, 13);
    g.strokeStyle = INK; g.lineWidth = 14; g.lineCap = 'round';
    g.beginPath(); g.moveTo(232, 326); g.lineTo(280, 324); g.stroke();
  },
  smile_small(g) {
    eye(g, 205, 230, 24, 36); eye(g, 307, 230, 24, 36);
    g.strokeStyle = INK; g.lineWidth = 14; g.lineCap = 'round';
    g.beginPath(); g.arc(256, 290, 40, Math.PI * 0.25, Math.PI * 0.75); g.stroke();
  },
};
export const FACE_NAMES = Object.keys(FACES);

export function faceTexture(name) {
  const key = name;
  if (cache.has(key)) return cache.get(key);
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d');
  // the decal spans 1.43 x 0.86 studs: squash x so circles stay round, and scale features up
  g.translate(256, 256); g.scale(0.62 * 1.22, 1.22); g.translate(-256, -256);
  (FACES[name] || FACES.neutral)(g);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  cache.set(key, tex);
  return tex;
}

// Front-wrapping decal for a head whose neck pivot is `head` (cylinder r=0.62, centre +0.62 up).
export function addFaceDecal(head, name) {
  const geo = new THREE.CylinderGeometry(0.628, 0.628, 0.86, 48, 1, true, -1.15, 2.3);
  const m = new THREE.MeshStandardMaterial({ map: faceTexture(name), transparent: true, roughness: 0.5,
    polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false });
  const mesh = new THREE.Mesh(geo, m);
  mesh.position.y = 0.6; mesh.name = 'FaceDecal'; mesh.renderOrder = 2;
  head.add(mesh);
  return mesh;
}

export function setFace(decal, name) {
  if (decal.userData.face === name) return;
  decal.material.map = faceTexture(name); decal.material.needsUpdate = true; decal.userData.face = name;
}
