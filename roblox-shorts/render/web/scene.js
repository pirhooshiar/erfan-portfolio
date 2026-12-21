// Blokko house-style renderer: loads a shot JSON, builds the scene, renders any time t on demand.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer, RenderPass, EffectPass, DepthOfFieldEffect, BloomEffect, VignetteEffect,
  ToneMappingEffect, ToneMappingMode, HueSaturationEffect, BrightnessContrastEffect } from 'postprocessing';
import { POSES, JOINTS } from './poses.js';
import { addFaceDecal, setFace } from './faces.js';

const D = THREE.MathUtils.degToRad;
const EASE = {
  linear: (x) => x,
  inOutSine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
  outCubic: (x) => 1 - (1 - x) ** 3,
  inOutCubic: (x) => (x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2),
};

// ---------------------------------------------------------------- house style (lighting looks)
export const LOOKS = {
  golden_hour: {
    sky: ['#3a5cb4', '#ff9a58', '#ffcf8a'], fog: ['#e9a878', 45, 220], exposure: 1.0,
    sun: { color: '#ffb06a', intensity: 4.4, dir: [-0.62, 0.38, 0.68] },
    rim: { color: '#ff9447', intensity: 3.4, dir: [0.6, 0.35, -0.75] },
    hemi: { sky: '#9db4f2', ground: '#b9805a', intensity: 0.65 }, env: 0.35,
  },
};

const loader = new GLTFLoader();
const loadGLB = (name) => new Promise((ok, err) => loader.load(`/assets/${name}.glb`, (g) => ok(g.scene), undefined, err));

export async function createStage(shot, canvas) {
  const [W, H] = shot.size;
  const look = LOOKS[shot.light] || LOOKS.golden_hour;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, stencil: false, depth: true,
    powerPreference: 'high-performance', preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.NoToneMapping; // ACES is applied in the post chain
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(look.fog[0], look.fog[1], look.fog[2]);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = look.env;
  scene.add(skyDome(look.sky), ground());
  addLights(scene, look);

  const camera = new THREE.PerspectiveCamera(36, W / H, 0.1, 400);

  const set = await loadGLB(shot.set);
  prep(set);
  scene.add(set);
  const actors = {};
  for (const a of shot.actors) {
    const root = await loadGLB(a.asset);
    prep(root);
    root.position.set(...a.pos); root.rotation.y = D(a.rotY || 0);
    const parts = {};
    root.traverse((o) => { if ([...JOINTS, 'Head'].includes(o.name)) parts[o.name] = o; });
    for (const k in parts) parts[k].userData.rest = parts[k].rotation.clone();
    parts.Torso.userData.restPos = parts.Torso.position.clone();
    const decal = addFaceDecal(parts.Head, a.faces?.[0]?.face || 'neutral');
    for (const p of a.props || []) {
      const prop = await loadGLB(p.asset); prep(prop);
      prop.position.set(...(p.offset || [0, -1.05, 0])); prop.rotation.set(0, Math.PI / 2, Math.PI); // worn on the hand
      parts[p.on].add(prop);
    }
    scene.add(root);
    actors[a.id] = { spec: a, root, parts, decal, seed: hash(a.id) };
  }

  // post: DOF -> bloom -> grade -> ACES -> vignette
  const composer = new EffectComposer(renderer, { frameBufferType: THREE.HalfFloatType, multisampling: 4 });
  composer.addPass(new RenderPass(scene, camera));
  const dof = new DepthOfFieldEffect(camera, { focusDistance: 8, focusRange: shot.camera.focusRange ?? 1.1, bokehScale: shot.camera.bokeh ?? 4, resolutionScale: 0.75 });
  dof.target = new THREE.Vector3();
  const bloom = new BloomEffect({ intensity: 0.9, luminanceThreshold: 0.95, luminanceSmoothing: 0.25, mipmapBlur: true, radius: 0.7 });
  composer.addPass(new EffectPass(camera, dof));
  composer.addPass(new EffectPass(camera, bloom, new HueSaturationEffect({ saturation: 0.12 }),
    new BrightnessContrastEffect({ contrast: 0.06 }), new ToneMappingEffect({ mode: ToneMappingMode.ACES_FILMIC }),
    new VignetteEffect({ offset: 0.32, darkness: 0.45 })));
  renderer.toneMappingExposure = look.exposure;

  const [fid, fpart] = (shot.camera.focus || '').split('.');
  const focusObj = actors[fid]?.parts[fpart || 'Head'];
  const tmp = new THREE.Vector3();

  function renderAt(t) {
    for (const id in actors) animateActor(actors[id], t);
    cameraAt(shot.camera, t, camera);
    if (focusObj) { focusObj.updateWorldMatrix(true, false); dof.target.copy(focusObj.localToWorld(tmp.set(0, 0.6, 0))); }
    composer.render();
  }
  return { renderAt, scene, camera, renderer };
}

// ------------------------------------------------------------------ animation
function keyAt(keys, t) {
  let i = 0; while (i < keys.length - 1 && keys[i + 1].t <= t) i++;
  return [keys[i], keys[Math.min(i + 1, keys.length - 1)]];
}
const lerp3 = (a, b, x) => a.map((n, i) => n + (b[i] - n) * x);

