// Shared 3D stage: one renderer, a fresh scene per game, and a game loop.
import * as THREE from 'three';
import { input } from './input.js';
import { sfx } from './audio.js';

const canvas = document.getElementById('gl');
export const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

let game = null, last = 0, paused = false;
const hud = {
  top: document.getElementById('hudTop'),
  center: document.getElementById('hudCenter'),
  hint: document.getElementById('hudHint'),
  banner: document.getElementById('hudBanner')
};

function resize() {
  renderer.setSize(innerWidth, innerHeight, false);
  if (game) { game.camera.aspect = innerWidth / innerHeight; game.camera.updateProjectionMatrix(); }
}
addEventListener('resize', resize); resize();

/** Bright outdoor look shared by the sports. */
export function makeStage({ sky = 0x8fd3ff, fog = 0xcdeeff, fogNear = 60, fogFar = 260 } = {}) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(sky);
  scene.fog = new THREE.Fog(fog, fogNear, fogFar);
  const hemi = new THREE.HemisphereLight(0xffffff, 0x88aa77, 1.1); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff3df, 2.2);
  sun.position.set(-20, 40, 20); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 120 });
  sun.shadow.bias = -0.0005;
  scene.add(sun, sun.target);
  const camera = new THREE.PerspectiveCamera(50, innerWidth / innerHeight, 0.05, 600);
  return { scene, camera, sun };
}

export function api(extra = {}) {
  return {
    THREE, input, sfx, hud,
    setHint(text, bLabel) {
      hud.hint.textContent = text || '';
      window.__host?.broadcast({ t: 'mode', hint: text || '', b: bLabel || 'hold' });
    },
    banner(text, sub = '', color = '#fff') {
      hud.banner.innerHTML = `${text}${sub ? `<small>${sub}</small>` : ''}`;
      hud.banner.style.color = color;
      hud.banner.classList.remove('show'); void hud.banner.offsetWidth; hud.banner.classList.add('show');
    },
    rumble(slot, ms = 40) {
      const pl = input.players.find(p => p.slot === slot);
      if (pl?.net) window.__host?.send(pl.net, { t: 'rumble', ms });
    },
    ...extra
  };
}

export function run(GameClass, opts, onExit) {
  stop();
  hud.top.innerHTML = ''; hud.center.innerHTML = ''; hud.hint.textContent = ''; hud.banner.className = '';
  const a = api({ exit: r => { stop(); onExit && onExit(r); }, opts });
  game = new GameClass(a);
  game.camera.aspect = innerWidth / innerHeight; game.camera.updateProjectionMatrix();
  game.offs = [
    input.on('swing', (pl, s) => !paused && game?.onSwing?.(pl, s)),
    input.on('button', (pl, b, d, x) => !paused && b !== 'HOME' && game?.onButton?.(pl, b, d, x))
  ];
  paused = false; last = performance.now();
  return game;
}
export function stop() {
  if (!game) return;
  game.offs.forEach(f => f());
  game.dispose?.();
  game.scene.traverse(o => { o.geometry?.dispose(); if (o.material) [].concat(o.material).forEach(m => { m.map?.dispose(); m.dispose(); }); });
  game = null;
  renderer.clear();
}
export function setPaused(v) { paused = v; last = performance.now(); }
export const current = () => game;

function loop(t) {
  requestAnimationFrame(loop);
  if (!game) return;
  const dt = Math.min(0.05, (t - last) / 1000); last = t;
  if (!paused) game.update(dt, t / 1000);
  renderer.render(game.scene, game.camera);
}
requestAnimationFrame(loop);

/* ---------- shared props ---------- */
export const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });

/** A chunky original character: round head, simple face, capsule body, arms that swing from the shoulder. */
export function makeAthlete({ shirt = 0x2aa8ff, skin = 0xe8b48f, hair = 0x2a1d14, pants = 0x30384a } = {}) {
  const g = new THREE.Group();
  const S = mat(skin), C = mat(shirt), P = mat(pants);
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.24, 0.42, 6, 16), C); body.position.y = 1.02; g.add(body);
  const head = new THREE.Group(); head.position.y = 1.62; g.add(head);
  const skull = new THREE.Mesh(new THREE.SphereGeometry(0.25, 32, 24), S); head.add(skull);
  const hairM = new THREE.Mesh(new THREE.SphereGeometry(0.262, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.42), mat(hair)); hairM.rotation.x = -0.25; head.add(hairM);
  const eyeG = new THREE.SphereGeometry(0.035, 12, 12), eyeM = mat(0x161616, { roughness: 0.2 });
  [-0.08, 0.08].forEach(x => { const e = new THREE.Mesh(eyeG, eyeM); e.position.set(x, 0.03, -0.23); e.scale.z = 0.5; head.add(e); });
  const smile = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 6, 16, Math.PI), eyeM); smile.position.set(0, -0.07, -0.235); smile.rotation.z = Math.PI; head.add(smile);
  const legs = [];
  [-0.11, 0.11].forEach(x => { const l = new THREE.Mesh(new THREE.CapsuleGeometry(0.09, 0.42, 4, 10), P); l.position.set(x, 0.38, 0); g.add(l); legs.push(l); });
  const arms = [];
  [-1, 1].forEach(side => {
    const sh = new THREE.Group(); sh.position.set(0.3 * side, 1.3, 0); g.add(sh);
    const arm = new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 0.4, 4, 10), C); arm.position.y = -0.27; sh.add(arm);
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.085, 16, 12), S); hand.position.y = -0.55; sh.add(hand);
    sh.hand = hand; arms.push(sh);
  });
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  g.userData = { head, body, arms, legs, armL: arms[0], armR: arms[1] };
  return g;
}