function animateActor(A, t) {
  const { spec, parts, decal, seed } = A;
  const idle = spec.idle ?? 1;
  // pose: each key holds; transition into the next key over `blend` s before it (eased, no popping)
  const poses = spec.poses || [{ t: 0, pose: 'stand' }];
  const [k0, k1] = keyAt(poses, t);
  const nxt = poses[poses.indexOf(k0) + 1];
  let p0 = POSES[k0.pose] || POSES.stand, p1 = p0, x = 0;
  if (nxt) { const bl = nxt.blend ?? 0.35; x = EASE.inOutCubic(THREE.MathUtils.clamp((t - (nxt.t - bl)) / bl, 0, 1)); p1 = POSES[nxt.pose] || POSES.stand; }
  for (const j of JOINTS) {
    const o = parts[j]; if (!o) continue;
    const r = o.userData.rest, v = lerp3(p0[j] || [0, 0, 0], p1[j] || [0, 0, 0], x);
    o.rotation.set(r.x + D(v[0]), r.y + D(v[1]), r.z + D(v[2]));
  }
  for (const osc of p0.osc || []) {
    parts[osc.joint].rotation[['x', 'y', 'z'][osc.axis]] += (1 - x) * D(osc.amp) * Math.sin(2 * Math.PI * osc.hz * t + seed);
  }
  // idle: breathing + sway (smooth sines, deterministic per actor)
  const br = Math.sin(2 * Math.PI * t / 3.1 + seed);
  parts.Torso.position.y = parts.Torso.userData.restPos.y + 0.025 * idle * br;
  parts.Torso.rotation.z += D(0.8 * idle * Math.sin(2 * Math.PI * t / 4.3 + seed));
  parts.LeftArm.rotation.z += D(1.5 * idle * br);
  parts.RightArm.rotation.z -= D(1.5 * idle * br);
  // head look (eased between keys) + micro drift
  const look = spec.look || [{ t: 0, yaw: 0, pitch: 0 }];
  const [l0, l1] = keyAt(look, t);
  const lb = l1 === l0 ? 0 : EASE.inOutSine(THREE.MathUtils.clamp((t - l0.t) / (l1.t - l0.t), 0, 1));
  const h = parts.Head, hr = h.userData.rest;
  h.rotation.set(hr.x + D(l0.pitch + (l1.pitch - l0.pitch) * lb + 1.2 * idle * Math.sin(t * 1.7 + seed)),
    hr.y + D(l0.yaw + (l1.yaw - l0.yaw) * lb + 2 * idle * Math.sin(t * 0.9 + seed * 2)), hr.z);
  // face swaps on its key (a cut, like a Roblox decal swap)
  const faces = spec.faces || [{ t: 0, face: 'neutral' }];
  setFace(decal, keyAt(faces, t)[0].face);
}

function cameraAt(cam, t, camera) {
  const [a, b] = keyAt(cam.keys, t);
  const x = b === a ? 0 : (EASE[cam.ease] || EASE.inOutSine)(THREE.MathUtils.clamp((t - a.t) / (b.t - a.t), 0, 1));
  camera.position.set(...lerp3(a.pos, b.pos, x));
  camera.fov = a.fov + (b.fov - a.fov) * x; camera.updateProjectionMatrix();
  camera.lookAt(...lerp3(a.target, b.target, x));
}

// ------------------------------------------------------------------ environment
function addLights(scene, look) {
  const sun = new THREE.DirectionalLight(look.sun.color, look.sun.intensity);
  sun.position.set(...look.sun.dir).multiplyScalar(40);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -18, right: 18, top: 18, bottom: -18, near: 1, far: 120 });
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
  scene.add(sun, sun.target);
  const rim = new THREE.DirectionalLight(look.rim.color, look.rim.intensity);
  rim.position.set(...look.rim.dir).multiplyScalar(40);
  scene.add(rim, new THREE.HemisphereLight(look.hemi.sky, look.hemi.ground, look.hemi.intensity));
}

function prep(root) {
  root.traverse((o) => {
    if (!o.isMesh) return;
    const glow = o.material.emissiveIntensity > 1;
    o.castShadow = !glow; o.receiveShadow = !glow;
  });
}

function skyDome([top, horizon, glow]) {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(top) }, hor: { value: new THREE.Color(horizon) }, glow: { value: new THREE.Color(glow) } },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform vec3 top, hor, glow; varying vec3 vP;
      void main(){ float h = clamp(vP.y, 0., 1.);
        vec3 c = mix(hor, top, pow(h, 0.55));
        c += glow * pow(max(dot(vP, normalize(vec3(-0.35, 0.12, -1.))), 0.), 8.) * 0.6;
        gl_FragColor = vec4(c * 0.9, 1.); }`,
  });
  return new THREE.Mesh(new THREE.SphereGeometry(300, 32, 16), m);
}

function ground() {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d');
  const rnd = mulberry(7), tile = 64;
  g.fillStyle = '#9c8a74'; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += tile) for (let x = -tile; x < 512; x += tile) {
    const v = 196 + rnd() * 34, off = (y / tile) % 2 ? tile / 2 : 0;
    g.fillStyle = `rgb(${v},${v * 0.88},${v * 0.74})`;
    g.beginPath(); g.roundRect(x + off + 3, y + 3, tile - 6, tile - 6, 6); g.fill();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(40, 40); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 }));
  mesh.rotation.x = -Math.PI / 2; mesh.receiveShadow = true;
  return mesh;
}

function hash(s) { let h = 0; for (const ch of s) h = (h * 31 + ch.charCodeAt(0)) | 0; return (Math.abs(h) % 1000) / 159; }
function mulberry(a) { return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
