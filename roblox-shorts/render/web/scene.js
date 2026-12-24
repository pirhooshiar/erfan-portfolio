// Blokko house-style renderer: loads a shot, builds the scene, renders any time t on demand.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { EffectComposer, RenderPass, EffectPass, DepthOfFieldEffect, BloomEffect, VignetteEffect,
  ToneMappingEffect, ToneMappingMode, HueSaturationEffect, BrightnessContrastEffect } from 'postprocessing';
import { POSES, JOINTS } from './poses.js';
import { addFaceDecal, setFace, blinkAt, visemeAt } from './faces.js';
import { boxUV, atlas, paintTorso, paintArm, paintLeg, paintShoe, rng } from './clothes.js';
import { WARDROBE, crowdWear, mergeWear } from './wardrobe.js';
import { makeSparkles, makeHalo, makePuffs, patchMaterial, makeCounter, makeBurst, makeAura, makeEmbers, makeRing, makeHum } from './fx.js';
import { makeImpact, shakesOf, applyAnim } from './impact.js';
import { EASE, keyAt, hermite, bakeActor, gaitPose, eyeDart, noise1, polishOpts, easeKeys, smooth01 } from './motion.js';
import { bakeHair } from './hairmotion.js';

const D = THREE.MathUtils.degToRad, clamp = THREE.MathUtils.clamp;

// ---------------------------------------------------------------- house style (lighting looks)
export const LOOKS = {
  sunny_day: { // bright Roblox daylight: blue sky, puffy clouds, sun disk behind the subjects, warm haze
    sky: { top: '#2f7fe0', hor: '#bfe0fb', sun: '#fff3d6', cloud: '#ffffff', shadow: '#b9c9de' }, sunDisk: [0.5, 0.32, -0.8],
    fog: ['#f1e4cf', 120, 420], exposure: 0.95,
    sun: { color: '#fff5ea', intensity: 3.9, dir: [-0.5, 0.8, 0.55] },
    rim: { color: '#ffe0b0', intensity: 2.4, dir: [0.55, 0.45, -0.7] },
    hemi: { sky: '#cfe3ff', ground: '#c9a27a', intensity: 0.6 }, env: 0.38, fill: 0.55,
  },
  city_day: { // rich daytime city: lower exposure and side sun, so walls and paving keep their colour and shadows show the detail
    sky: { top: '#1f6fd6', hor: '#8fc4f0', sun: '#fff3d6', cloud: '#f4f8ff', shadow: '#a9bdd8' }, sunDisk: [0.2, 0.9, 0.4],
    fog: ['#a8c8e8', 90, 420], exposure: 0.62,
    sun: { color: '#fff0dc', intensity: 3.6, dir: [-0.75, 0.62, 0.42] },
    rim: { color: '#ffe0b0', intensity: 1.4, dir: [0.55, 0.45, -0.7] },
    hemi: { sky: '#b8d4ff', ground: '#a88a6a', intensity: 0.45 }, env: 0.28, fill: 0.3,
  },
  rain_night: { // Greywick (city kit): night sky, fog, wet streets, rain come from web/city.js + assets/greywick.layout.json
    city: 'greywick', sky: null, fog: ['#1a1c2e', 30, 300], exposure: 1.15,
    sun: { color: '#9fb4ff', intensity: 0.9, dir: [-0.35, 0.8, 0.45] },          // moonlight (casts the shadows)
    rim: { color: '#2ee6ff', intensity: 1.6, dir: [0.7, 0.35, -0.6] },             // cyan rim; city.js adds a magenta one
    hemi: { sky: '#3a4a7a', ground: '#2a2030', intensity: 0.55 }, env: 0.35, fill: 0.75,
  },
  fair_dusk: { // Part 1 fair: city kit square (cities/fairground_city.json) at dusk + the fair_corner set in the middle
    city: 'fairground_city', sky: null, fog: ['#39406a', 40, 320], exposure: 1.05,
    sun: { color: '#aab4ff', intensity: 0.85, dir: [-0.4, 0.75, 0.5] },             // cool skylight key (casts the shadows)
    rim: { color: '#ffb36a', intensity: 2.0, dir: [0.6, 0.35, -0.7] },              // warm fair-light rim; city.js adds a pink one
    hemi: { sky: '#6a78b8', ground: '#6a4a3a', intensity: 0.7 }, env: 0.36, fill: 0.85,
    // background parts of the old daytime fair set that the city replaces (cartoon houses, hills, trees, stadium, hay)
    setStrip: '^(Building|Win|Hill|Crown|Trunk|Stand|Hay|LightPole[4-7]|PoleTop[4-7])',
  },
  snow_day: { // the Big Freeze (Glimmer Bay snow set): ice-blue sky, cool white sun, pale haze
    sky: { top: '#6fa8e0', hor: '#e6f2fc', sun: '#ffffff', cloud: '#f4f8fc', shadow: '#c4d2e2' }, sunDisk: [0.5, 0.3, -0.8],
    fog: ['#e4eef8', 90, 360], exposure: 0.9,
    sun: { color: '#eef5ff', intensity: 3.4, dir: [-0.5, 0.8, 0.55] },
    rim: { color: '#cfe6ff', intensity: 2.2, dir: [0.55, 0.45, -0.7] },
    hemi: { sky: '#dbe9ff', ground: '#c9d6e6', intensity: 0.7 }, env: 0.4, fill: 0.6,
  },
  // Part 1 v4 "Channel Nine": night town square (moonlight + warm lamps), kid's bedroom at night, Max's gold lair
  night_town: {
    sky: { top: '#0b1636', hor: '#2c3f78', sun: '#dfe6ff', cloud: '#2a3a66', shadow: '#1a2448' }, sunDisk: [0.25, 0.86, 0.45], // moon high overhead: never behind a subject (its glow washed the sky)
    fog: ['#1c2850', 50, 260], exposure: 1.0,
    sun: { color: '#9fb4ff', intensity: 1.25, dir: [-0.45, 0.8, 0.4] },
    rim: { color: '#ffb36a', intensity: 1.6, dir: [0.6, 0.35, -0.7] },
    hemi: { sky: '#4a5a9a', ground: '#3a3040', intensity: 0.75 }, env: 0.3, fill: 0.95,
  },
  night_room: {
    sky: { top: '#0b1636', hor: '#2c3f78', sun: '#dfe6ff', cloud: '#2a3a66', shadow: '#1a2448' }, sunDisk: [-0.2, 0.25, -0.95],
    fog: ['#1c2850', 60, 300], exposure: 1.1,
    sun: { color: '#8fa4ff', intensity: 0.75, dir: [-0.35, 0.85, -0.4] },
    rim: { color: '#8fb0ff', intensity: 1.1, dir: [0.4, 0.4, -0.8] },
    hemi: { sky: '#3a4a88', ground: '#2a2230', intensity: 0.35 }, env: 0.14, fill: 0.5,
  },
  lair: {
    sky: { top: '#1a1206', hor: '#3a2a10', sun: '#ffd27a', cloud: '#2a1e0c', shadow: '#1a1206' }, sunDisk: [0, -1, 0],
    fog: ['#2a1e0c', 60, 220], exposure: 0.85,
    sun: { color: '#ffe2b8', intensity: 0.95, dir: [-0.3, 0.9, 0.3] },
    rim: { color: '#ffc46a', intensity: 1.1, dir: [0.55, 0.45, -0.7] },
    hemi: { sky: '#7a6a5a', ground: '#3a2a18', intensity: 0.5 }, env: 0.22, fill: 0.8,
  },
  // Gold Door, Gray Door: the city above the clouds (dreamy pastel day), the day-50 storm (blue-purple), the rain the
  // narrator falls UP through (grey-blue), and the cracking city (warm pink dusk, dramatic)
  sky_day: {
    sky: { top: '#6fa0ee', hor: '#ffd9ea', sun: '#fff4e0', cloud: '#ffffff', shadow: '#e2cdf2' }, sunDisk: [0.45, 0.3, -0.84],
    fog: ['#f6e6f2', 110, 460], exposure: 0.9,
    sun: { color: '#fff1e2', intensity: 3.0, dir: [-0.5, 0.8, 0.55] },
    rim: { color: '#ffc8ec', intensity: 2.2, dir: [0.55, 0.45, -0.7] },
    hemi: { sky: '#d6c8ff', ground: '#ffd6e4', intensity: 0.55 }, env: 0.36, fill: 0.6,
  },
  sky_storm: {
    sky: { top: '#15123a', hor: '#4b3f8c', sun: '#c8b8ff', cloud: '#3c3678', shadow: '#1e1a46' }, sunDisk: [0.2, 0.9, 0.4],
    fog: ['#2c2660', 40, 240], exposure: 1.05,
    sun: { color: '#9f90ff', intensity: 1.5, dir: [-0.45, 0.8, 0.4] },
    rim: { color: '#c7a6ff', intensity: 2.0, dir: [0.6, 0.35, -0.7] },
    hemi: { sky: '#5a4fa8', ground: '#2e2850', intensity: 0.85 }, env: 0.3, fill: 1.0,
  },
  sky_rain: {
    sky: { top: '#4a5878', hor: '#a3b0c6', sun: '#e6ecf6', cloud: '#c9d0dc', shadow: '#7d889c' }, sunDisk: [0.3, 0.85, 0.4],
    fog: ['#8f9ab0', 40, 260], exposure: 1.0,
    sun: { color: '#dfe6f4', intensity: 2.2, dir: [-0.45, 0.8, 0.4] },
    rim: { color: '#b8c8e8', intensity: 1.6, dir: [0.6, 0.35, -0.7] },
    hemi: { sky: '#b4c0d8', ground: '#6a7080', intensity: 0.8 }, env: 0.32, fill: 0.85,
  },
  sky_dusk: {
    sky: { top: '#3a46a0', hor: '#ffb49e', sun: '#ffe0c0', cloud: '#ffe2d4', shadow: '#a984b0' }, sunDisk: [0.4, 0.14, -0.9],
    fog: ['#e8a8a8', 70, 320], exposure: 1.0,
    sun: { color: '#ffc49a', intensity: 3.8, dir: [-0.6, 0.42, 0.66] },
    rim: { color: '#ff9fc0', intensity: 3.0, dir: [0.6, 0.35, -0.75] },
    hemi: { sky: '#b0a8f0', ground: '#c08a8a', intensity: 0.7 }, env: 0.36, fill: 0.8,
  },
  // The Small Box (Christmas): the town square on Christmas Eve (warm gold), Frost Peak at dusk (8 PM, pink snow),
  // by moonlight (9 PM, the frozen lake), in the storm (cold bright blue, never black), lit up like a runway (neon),
  // and the herd lifting off under the northern lights
  xmas_city: { // Christmas Eve in the dense city: clear blue moonlight from the side, warm windows and bulbs do the rest
    sky: { top: '#0a1c5c', hor: '#4a62c0', sun: '#e6ecff', cloud: '#3a4c98', shadow: '#22306c' }, sunDisk: [0.25, 0.86, 0.45],
    fog: ['#3a4f9c', 70, 360], exposure: 1.0,
    sun: { color: '#bcd0ff', intensity: 2.3, dir: [-0.7, 0.66, 0.45] },
    rim: { color: '#ffb45c', intensity: 2.2, dir: [0.6, 0.4, -0.7] },
    hemi: { sky: '#6f88d8', ground: '#5a6cae', intensity: 0.7 }, env: 0.28, fill: 0.7,
  },
  xmas_night: {
    sky: { top: '#0d1a48', hor: '#3a3f8e', sun: '#e6ecff', cloud: '#2a3a70', shadow: '#1a2450' }, sunDisk: [0.25, 0.86, 0.45],
    fog: ['#2a2f66', 60, 320], exposure: 1.1,
    sun: { color: '#a8bcff', intensity: 1.4, dir: [-0.45, 0.8, 0.4] },
    rim: { color: '#ffbe62', intensity: 2.6, dir: [0.5, 0.4, -0.75] },
    hemi: { sky: '#6a76b8', ground: '#8a6a50', intensity: 0.95 }, env: 0.32, fill: 1.1,
  },
  frost_dusk: {
    sky: { top: '#2a2c78', hor: '#ff9a84', sun: '#ffd0b0', cloud: '#e0a0c0', shadow: '#7a6aa8' }, sunDisk: [0.45, 0.1, -0.88],
    fog: ['#c88aa8', 70, 330], exposure: 1.0,
    sun: { color: '#ffb898', intensity: 3.0, dir: [-0.55, 0.4, 0.7] },
    rim: { color: '#8fb4ff', intensity: 2.2, dir: [0.6, 0.35, -0.75] },
    hemi: { sky: '#a8a0f0', ground: '#d8a8b8', intensity: 0.75 }, env: 0.34, fill: 0.85,
  },
  frost_night: {
    sky: { top: '#071a40', hor: '#1f5c94', sun: '#e8f6ff', cloud: '#2a4a78', shadow: '#13284c' }, sunDisk: [0.25, 0.86, 0.45],
    fog: ['#1f4a7a', 60, 300], exposure: 1.1,
    sun: { color: '#aed8ff', intensity: 1.9, dir: [-0.45, 0.8, 0.4] },
    rim: { color: '#6fe4ff', intensity: 2.2, dir: [0.6, 0.35, -0.7] },
    hemi: { sky: '#5a8ac8', ground: '#4a5a80', intensity: 0.95 }, env: 0.32, fill: 1.1,
  },
  frost_storm: {
    sky: { top: '#2c4282', hor: '#86a6dc', sun: '#e6f0ff', cloud: '#a8bce4', shadow: '#5a70a8' }, sunDisk: [0.25, 0.86, 0.45],
    fog: ['#8aa8dc', 26, 150], exposure: 1.15,
    sun: { color: '#d2e4ff', intensity: 2.3, dir: [-0.45, 0.8, 0.4] },
    rim: { color: '#7fbcff', intensity: 2.2, dir: [0.6, 0.35, -0.7] },
    hemi: { sky: '#a6c0f4', ground: '#6a7aa4', intensity: 1.05 }, env: 0.34, fill: 1.15,
  },
  frost_runway: {
    sky: { top: '#0a1036', hor: '#40307a', sun: '#e6e0ff', cloud: '#2a2a66', shadow: '#161640' }, sunDisk: [0.25, 0.86, 0.45],
    fog: ['#2a2460', 60, 300], exposure: 1.1,
    sun: { color: '#9aa8ff', intensity: 1.4, dir: [-0.45, 0.8, 0.4] },
    rim: { color: '#ff5adc', intensity: 2.6, dir: [0.6, 0.35, -0.7] },
    hemi: { sky: '#6a60c0', ground: '#4a3a70', intensity: 0.9 }, env: 0.3, fill: 1.1,
  },
  frost_aurora: {
    sky: { top: '#06183e', hor: '#1f9a8a', sun: '#d8fff0', cloud: '#1a4a5a', shadow: '#0e2a3a' }, sunDisk: [0.25, 0.86, 0.45],
    fog: ['#1a4a6a', 60, 320], exposure: 1.1,
    sun: { color: '#b4f0e0', intensity: 1.8, dir: [-0.45, 0.8, 0.4] },
    rim: { color: '#7affc8', intensity: 2.6, dir: [0.6, 0.35, -0.7] },
    hemi: { sky: '#4a9ab0', ground: '#3a4a6a', intensity: 0.95 }, env: 0.32, fill: 1.1,
  },
  golden_hour: {
    sky: { top: '#3a5cb4', hor: '#ffb27a', sun: '#ffd9a0', cloud: '#ffe2c6', shadow: '#c58c8c' }, sunDisk: [0.45, 0.12, -0.88],
    fog: ['#e9a878', 45, 220], exposure: 1.0,
    sun: { color: '#ffb06a', intensity: 4.4, dir: [-0.62, 0.38, 0.68] },
    rim: { color: '#ff9447', intensity: 3.4, dir: [0.6, 0.35, -0.75] },
    hemi: { sky: '#9db4f2', ground: '#b9805a', intensity: 0.65 }, env: 0.35, fill: 0.8,
  },
};

const loader = new GLTFLoader();
const glbCache = {};
const loadGLB = (name) => (glbCache[name] ||= new Promise((ok, err) => loader.load(`/assets/${name}.glb`, (g) => ok(g.scene), undefined, err)));
const instance = async (name) => (await loadGLB(name)).clone(true);

export async function createStage(shot, canvas) {
  const [W, H] = shot.size;
  const look = LOOKS[shot.light] || LOOKS.sunny_day;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, stencil: false, depth: true,
    powerPreference: 'high-performance', preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.NoToneMapping; // ACES is applied in the post chain
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  scene.fog = shot.fog === false ? null : new THREE.Fog(look.fog[0], look.fog[1], look.fog[2]); // fog: false = no haze (scale-free shots, e.g. the droste loop)
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = look.env;
  const camera = new THREE.PerspectiveCamera(36, W / H, 0.1, 900);
  let city = null;
  if (look.city) { // night city look: its own sky, wet street, rain, lamps, traffic (web/city.js)
    const { buildCity } = await import('./city.js');
    city = await buildCity({ scene, renderer, camera, shot, look, loadGLB, mergeStatic, instance, prep });
  } else { scene.add(skyDome(look)); if (shot.ground !== false) scene.add(ground()); } // ground: false = the set has its own floor
  const lights = addLights(scene, look, camera);
  if (city) city.setLights(lights);
  // practical lights (lamps, the lair's cage glow): [{pos, color, intensity, dist, keys: [{t, v}] (multiplier, eased)}]
  const points = (shot.lights || []).map((l) => {
    const L = new THREE.PointLight(l.color || '#ffd28a', l.intensity ?? 40, l.dist ?? 24, l.decay ?? 1.6);
    L.position.set(...l.pos); scene.add(L); return { L, l };
  });

  if (shot.set && !city) {
    let set = await loadGLB(shot.set);
    if (shot.setStrip) { // optional: leave out set parts by name (regex), e.g. poles in the camera's way
      set = set.clone(true); const re = new RegExp(shot.setStrip), kill = [];
      set.traverse((o) => { if (o !== set && re.test(o.name)) kill.push(o); }); kill.forEach((o) => o.removeFromParent());
    }
    scene.add(mergeStatic(set));
  }
  if (shot.set && city) { // an event set (the fair) dropped into the city: strip its daytime backdrop, light its bulbs
    const set = (await loadGLB(shot.set)).clone(true);
    if (look.setStrip) { const re = new RegExp(look.setStrip), kill = []; set.traverse((o) => { if (o !== set && re.test(o.name)) kill.push(o); }); kill.forEach((o) => o.removeFromParent()); }
    city.addSet(set);
    scene.add(mergeStatic(set));
  }

  // free-standing props (gondola, signs...): can be keyed and swung; actors can be parented to them
  const props = {};
  for (const p of shot.props || []) {
    const o = await instance(p.asset); prep(o);
    const g = new THREE.Group(); g.add(o);
    if (p.size) o.scale.setScalar(p.size); // size: the prop mesh only (children keep their scale)
    if (p.tilt) o.rotation.set(...p.tilt.map(D)); // fixed tilt of the prop itself; children of the prop group don't inherit it
    g.position.set(...(p.pos || [0, 0, 0])); g.rotation.set(...(p.rot || [0, 0, 0]).map(D)); if (p.scale) g.scale.setScalar(p.scale);
    scene.add(g); props[p.id || p.asset] = { spec: p, obj: g };
  }

  const specs = [...(shot.actors || []), ...(shot.crowd || []).flatMap(crowdSpecs), ...(shot.walkers || []).flatMap(walkerSpecs),
    ...(city?.extraActors || [])];
  const POL = polishOpts(shot.polish); // motion polish (web/motion.js): on unless the shot says "polish": false
  const actors = {};
  for (const a of specs) {
    actors[a.id] = await buildActor(a, scene, props);
    Object.defineProperty(a, '_polish', { value: POL, enumerable: false, configurable: true }); // not serialised
    actors[a.id].bake = bakeActor(a, shot.duration, POSES, JOINTS);
  }
  if (city) city.attach?.(actors);
  // props held by a hand: "hold": "kai.RightArm" (grip in the arm's space, like actor props), or (polish.snap) a hand
  // prop left floating at a lead's hand at t=0 is attached to that hand where it is, so it follows the grip
  const leadIds = (shot.actors || []).map((a) => a.id);
  // suit: a worn kit (assets/hero) replaces every garment and the hair; only the head and its face stay, so nothing can poke through
  for (const id of leadIds) if (actors[id].spec.suit) actors[id].root.traverse((o) => { if (!o.isMesh) return; let q = o, head = false; while (q) { if (q.name === 'Head') head = true; q = q.parent; } if (!head || /^(Hair|Cap|Gog|Hood|Hat|Beanie|Brim)/.test(o.name)) o.geometry = new THREE.BoxGeometry(1e-4, 1e-4, 1e-4); });
  for (const id of leadIds) if (actors[id].spec.rigOnly) actors[id].root.traverse((o) => { if (o.isMesh) { o.geometry = new THREE.BoxGeometry(1e-4, 1e-4, 1e-4); if (Array.isArray(o.material)) o.material = o.material[0]; } }); // only the skeleton: armour parts are the whole look
  for (const id of leadIds) animateActor(actors[id], 0);
  scene.updateMatrixWorld(true);
  for (const id in props) {
    const P = props[id], p = P.spec;
    if (p.hold) {
      const [aid, part = 'RightArm'] = p.hold.split('.'), A = actors[aid];
      const hand = A && (A.parts[part] || A.root.getObjectByName(part));
      if (!hand) continue;
      hand.add(P.obj); P.obj.position.set(...(p.grip || [0, -1.05, 0])); P.obj.rotation.set(...(p.gripRot || [0, 90, 180]).map(D));
      P.held = aid + '.' + part;
    } else if (POL.snap && !p.keys && !p.bob && !p.swing && !p.flap && !p.free && GRIP_PROPS.test(p.asset)) {
      const b = new THREE.Box3().expandByObject(P.obj);
      let best = null;
      for (const aid of leadIds) for (const side of ['Left', 'Right']) {
        const A = actors[aid], h = A.root.getObjectByName(side + 'Hand') || A.parts[side + 'Arm'];
        const hp = h.getWorldPosition(new THREE.Vector3()), d = b.distanceToPoint(hp);
        if (d < 0.6 && (!best || d < best[0])) best = [d, A.parts[side + 'Arm'], aid + '.' + side + 'Arm'];
      }
      if (best) { best[1].attach(P.obj); P.held = best[2]; P.snapped = true; }
    }
  }
  const camKeys = POL.ease ? easeKeys(shot.camera.keys, shot.duration) : shot.camera.keys;
  // secondary hair motion (web/hairmotion.js): loose clump-hair locks lag the head; pre-simulated, so chunk-safe
  if (shot.hairMotion !== false) for (const id in actors) actors[id].hair = bakeHair(actors[id], shot.duration, animateActor);

  // post: DOF -> bloom -> grade -> ACES -> vignette
  const composer = new EffectComposer(renderer, { frameBufferType: THREE.HalfFloatType, multisampling: shot.msaa ?? 0 });
  composer.addPass(new RenderPass(scene, camera));
  const cam = { ...shot.camera, keys: camKeys, shake: [...(shot.camera.shake || []), ...shakesOf(shot.impacts)] };
  const dof = new DepthOfFieldEffect(camera, { focusDistance: 8, focusRange: cam.focusRange ?? 1.1, bokehScale: cam.bokeh ?? 4, resolutionScale: 0.5 });
  dof.target = new THREE.Vector3();
  const bloom = new BloomEffect({ intensity: 0.35, luminanceThreshold: 1.1, luminanceSmoothing: 0.25, mipmapBlur: true, radius: 0.7 });
  if ((cam.bokeh ?? 4) > 0) composer.addPass(new EffectPass(camera, dof));
  composer.addPass(new EffectPass(camera, bloom, new HueSaturationEffect({ saturation: shot.saturation ?? 0.28 }),
    new BrightnessContrastEffect({ contrast: 0.18 }), new ToneMappingEffect({ mode: ToneMappingMode.ACES_FILMIC }),
    new VignetteEffect({ offset: 0.35, darkness: 0.3 })));
  renderer.toneMappingExposure = look.exposure;
  const tmp = new THREE.Vector3();
  const where = (ref) => { // "actor.Part" -> world point (Head -> centre of the head)
    const [id, part = 'Head'] = ref.split('.');
    const o = actors[id]?.parts[part] || actors[id]?.root.getObjectByName(part) || props[id]?.obj; if (!o) return [0, 0, 0];
    o.updateWorldMatrix(true, false);
    return o.localToWorld(new THREE.Vector3(0, part === 'Head' ? 0.62 : 0, 0)).toArray();
  };
  // camera framing: the part's REST offset carried along the actor's smooth baked track (no bob, no pose jitter)
  const restOff = {};
  const smoothWhere = (ref, t) => {
    const [id, part = 'Head'] = ref.split('.');
    const A = actors[id];
    if (!A) return where(ref);
    const key = id + '.' + part;
    if (!restOff[key]) {
      const o = A.parts[part] || A.root.getObjectByName(part); if (!o) return where(ref);
      const save = [A.root.position.clone(), A.root.rotation.y, Object.fromEntries(Object.entries(A.parts).map(([j, p]) => [j, p.rotation.clone()])),
        A.parts.Torso.position.clone()];
      A.root.position.set(0, 0, 0); A.root.rotation.y = 0;
      for (const j in A.parts) A.parts[j].rotation.copy(A.parts[j].userData.rest);
      A.parts.Torso.position.copy(A.parts.Torso.userData.restPos);
      A.root.updateMatrixWorld(true);
      // offsets live in the actor's PARENT space (a cart, a prop...), so a moving parent never leaks into the cache
      const par = A.root.parent; par.updateWorldMatrix(true, false);
      restOff[key] = par.worldToLocal(o.localToWorld(new THREE.Vector3(0, part === 'Head' ? 0.62 : 0, 0)));
      A.root.position.copy(save[0]); A.root.rotation.y = save[1];
      for (const j in A.parts) A.parts[j].rotation.copy(save[2][j]);
      A.parts.Torso.position.copy(save[3]); A.root.updateMatrixWorld(true);
      if (part !== 'Head' && part !== 'Torso') {
        // limb-mounted targets (e.g. the glove screen): use the POSED offset at t=0 (baked, so the same in every chunk)
        animateActor(A, 0); A.root.updateMatrixWorld(true);
        const S0 = A.bake.sample(0), w = par.worldToLocal(o.localToWorld(new THREE.Vector3()));
        restOff[key] = new THREE.Vector3(w.x - S0.pos[0], w.y - S0.pos[1], w.z - S0.pos[2]).applyAxisAngle(new THREE.Vector3(0, 1, 0), -D(S0.heading));
        animateActor(A, t); A.root.updateMatrixWorld(true);
      }
    }
    const S = A.bake.sample(t), v = restOff[key].clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), D(S.heading));
    const par = A.root.parent, lp = new THREE.Vector3(S.pos[0] + v.x, S.pos[1] + v.y, S.pos[2] + v.z);
    const P = A.spec.parent && props[A.spec.parent];
    if (!P) { par.updateWorldMatrix(true, false); return par.localToWorld(lp).toArray(); }
    // riding a moving prop (swinging cart): follow it through a moving average over ~one swing period, a pure
    // function of t (same in every render chunk) that cancels the sway but keeps big moves like the cart tipping
    const acc = new THREE.Vector3(), N = 13;
    for (let i = 0; i < N; i++) {
      animateProp(P, Math.max(0, t + (i / (N - 1) - 0.5) * 1.8)); P.obj.updateWorldMatrix(true, false);
      acc.add(P.obj.localToWorld(lp.clone()));
    }
    animateProp(P, t); P.obj.updateWorldMatrix(true, false);
    return acc.divideScalar(N).toArray();
  };

  const bursts = (shot.bursts || []).map((b) => { const g = makeBurst(b); scene.add(g); return g; });
  for (const h of shot.impacts || []) { const g = makeImpact(h); scene.add(g); bursts.push(g); }
  function animate(t) {
    for (const b of bursts) b.userData.update(t);
    for (const id in props) animateProp(props[id], t);
    for (const { L, l } of points) L.intensity = (l.intensity ?? 40) * lightKeyAt(l.keys, t);
    if (shot.lightKeys || shot.lightScale) { // whole-look dimmer (lights off / on), multiplies sun, rim, fill, hemi
      const k = (shot.lightScale ?? 1) * lightKeyAt(shot.lightKeys, t);
      for (const n of ['sun', 'rim', 'fill', 'hemi']) lights[n].intensity = lights.base[n] * k;
      scene.environmentIntensity = look.env * (0.35 + 0.65 * k); // reflections dim too (gold would still glare)
    }
    for (const id in actors) { animateActor(actors[id], t); if (actors[id].spec.anim) applyAnim(actors[id], t); }
    const target = cameraAt(cam, t, camera, (ref) => smoothWhere(ref, t));
    lights.fill.position.copy(camera.position).add(new THREE.Vector3(-1.5, 2, 0).applyQuaternion(camera.quaternion));
    lights.fill.target.position.copy(target);
    if (city) city.update(t, camera);
    // focus pulls ease between focusKeys (no snapping)
    const fks = cam.focusKeys || [{ t: 0, focus: cam.focus }];
    const fpt = (k) => (Array.isArray(k.focus) ? k.focus : k.focus ? smoothWhere(k.focus, t) : [0, 0, 0]);
    if (fks[0].focus) {
      const [a, b] = keyAt(fks, t), bl = b.blend ?? 0.4;
      const x = a === b ? 0 : EASE.inOutSine(clamp((t - (b.t - bl)) / bl, 0, 1));
      dof.target.set(...lerp3(fpt(a), fpt(b), x));
    }
    return target;
  }
  function renderAt(t) { animate(t); composer.render(); }
  // QA probe: animate without rendering and report world positions of every actor's parts + the camera
  const box = new THREE.Box3();
  function probe(t) {
    animate(t);
    scene.updateMatrixWorld(true);
    const out = { t, cam: { pos: camera.position.toArray(), quat: camera.quaternion.toArray(), fov: camera.fov }, actors: {} };
    for (const id in actors) {
      const A = actors[id], P = {};
      for (const j of [...JOINTS, 'Head']) P[j] = A.parts[j].getWorldPosition(new THREE.Vector3()).toArray();
      const feet = {};
      for (const sd of ['Left', 'Right']) { // shoe (+ chunky sole) world box
        box.makeEmpty();
        for (const nm of [sd + 'Shoe', sd + 'Sole']) { const o = A.root.getObjectByName(nm); if (o) box.expandByObject(o); }
        if (!box.isEmpty()) feet[sd + 'Shoe'] = [box.min.x, box.min.y, box.min.z, box.max.x, box.max.y, box.max.z];
      }
      const tm = A.parts.Torso; if (!tm.geometry.boundingBox) tm.geometry.computeBoundingBox();
      box.copy(tm.geometry.boundingBox).applyMatrix4(tm.matrixWorld);
      out.actors[id] = { root: A.root.position.toArray(), parts: P, feet, body: [box.min.toArray(), box.max.toArray()], walker: !!A.spec.path, crowd: !!A.spec.crowd,
        quat: Object.fromEntries([...JOINTS, 'Head'].map((j) => [j, A.parts[j].getWorldQuaternion(new THREE.Quaternion()).toArray()])) };
    }
    out.cuts = (cam.keys || []).filter((k) => k.cut).map((k) => k.t);
    return out;
  }
  // bake hook (blender/bake_shot.js): animate without rendering, plus what the Blender replay needs
  const focusPoint = () => dof.target.clone();
  return { renderAt, probe, scene, camera, renderer, animate, actors, props, look, focusPoint, composer, lights };
}

// ------------------------------------------------------------------ actors
const texCache = new Map();
const uvCache = new Map();
function partKind(name) {
  if (name === 'Torso') return 'torso';
  if (/^(Left|Right)Arm$/.test(name)) return 'arm';
  if (/^(Left|Right)Leg$/.test(name)) return 'leg';
  if (/Shoe$/.test(name)) return 'shoe';
  return null;
}
const baseName = (n) => (n || '').replace(/\.\d+$/, '');

function dress(root, wear, U, seed) {
  root.traverse((o) => {
    if (!o.isMesh) return;
    const mn = baseName(o.material.name), kind = partKind(o.name);
    let m;
    const std = (opt) => new THREE.MeshStandardMaterial({ roughness: 0.7, ...opt });
    if (mn === 'skin') m = std({ color: wear.skin, roughness: 0.55 });
    else if (mn === 'hair' && o.name.startsWith('HairN')) m = std({ map: hairTexN(wear.hair, wear.hairTip), roughness: Math.max(wear.hairRough ?? 0.78, 0.7) }); // v2 natural hair: matte
    else if (mn === 'hair' && o.name.startsWith('HairC')) m = std({ map: hairTexC(wear.hair, wear.hairTip), roughness: Math.min(wear.hairRough ?? 0.6, 0.62) }); // v3 clump hair
    else if (mn === 'hair' && o.name.startsWith('Hair')) { const lk = o.name.startsWith('HairLocks'); if (!lk) o.geometry = hairUV(o.geometry); m = std({ map: hairTex(wear.hair, lk ? wear.hairTip : null), roughness: wear.hairRough ?? 0.4 }); }
    else if (mn === 'hair') m = std({ color: wear.hair, roughness: wear.hairRough ?? 0.42 });
    else if (mn === 'acc') m = std({ color: wear.acc || o.material.color, roughness: 0.6 });
    else if (mn === 'acc2') m = std({ color: wear.acc2 || o.material.color, roughness: 0.45 });
    else if (mn === 'sole') m = std({ color: wear.shoes.sole || '#ffffff', roughness: 0.55 });
    else if (mn === 'cuff') m = std({ color: wear.top.cuff || wear.top.color, roughness: 0.8 });
    else if (mn === 'collar') m = std({ color: wear.top.collar || wear.top.color, roughness: 0.8 });
    else if (mn === 'pants' && !kind) m = std({ color: wear.pants.hem || wear.pants.color, roughness: 0.85 });
    else if ((mn === 'top' || mn === 'pants' || mn === 'shoes') && kind) {
      const side = o.name.startsWith('Left') ? 'L' : 'R';
      let geo = uvCache.get(o.geometry.uuid);
      if (!geo) { geo = boxUV(o.geometry); uvCache.set(o.geometry.uuid, geo); }
      o.geometry = geo.geo;
      const key = JSON.stringify([wear.top, wear.pants, wear.shoes, wear.skin, kind, side, geo.size.toArray().map((v) => v.toFixed(2))]);
      let tex = texCache.get(key);
      if (!tex) {
        const painter = kind === 'torso' ? paintTorso(wear) : kind === 'arm' ? paintArm(wear, side) : kind === 'leg' ? paintLeg(wear, side) : paintShoe(wear);
        tex = atlas(geo.size, painter, seed); texCache.set(key, tex);
      }
      const src = mn === 'pants' ? wear.pants : mn === 'shoes' ? wear.shoes : wear.top;
      m = std({ map: tex, roughness: src.rough ?? 0.78, metalness: src.metal ?? 0 });
    } else if (mn === 'top') m = std({ color: wear.top.color, roughness: 0.8 });
    else m = o.material.clone();
    patchMaterial(m, U);
    o.material = m;
  });
}

// Hair: spherical UVs around the head so painted strands flow from the crown down, plus a glossy sheen band.
function hairUV(geo) {
  if (uvCache.has(geo.uuid)) return uvCache.get(geo.uuid);
  const g = geo.clone(); g.computeBoundingBox();
  const { min, max } = g.boundingBox, cx = (min.x + max.x) / 2, cz = (min.z + max.z) / 2 - 0.1;
  const p = g.attributes.position, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    uv[i * 2] = Math.atan2(p.getX(i) - cx, p.getZ(i) - cz) / (2 * Math.PI) + 0.5;
    uv[i * 2 + 1] = (p.getY(i) - min.y) / (max.y - min.y);
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  uvCache.set(geo.uuid, g);
  return g;
}
const hairTexCache = {};
function hairTex(col, tip) {
  const key = col + (tip || '');
  if (hairTexCache[key]) return hairTexCache[key];
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d'), r = rng(5);
  g.fillStyle = col; g.fillRect(0, 0, 512, 512);
  if (tip) { // two-tone: dyed tips fading up the lock (v=0 is the tip end)
    const tg = g.createLinearGradient(0, 512, 0, 150);
    tg.addColorStop(0, tip); tg.addColorStop(0.45, tip); tg.addColorStop(1, tip + '00');
    g.fillStyle = tg; g.fillRect(0, 0, 512, 512);
  }
  for (let i = 0; i < 220; i++) { // strands
    const x = r() * 512, w = 2 + r() * 6;
    g.strokeStyle = r() < 0.6 ? `rgba(0,0,0,${0.08 + r() * 0.14})` : `rgba(255,255,255,${0.05 + r() * 0.1})`;
    g.lineWidth = w; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + (r() - 0.5) * 40, 170, x + (r() - 0.5) * 40, 340, x + (r() - 0.5) * 30, 512); g.stroke();
  }
  const sheen = g.createLinearGradient(0, 512 * 0.12, 0, 512 * 0.42);
  sheen.addColorStop(0, 'rgba(255,255,255,0)'); sheen.addColorStop(0.5, 'rgba(255,255,255,0.22)'); sheen.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = sheen; g.fillRect(0, 0, 512, 512);
  const shadow = g.createLinearGradient(0, 512, 0, 0); // darker towards the ends (v=0 is the bottom)
  shadow.addColorStop(0, 'rgba(0,0,0,0.25)'); shadow.addColorStop(0.4, 'rgba(0,0,0,0)');
  g.fillStyle = shadow; g.fillRect(0, 0, 512, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.repeat.set(3, 1); t.anisotropy = 8;
  return (hairTexCache[key] = t);
}

// v3 clump hair (blender/hair_clump.py): per clump u = around it, v = 1 at the scalp .. 0 at the tip (canvas top = scalp).
// Avatar-shop paint job: darker roots -> lighter (or dyed `tip`) ends, painted strand lines down every clump and a soft
// sheen band a third of the way down. The shell between clumps samples v=0.9: it reads as the dark roots.
function hairTexC(col, tip) {
  const key = 'C' + col + (tip || '');
  if (hairTexCache[key]) return hairTexCache[key];
  const W = 256, H = 256, c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d'), r = rng(11);
  g.fillStyle = col; g.fillRect(0, 0, W, H);
  const root = g.createLinearGradient(0, 0, 0, H * 0.5);
  root.addColorStop(0, 'rgba(0,0,0,0.26)'); root.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = root; g.fillRect(0, 0, W, H);
  const lt = g.createLinearGradient(0, H * 0.45, 0, H);
  if (tip) { lt.addColorStop(0, tip + '00'); lt.addColorStop(0.55, tip + 'd0'); lt.addColorStop(1, tip); }
  else { lt.addColorStop(0, 'rgba(255,255,255,0)'); lt.addColorStop(1, 'rgba(255,255,255,0.16)'); }
  g.fillStyle = lt; g.fillRect(0, H * 0.45, W, H * 0.55);
  for (let i = 0; i < 70; i++) { // strand lines along the clump (canvas x = around it), tapering off before the tip
    const x = r() * W, w = 1 + r() * 2.5, dark = r() < 0.62;
    const sg = g.createLinearGradient(0, 0, 0, H);
    const a = dark ? 0.1 + r() * 0.14 : 0.06 + r() * 0.1, cc = dark ? '0,0,0' : '255,255,255';
    sg.addColorStop(0, `rgba(${cc},${a})`); sg.addColorStop(0.75, `rgba(${cc},${a * 0.8})`); sg.addColorStop(1, `rgba(${cc},0)`);
    g.strokeStyle = sg; g.lineWidth = w; g.beginPath(); g.moveTo(x, 0);
    g.bezierCurveTo(x + (r() - 0.5) * 14, H * 0.35, x + (r() - 0.5) * 14, H * 0.7, x + (r() - 0.5) * 10, H); g.stroke();
  }
  const sheen = g.createLinearGradient(0, H * 0.22, 0, H * 0.5);
  sheen.addColorStop(0, 'rgba(255,255,255,0)'); sheen.addColorStop(0.5, 'rgba(255,255,255,0.2)'); sheen.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = sheen; g.fillRect(0, 0, W, H);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8;
  return (hairTexCache[key] = t);
}

// v2 natural hair (blender/hair_natural.py): UV v = 1 at the scalp .. 0 at a lock tip. Matte solid colour, a little
// darker down at the scalp (reads as soft occlusion between clumps), and an optional dyed end as a soft gradient.
function hairTexN(col, tip) {
  const key = 'N' + col + (tip || '');
  if (hairTexCache[key]) return hairTexCache[key];
  const c = document.createElement('canvas'); c.width = 8; c.height = 256;
  const g = c.getContext('2d');
  g.fillStyle = col; g.fillRect(0, 0, 8, 256);
  const root = g.createLinearGradient(0, 0, 0, 256 * 0.45); // canvas top = v 1 = scalp
  root.addColorStop(0, 'rgba(0,0,0,0.2)'); root.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = root; g.fillRect(0, 0, 8, 256);
  if (tip) {
    const tg = g.createLinearGradient(0, 256 * 0.55, 0, 256 * 0.9);
    tg.addColorStop(0, tip + '00'); tg.addColorStop(1, tip);
    g.fillStyle = tg; g.fillRect(0, 256 * 0.55, 8, 256 * 0.45);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return (hairTexCache[key] = t);
}

/** Crowd faces that live: each extra drifts between the pool's faces every ~1.5-3.5 s on its own clock, and
 *  reaction keys in `faces` ({ t, pool: [...], frac, spread, hold }) make a share of them react (cheer, gasp)
 *  within `spread` s of t, not all on the same frame. Own rng, so positions and poses are unchanged. */
function crowdFaces(c, i, face0) {
  const pool = c.faces.filter((f) => typeof f === 'string'), reacts = c.faces.filter((f) => typeof f === 'object');
  if (typeof face0 !== 'string') face0 = pool[0] || 'neutral';
  const fr = rng((c.seed || 1) * 7919 + i * 13 + 5), keys = [{ t: 0, face: face0 }];
  if (c.faceDrift !== false && pool.length > 1) {
    let t = 0.6 + fr() * 1.8, cur = face0;
    while (t < 30) { const nx = pool[Math.floor(fr() * pool.length)]; if (nx !== cur) { keys.push({ t: +t.toFixed(3), face: nx }); cur = nx; } t += 1.5 + fr() * 2.0; }
  }
  for (const R of reacts) {
    if (fr() > (R.frac ?? 0.7)) continue;
    const t0 = R.t + fr() * (R.spread ?? 0.5), t1 = t0 + (R.hold ?? 1.6) + fr() * 0.8;
    const f = R.pool[Math.floor(fr() * R.pool.length)];
    const before = keys.filter((k) => k.t <= t0).pop().face;
    for (let k = keys.length - 1; k >= 0; k--) if (keys[k].t > t0 && keys[k].t < t1) keys.splice(k, 1);
    const after = keys.filter((k) => k.t <= t1).pop()?.face || before;
    keys.push({ t: +t0.toFixed(3), face: f }, { t: +t1.toFixed(3), face: R.back || after });
    keys.sort((a, b) => a.t - b.t);
  }
  return keys;
}

function crowdSpecs(c, ci) {
  const r = rng((c.seed || 1) * 101 + ci), out = [];
  const bodies = c.bodies || ['ex_short', 'ex_bun', 'ex_afro', 'ex_pony', 'ex_cap', 'ex_long', 'ex_curly'];
  const [x0, z0, x1, z1] = c.area;
  const pts = [];
  for (let i = 0; i < c.n; i++) { // jittered rows so nobody stands inside anybody
    let p, tries = 0;
    const bad = (p) => pts.some((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < (c.spacing || 2.3))
      || (c.avoid || []).some(([ax, az, ar]) => Math.hypot(ax - p[0], az - p[1]) < ar);
    do { p = [x0 + r() * (x1 - x0), z0 + r() * (z1 - z0)]; tries++; } while (tries < 40 && bad(p));
    if (bad(p)) continue; // no free spot left: leave this extra out rather than stand them inside someone
    pts.push(p);
    const [fx, fz] = c.face || [0, 10];
    const rotY = THREE.MathUtils.radToDeg(Math.atan2(fx - p[0], fz - p[1])) + (r() - 0.5) * 20;
    const pose = c.poses[Math.floor(r() * c.poses.length)], face = c.faces[Math.floor(r() * c.faces.length)];
    const faceKeys = crowdFaces(c, i, face);
    const sc = c.scale ? c.scale[0] + r() * (c.scale[1] - c.scale[0]) : 0.9 + r() * 0.15;
    out.push({ id: `crowd${ci}_${i}`, asset: bodies[Math.floor(r() * bodies.length)], pos: [p[0], 0, p[1]], rotY, scale: sc,
      wear: crowdWear((c.seed || 1) * 1000 + i, c.palette), poses: [{ t: 0, pose }], faces: faceKeys, phase: r(),
      look: [{ t: 0, yaw: (r() - 0.5) * 20, pitch: c.pitch ?? -6 }], idle: 1, talk: c.talk ? [[0, 99]] : undefined, puffs: c.puffs,
      gray: c.gray, sparkle: c.sparkle, crowd: true });
  }
  return out;
}

/** Townspeople walking a sidewalk lane both ways, forever (deterministic; they wrap far off-screen inside the fog).
 *  { seed, n, x: laneX, z: [z0, z1], dir: +1|-1, speed: [a, b], umbrella: 0..1, bodies, jitter } */
function walkerSpecs(w, wi) {
  const r = rng((w.seed || 1) * 977 + wi), out = [];
  const bodies = w.bodies || ['ex_short', 'ex_bun', 'ex_afro', 'ex_pony', 'ex_cap', 'ex_long', 'ex_curly', 'ex_spiky', 'ex_spiky2'];
  const [z0, z1] = w.z, span = Math.abs(z1 - z0), gap = span / w.n;
  for (let i = 0; i < w.n; i++) {
    const sp = w.speed ? w.speed[0] + r() * (w.speed[1] - w.speed[0]) : 3.6 + r() * 1.2;
    const umb = r() < (w.umbrella ?? 0.5);
    const off = (i * gap + (r() - 0.5) * gap * 0.5 + span) % span;
    const from = w.dir > 0 ? [w.x + (r() - 0.5) * (w.jitter ?? 0.6), Math.min(z0, z1)] : [w.x + (r() - 0.5) * (w.jitter ?? 0.6), Math.max(z0, z1)];
    const id = `walk${wi}_${i}`;
    const wear = crowdWear((w.seed || 1) * 1000 + i + 500 * wi, w.palette);
    out.push({ id, asset: bodies[Math.floor(r() * bodies.length)], pos: [from[0], 0, from[1]], scale: 0.9 + r() * 0.16,
      path: { from, dir: [0, w.dir], speed: sp, span, offset: off }, wear, crowd: true, phase0: r(),
      poses: [{ t: 0, pose: umb ? 'umbrella' : w.poses ? w.poses[i % w.poses.length] : r() < 0.4 ? 'pockets' : 'stand' }],
      props: umb ? [{ asset: 'umbrella', on: 'RightArm', offset: [0, -1.0, 0.1], rot: [0, 0, 0], color: (w.umbrellaColors || ['#2d6cdf', '#2d6cdf', '#1f2a44', '#b3263a', '#2a8f86', '#5b3fa8'])[Math.floor(r() * 6)] }] : [],
      faces: [{ t: 0, face: w.face || ['neutral', 'tired', 'smile_small', 'neutral'][Math.floor(r() * 4)] }],
      look: [{ t: 0, yaw: (r() - 0.5) * 16, pitch: umb ? -4 : 2 }], idle: 0.6, eyeGlowCrowd: w.eyeGlint });
  }
  return out;
}

async function buildActor(a, scene, props) {
  const root = await instance(a.asset);
  root.position.set(...a.pos); root.rotation.y = D(a.rotY || 0);
  if (a.scale) root.scale.multiplyScalar(a.scale);
  const parts = {};
  root.traverse((o) => { if ([...JOINTS, 'Head'].includes(o.name)) parts[o.name] = o; });
  for (const k in parts) parts[k].userData.rest = parts[k].rotation.clone();
  parts.Torso.userData.restPos = parts.Torso.position.clone();
  const wear = mergeWear(WARDROBE[a.asset] || crowdWear(hash(a.id) * 1000), a.wear);
  const U = { gray: { value: 0 }, glow: { value: 0 }, glowCol: { value: new THREE.Color(a.glowColor || '#ffc23a') } };
  dress(root, wear, U, Math.floor(hash(a.id) * 1000));
  prep(root);
  const decal = addFaceDecal(parts.Head, wear.face);
  const held = [];
  for (const p of a.props || []) {
    const prop = await instance(p.asset); prep(prop);
    if (p.color) prop.traverse((o) => { if (o.isMesh && baseName(o.material.name) === 'canopy') { o.material = o.material.clone(); o.material.color.set(p.color); } });
    prop.position.set(...(p.offset || [0, -1.05, 0])); prop.rotation.set(...(p.rot || [0, 90, 180]).map(D)); // worn on the hand
    if (p.size) prop.scale.setScalar(p.size);
    (parts[p.on] || root.getObjectByName(p.on) || parts.RightArm).add(prop); held.push({ obj: prop, spec: p }); // on: an arm, or any node (e.g. RightHand)
  }
  const A = { spec: a, root, parts, decal, seed: hash(a.id), U, fx: {}, held };
  if (a.sparkle) { A.fx.sparkle = makeSparkles(a.sparkleColor || '#ffd34d'); root.add(A.fx.sparkle); }
  if (a.halo) { A.fx.halo = makeHalo(a.glowColor || '#ffc93a'); root.add(A.fx.halo); }
  if (a.puffs !== undefined && a.puffs !== null) { A.fx.puffs = makePuffs(6, a.puffColor); A.fx.puffs.position.set(0, 5.2, 0.6); root.add(A.fx.puffs); }
  if (a.aura !== undefined) { A.fx.aura = makeAura(root, a.auraColor || '#ffd34d', a.auraScale || 1); root.add(A.fx.aura); }
  if (a.embers !== undefined) { A.fx.embers = makeEmbers(a.embersColor || '#ffd34d', a.embersMode || 'rise'); root.add(A.fx.embers); }
  if (a.ring !== undefined) { A.fx.ring = makeRing(a.ringColor || '#ffd56a'); parts.Head.add(A.fx.ring); }
  if (a.hum !== undefined) { A.fx.hum = makeHum(a.humColor || '#6fb8ff'); root.add(A.fx.hum); }
  if (a.eyeGlow !== undefined) { // glowing eyes: two additive dots over the face decal
    const m = new THREE.SpriteMaterial({ color: a.eyeGlowColor || '#3ff5e0', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, map: dotTex() });
    const grp = new THREE.Group();
    for (const x of [-0.24, 0.24]) { const sp = new THREE.Sprite(m); sp.scale.set(0.34, 0.26, 1); sp.position.set(x, 0.66, 0.66); grp.add(sp); }
    parts.Head.add(grp); A.eyeGlow = { material: m };
  }
  if (a.gloveGlow !== undefined) { // Max's glove "drinks" the boos: emissive gold + a halo that grow with gloveGlow (0..1)
    const mats = [];
    root.traverse((o) => { if (o.isMesh && /^(glove_gold|button_gold)/.test(baseName(o.material.name))) { o.material = o.material.clone(); o.material.emissive.set('#ffb52e'); mats.push(o.material); } });
    const hand = root.getObjectByName('GloveHand');
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotTex(), color: '#ffc23a', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
    if (hand) hand.add(sp);
    A.fx.glove = { mats, sp };
  }
  if (a.counter) {
    const scr = root.getObjectByName('GloveScreen');
    if (scr) { A.fx.counter = makeCounter(); A.fx.counter.mesh.name = 'CounterScreen'; A.fx.counter.mesh.position.set(0, 0, 0.035); scr.add(A.fx.counter.mesh); }
  }
  (a.parent ? props[a.parent].obj : scene).add(root);
  return A;
}

// ------------------------------------------------------------------ animation
const lerp = (a, b, x) => a + (b - a) * x;
const lerp3 = (a, b, x) => a.map((n, i) => n + (b[i] - n) * x);
/** Eased value between scalar keys [{t, v, ease?}] (each key eases in over `blend`, default the whole gap). */
function track(keys, t, def = 0) {
  if (keys === undefined || keys === null) return def;
  if (typeof keys === 'number') return keys;
  const [a, b] = keyAt(keys, t);
  if (a === b || t <= a.t) return a.v;
  return lerp(a.v, b.v, (EASE[b.ease] || EASE.inOutSine)(clamp((t - a.t) / (b.t - a.t), 0, 1)));
}
function trackVec(keys, t, field) { return hermite(keys, t, (k) => k[field] ?? keys[0][field]); }

const GRIP_PROPS = /megaphone|walkie|phone|cup|mug|bowl|lantern|umbrella|foam_finger|news_cam|bottle|torch|flashlight|wand/;

function animateProp(P, t) {
  const p = P.spec, o = P.obj;
  if (P.held) return; // rides the hand
  if (p.keys) {
    if (p.keys[0].pos) o.position.set(...trackVec(p.keys, t, 'pos'));
    if (p.keys[0].rot) o.rotation.set(...trackVec(p.keys, t, 'rot').map(D));
  }
  if (p.bob && !p.keys && p.pos) o.position.set(...p.pos);
  if (p.bob) o.position.y += p.bob.amp * Math.sin(2 * Math.PI * p.bob.hz * t + (p.bob.phase || 0)); // hovering pets
  if (p.flap) { // pet wings: WingL / WingR pivot at the shoulder
    P.wings = P.wings || [o.getObjectByName('WingL'), o.getObjectByName('WingR')];
    const a = D(p.flap.amp ?? 35) * Math.sin(2 * Math.PI * p.flap.hz * t), [l, r] = P.wings;
    if (l) l.rotation.z = a + D(p.flap.rest ?? 8); if (r) r.rotation.z = -a - D(p.flap.rest ?? 8);
  }
  if (p.swing) { const s = p.swing; if (!p.keys) o.rotation.set(...(p.rot || [0, 0, 0]).map(D)); o.rotation[s.axis || 'z'] += D(s.amp * Math.sin(2 * Math.PI * s.hz * t + (s.phase || 0)) * Math.exp(-(s.decay || 0) * t)); }
}

/** Looping osc layers of the pose keys around t (weights follow the same eased cross-fade). */
let GAIT_POSES = null;
function poseOsc(A, t, gait) {
  const { spec, parts } = A;
  const poses = spec.poses || [{ t: 0, pose: 'stand' }];
  const [k0, , i] = keyAt(poses, t), nxt = poses[i + 1];
  const p0 = POSES[k0.pose] || POSES.stand; let p1 = p0, x = 0;
  if (nxt) { const bl = nxt.blend ?? 0.45; x = EASE.inOutCubic(clamp((t - (nxt.t - bl)) / bl, 0, 1)); p1 = POSES[nxt.pose] || POSES.stand; }
  const ph = (spec.phase || 0) * 2 * Math.PI, sp = spec.oscSpeed || 1;
  const layers = p0 === p1 ? [[p0, 1]] : [[p0, 1 - x], [p1, x]];
  const busy = new Set([...(p0.busy || []), ...(x > 0.5 ? p1.busy || [] : [])]);
  for (const [pp, w] of layers) for (const osc of pp.osc || []) {
    const limb = /Leg$/.test(osc.joint) || (/Arm$/.test(osc.joint) && !busy.has(osc.joint)); // gait owns free limbs
    let k = limb ? 1 - gait : 1;
    // polish: a walk/run pose standing still must not swing its legs (the feet would skate); the gait cycle owns them
    GAIT_POSES ||= new Set([POSES.walk, POSES.run, POSES.walk_finger, POSES.walk_finger_r].filter(Boolean));
    if (A.bake.polish.turnStep && /Leg$/.test(osc.joint) && GAIT_POSES.has(pp) && !spec.path && !spec.parent) k = 0;
    parts[osc.joint].rotation[['x', 'y', 'z'][osc.axis]] += k * w * D(osc.amp) * Math.sin(2 * Math.PI * (osc.hz * sp * t + (osc.phase || 0)) + ph);
  }
  return busy;
}

function animateActor(A, t) {
  const { spec, parts, decal, seed, root } = A;
  const PO = A.bake.polish;
  const idle = PO.idle && !spec.freeze && !spec.crowd ? Math.max(spec.idle ?? 1, 0.35) : spec.idle ?? 1; // nobody stands frozen
  const S = A.bake.sample(t);
  root.position.set(...S.pos);
  root.rotation.y = D(S.heading);
  if (spec.float) root.position.y += spec.float * Math.sin(2 * Math.PI * t / 2.2 + seed);
  for (const h of A.held || []) { // held props with "show": [[t0, t1], ...] (hand-offs): parked far below when not shown
    if (!h.spec.show) continue;
    const on = h.spec.show.some(([a, b]) => t >= a && t < b);
    h.obj.position.set(...(on ? (h.spec.offset || [0, -1.05, 0]) : [0, -400, 0]));
  }
  // 1. keyed pose through per-joint springs (anticipation + follow-through baked in)
  for (const j of JOINTS) {
    const o = parts[j]; if (!o) continue;
    const r = o.userData.rest, v = S.joints[j];
    o.rotation.set(r.x + D(v[0]), r.y + D(v[1]), r.z + D(v[2]));
  }
  const g = S.gait;
  const busy = poseOsc(A, t, g);
  parts.Torso.position.copy(parts.Torso.userData.restPos);
  parts.LeftLeg.scale.y = parts.RightLeg.scale.y = 1;
  // 2. walk / run cycle with planted feet
  const still = 1 - g;
  if (g > 0.001) {
    const G = gaitPose(S.phase, S.speed, S.feet.map((f) => f / (spec.scale || 1))); // feet are baked in world units; legs are in the actor's (scaled) space
    if (PO.roblox) G.lean += 4 * G.run; // Roblox run: lean into it
    parts.Torso.rotation.x += D(G.lean * g);
    parts.Torso.rotation.y += D(G.twist * g);
    parts.Torso.rotation.z += D(G.sway * 0.5 * g);
    parts.Torso.position.y += G.bob * g;
    const tx = parts.Torso.rotation.x - parts.Torso.userData.rest.x;
    for (const [leg, th] of [['LeftLeg', G.L], ['RightLeg', G.R]]) {
      const o = parts[leg], r = o.userData.rest;
      o.rotation.x = lerp(o.rotation.x, r.x - th - tx, g);
      o.rotation.z = lerp(o.rotation.z, r.z, g);
      o.scale.y = 1 - 0.075 * (leg === 'LeftLeg' ? G.liftL : G.liftR) * g; // swing leg tucks (R6 has no knee)
    }
    for (const [arm, th] of [['LeftArm', G.R], ['RightArm', G.L]]) { // arm swings with the opposite leg
      if (busy.has(arm)) continue;
      if (PO.roblox) // Roblox walk: bigger, bouncy swing (double-time bob) with the opposite leg; run: arms pump, bent forward
        parts[arm].rotation.x += g * (-th * G.armAmp * (1.25 + 0.25 * G.run) - D(16) * G.run - D(4) * Math.sin(4 * Math.PI * S.phase));
      else parts[arm].rotation.x += g * (-th * G.armAmp - D(4) * G.run);
    }
    parts.Head.userData.counter = PO.roblox ? [-G.twist * g, -G.lean * g, -G.sway * 0.5 * g] // head stays level
      : [-G.twist * 0.8 * g, -(G.lean * 0.6) * g, 0];
  } else parts.Head.userData.counter = [0, 0, 0];
  // 3. idle: breathing + weight shift (fades out while walking)
  const br = Math.sin(2 * Math.PI * t / 3.1 + seed * 6);
  const ws = PO.roblox ? Math.tanh(2.6 * Math.sin(2 * Math.PI * t / 6.2 + seed * 4)) / Math.tanh(2.6) // shift, hold a few seconds, shift back
    : Math.sin(2 * Math.PI * t / 5.7 + seed * 4);
  parts.Torso.position.y += 0.025 * idle * br * still;
  parts.Torso.rotation.z += D((0.8 * Math.sin(2 * Math.PI * t / 4.3 + seed * 6) + 1.2 * ws) * idle * still);
  parts.LeftLeg.rotation.z -= D(1.2 * ws * idle * still); parts.RightLeg.rotation.z -= D(1.2 * ws * idle * still); // feet stay put under the shift
  if (!busy.has('LeftArm')) parts.LeftArm.rotation.z += D(1.5 * idle * br * still);
  if (!busy.has('RightArm')) parts.RightArm.rotation.z -= D(1.5 * idle * br * still);
  // 3b. polish: settle (upper body keeps going on a stop, springs back), jump wind-up, head leads / torso follows
  const L = S.look;
  let leadYaw = 0, dH = 0;
  if (PO.settle || PO.antic || PO.lead) {
    const lean = (PO.settle ? S.settle : 0) + (PO.antic ? 11 * S.windup : 0); // deg forward
    let twist = 0;
    if (PO.lead && !spec.crowd) {
      dH = ((A.bake.headingAt(t + 0.2) - S.heading + 540) % 360) - 180; // where the hips will face in 0.2 s
      leadYaw = clamp(dH * 0.6, -30, 30);                                // the head gets there first
      twist = clamp(dH * 0.2, -10, 10) + clamp(0.16 * L[0], -8, 8);      // the torso follows the turn / the look
      leadYaw -= clamp(0.16 * L[0], -8, 8);                              // (the head keeps its look direction)
    }
    if (Math.abs(lean) > 1e-3 || Math.abs(twist) > 1e-3) {
      const th = D(lean), tw = D(twist);
      parts.Torso.rotation.x += th; parts.Torso.rotation.y += tw;
      // pivot the lean at the hips (torso is 2 tall, hips 1 below its centre) so the feet stay planted
      parts.Torso.position.y -= 1 - Math.cos(th); parts.Torso.position.z += Math.sin(th);
      for (const leg of ['LeftLeg', 'RightLeg']) { parts[leg].rotation.x -= th; parts[leg].rotation.y -= tw; }
    }
    if (PO.antic && S.windup > 0) for (const arm of ['LeftArm', 'RightArm']) if (!busy.has(arm)) parts[arm].rotation.x += D(22 * S.windup); // arms swing back
  }
  // 3c. Roblox set: jump squash/stretch, emotes, talk gestures, idle glances
  let extraYaw = 0, extraPitch = 0;
  if (PO.roblox || PO.talkGestures || PO.lookAround) {
    const poses = spec.poses || [{ t: 0, pose: 'stand' }], [pk, , pi] = keyAt(poses, t), pn = poses[pi + 1];
    const pw = (pi === 0 ? 1 : smooth01(pk.t, pk.t + 0.3, t)) * (pn ? 1 - smooth01(pn.t - 0.3, pn.t, t) : 1); // weight of the current pose's extras
    let d = PO.roblox ? S.squash : 0; // hips drop (studs); legs shorten to match, so the feet stay on the floor
    if (PO.roblox && pk.pose === 'happy_bounce') d += pw * 0.2 * (0.5 - 0.5 * Math.cos(2 * Math.PI * 2.2 * (t - pk.t)));
    if (PO.roblox && pk.pose === 'look_around') extraYaw += pw * 32 * Math.sin(2 * Math.PI * 0.33 * (t - pk.t));
    if (Math.abs(d) > 1e-4) {
      parts.Torso.position.y -= d;
      const tt = parts.Torso.rotation.x - parts.Torso.userData.rest.x;
      for (const leg of ['LeftLeg', 'RightLeg']) { // a tilted leg must shorten more to drop the same height
        const c = Math.max(0.5, Math.cos(parts[leg].rotation.x - parts[leg].userData.rest.x + tt));
        parts[leg].scale.y *= 1 - d / (2 * c);
      }
    }
    const lead = !spec.crowd && !spec.path;
    // talk ranges merged into phrases (per-syllable lip-sync ranges would make the hands twitch)
    A.phrases ||= (spec.talk || []).slice().sort((x, y) => x[0] - y[0]).reduce((o, [a, b]) => {
      if (o.length && a - o[o.length - 1][1] < 0.35) o[o.length - 1][1] = Math.max(o[o.length - 1][1], b); else o.push([a, b]); return o; }, []);
    const talking = A.phrases.findIndex(([a, b]) => t >= a && t <= b);
    if (PO.talkGestures && lead && talking >= 0 && g < 0.3 && A.phrases[talking][1] - A.phrases[talking][0] > 0.5) { // beat gestures while talking (free arms)
      const [a, b] = A.phrases[talking], env = smooth01(a, a + 0.3, t) * (1 - smooth01(b - 0.3, b, t)) * (1 - g);
      const beat = 0.55 + 0.45 * Math.sin(2 * Math.PI * 1.5 * (t - a)), side = talking % 2 ? 'LeftArm' : 'RightArm', other = talking % 2 ? 'RightArm' : 'LeftArm';
      if (!busy.has(side)) { parts[side].rotation.x -= D(17 * env * beat); parts[side].rotation.z += D((side === 'LeftArm' ? 6 : -6) * env); }
      if (!busy.has(other)) parts[other].rotation.x -= D(6 * env * (0.5 + 0.5 * Math.sin(2 * Math.PI * 1.1 * (t - a) + 1)));
      parts.Torso.rotation.y += D(2.5 * env * Math.sin(2 * Math.PI * 0.8 * (t - a)));
    } else if (PO.lookAround && lead && (spec.look || []).length <= 1 && g < 0.3 && !(spec.faces || []).some((k) => k.eyeLook)) {
      // idle glances: hold a look for 2-3.5 s, glance (eased) to another spot +-10 deg
      const hsh = (n) => { const v = Math.sin(n * 91.7 + seed * 47.3) * 43758.5453; return v - Math.floor(v); };
      const seg = 2.2 + 1.3 * hsh(1), k = Math.floor((t + seed * 5) / seg), u = (t + seed * 5) / seg - k;
      const at = (n) => (hsh(n + 3) < 0.4 ? [0, 0] : [(hsh(n + 7) - 0.5) * 20, (hsh(n + 11) - 0.5) * 6]);
      const A0 = at(k - 1), A1 = at(k), e = smooth01(0, 0.12, u);
      extraYaw += (A0[0] + (A1[0] - A0[0]) * e) * (1 - g); extraPitch += (A0[1] + (A1[1] - A0[1]) * e) * (1 - g);
    }
  }
  // 4. head: baked look spring + micro drift + talking nods + gait counter-rotation
  const vis = visemeAt(t, seed, spec.talk);
  const nod = vis ? 2.0 * Math.sin(t * 11 + seed) : 0;
  const [cy, cp, cr = 0] = parts.Head.userData.counter;
  const h = parts.Head, hr = h.userData.rest;
  h.rotation.set(hr.x + D(L[1] + nod + cp + extraPitch + 1.0 * idle * Math.sin(t * 1.7 + seed)),
    hr.y + D(L[0] + cy + leadYaw + extraYaw + 1.6 * idle * Math.sin(t * 0.9 + seed * 2)), hr.z + D(L[2] + cr));
  if (A.hair) A.hair.apply(t); // hair bounce (web/hairmotion.js)
  // 5. face: expression keys, auto blink (+ a blink to hide every expression swap), eyes lead the head, saccades
  const faces = spec.faces || [{ t: 0, face: 'neutral' }];
  const fk = keyAt(faces, t)[0];
  let lift = track(faces.map((k) => ({ t: k.t, v: k.lift || 0 })), t) + (vis ? 0.6 * Math.max(0, Math.sin(t * 4.3 + seed * 3)) : 0);
  let blink = spec.blink === false ? 0 : blinkAt(t, seed);
  for (const k of faces) if (k.t > 0 && Math.abs(t - k.t) < 0.07 && spec.blink !== false) blink = Math.abs(t - k.t) < 0.035 ? 2 : Math.max(blink, 1);
  if (PO.blinkTurn && spec.blink !== false && !spec.crowd) { // people blink through a big head turn
    const turn = Math.max(Math.abs(L[3] - L[0]), Math.abs(dH) * 0.7);
    if (turn > 26) blink = Math.max(blink, 2); else if (turn > 18) blink = Math.max(blink, 1);
  }
  // anticipation: a quick squint (half lids, brows dip) just before a big change
  let ant = 0;
  for (const k of faces) if (k.ant && t > k.t - 0.24 && t < k.t - 0.07 && spec.blink !== false) { blink = Math.max(blink, 1); ant = 1; }
  let eye = fk.eyeLook || [0, 0];
  if (spec.eyes !== false && !spec.crowd) {
    const d = eyeDart(t, seed), lead = [clamp((L[3] - L[0]) * 0.5, -10, 10), clamp((L[4] - L[1]) * 0.35, -7, 7)];
    eye = [Math.round(eye[0] + d[0] - lead[0]), Math.round(eye[1] + d[1] + lead[1])];
  }
  if (ant) lift -= 0.8;
  setFace(decal, { expr: fk.face, blink, viseme: vis, lift: Math.round(lift * 5) / 5, look: eye });
  // gray drain / glow / effects
  A.U.gray.value = track(spec.gray, t, 0);
  A.U.glow.value = track(spec.glow, t, 0);
  if (A.fx.sparkle) A.fx.sparkle.userData.update(t, track(spec.sparkle, t, 0));
  if (A.fx.halo) A.fx.halo.material.opacity = 0.55 * track(spec.halo, t, 0);
  if (A.fx.puffs) A.fx.puffs.userData.update(t, typeof spec.puffs === 'number' ? spec.puffs + seed * 0.3 : 0);
  if (A.fx.aura) A.fx.aura.userData.update(t, track(spec.aura, t, 0));
  if (A.fx.embers) A.fx.embers.userData.update(t, track(spec.embers, t, 0));
  if (A.fx.ring) A.fx.ring.userData.update(t, track(spec.ring, t, 0));
  if (A.fx.hum) A.fx.hum.userData.update(t, track(spec.hum, t, 0));
  if (A.eyeGlow) A.eyeGlow.material.opacity = track(spec.eyeGlow, t, 0) * (blink ? 0.2 : 1);
  if (A.fx.glove) {
    const g = track(spec.gloveGlow, t, 0), pulse = 1 + 0.12 * Math.sin(t * 9) * g;
    for (const m of A.fx.glove.mats) m.emissiveIntensity = (0.2 + 5.5 * g) * pulse;
    A.fx.glove.sp.material.opacity = Math.min(1, 1.1 * g) * pulse; const s = (0.6 + 3.4 * g) * pulse; A.fx.glove.sp.scale.set(s, s, 1);
  }
  if (A.fx.counter) { const c = spec.counter; A.fx.counter.set(lerp(c.from, c.to, (EASE[c.ease] || EASE.linear)(clamp((t - c.t0) / (c.t1 - c.t0), 0, 1)))); }
}

/** A camera key is either literal ({pos, target}) or framed on an actor part:
 *  { look: "max.Head", off: [x,y,z], orbit: [yawDeg, pitchDeg, dist] } -> camera sits on that orbit around the point.
 *  Framing refs use the actor's SMOOTH track (no walk bob), so a tracking camera glides instead of jittering. */
function resolveKey(k, where) {
  if (!k.look) return [k.pos, k.target];
  const tg = where(k.look).map((v, i) => v + (k.off?.[i] || 0));
  const [yw, pt, ds] = k.orbit || [0, 0, 8];
  return [[tg[0] + ds * Math.cos(D(pt)) * Math.sin(D(yw)), tg[1] + ds * Math.sin(D(pt)), tg[2] + ds * Math.cos(D(pt)) * Math.cos(D(yw))], tg];
}

function cameraAt(cam, t, camera, where) {
  const keys = cam.keys;
  // positions/targets/fov through an eased Hermite spline: velocity is continuous through inner keys,
  // eases from rest at the first key of a run and into rest at its last (no linear snaps, no stop-start).
  // cam.interp = 'segment' restores the old per-segment eases.
  let pos, target, fov, roll;
  if (cam.interp === 'segment') {
    const [a, b] = keyAt(keys, t);
    const x = a === b || b.cut || t <= a.t ? 0 : (EASE[b.ease || cam.ease] || EASE.inOutSine)(clamp((t - a.t) / (b.t - a.t), 0, 1));
    const [pa, ta] = resolveKey(a, where), [pb, tb] = resolveKey(b, where);
    pos = lerp3(pa, pb, x); target = lerp3(ta, tb, x); fov = lerp(a.fov, b.cut ? a.fov : b.fov ?? a.fov, x); roll = lerp(a.roll || 0, b.cut ? a.roll || 0 : b.roll || 0, x);
  } else {
    const R = keys.map((k) => { const [p, tg] = resolveKey(k, where); return { ...k, P: p, T: tg }; });
    pos = hermite(R, t, (k) => k.P); target = hermite(R, t, (k) => k.T);
    fov = hermite(R, t, (k) => k.fov ?? keys[0].fov ?? 36); roll = hermite(R, t, (k) => k.roll || 0);
  }
  camera.fov = fov;
  // handheld: slow positional drift + small ANGULAR wander (so close-ups don't swim more than wides)
  const hh = cam.handheld ?? 0.6;
  const off = [noise1(t * 0.9, 1) * 0.035 * hh, noise1(t * 0.8, 7) * 0.03 * hh, 0];
  let ax = noise1(t * 0.55, 3) * 0.32 * hh, ay = noise1(t * 0.6, 5) * 0.24 * hh, ar = noise1(t * 0.4, 9) * 0.25 * hh;
  for (const s of cam.shake || []) { // impact shake: decaying jolt
    const d = t - s.t; if (d < 0 || d > (s.dur || 0.5)) continue;
    const k = s.amp * Math.exp(-d * 9);
    off[0] += k * Math.sin(d * 71) * 0.6; off[1] += k * Math.sin(d * 53 + 1) * 0.6; ax += k * 6 * Math.sin(d * 61 + 2); ay += k * 5 * Math.sin(d * 47);
  }
  camera.position.set(pos[0] + off[0], pos[1] + off[1], pos[2] + off[2]);
  const tgt = new THREE.Vector3(...target);
  camera.up.set(0, 1, 0);
  camera.updateProjectionMatrix();
  camera.lookAt(tgt);
  camera.rotateY(D(ax)); camera.rotateX(D(ay)); camera.rotateZ(D(roll + ar));
  return tgt;
}

// ------------------------------------------------------------------ environment
export function lightKeyAt(keys, t) { // eased multiplier from [{t, v}] (1 when no keys)
  if (!keys || !keys.length) return 1;
  if (t <= keys[0].t) return keys[0].v;
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1], b = keys[i];
    if (t <= b.t) { const u = (t - a.t) / Math.max(1e-6, b.t - a.t); return a.v + (b.v - a.v) * (u * u * (3 - 2 * u)); }
  }
  return keys[keys.length - 1].v;
}

function addLights(scene, look, camera) {
  const sun = new THREE.DirectionalLight(look.sun.color, look.sun.intensity);
  sun.position.set(...look.sun.dir).multiplyScalar(40);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -24, right: 24, top: 24, bottom: -24, near: 1, far: 120 });
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3;
  scene.add(sun, sun.target);
  const rim = new THREE.DirectionalLight(look.rim.color, look.rim.intensity);
  rim.position.set(...look.rim.dir).multiplyScalar(40);
  // fill rides with the camera (slightly up-left of it) so every face towards camera gets lit
  const fill = new THREE.DirectionalLight('#fff4ea', look.fill ?? 1.0);
  const hemi = new THREE.HemisphereLight(look.hemi.sky, look.hemi.ground, look.hemi.intensity);
  scene.add(rim, fill, fill.target, hemi);
  return { sun, rim, fill, hemi, base: { sun: sun.intensity, rim: rim.intensity, fill: fill.intensity, hemi: hemi.intensity } };
}

function prep(root) {
  root.traverse((o) => {
    if (!o.isMesh) return;
    const glow = o.material.emissiveIntensity > 1;
    o.castShadow = !glow; o.receiveShadow = !glow;
  });
}

/** Sets are hundreds of little blocks: merge them per material so the CPU WebGL draws a few dozen batches. */
function mergeStatic(root) {
  root.updateMatrixWorld(true);
  const groups = new Map();
  root.traverse((o) => {
    if (!o.isMesh) return;
    const g = o.geometry.clone().applyMatrix4(o.matrixWorld);
    for (const k of Object.keys(g.attributes)) if (!['position', 'normal'].includes(k)) g.deleteAttribute(k);
    const ng = g.index ? g.toNonIndexed() : g;
    const key = o.material.uuid;
    if (!groups.has(key)) groups.set(key, { m: o.material, gs: [] });
    groups.get(key).gs.push(ng);
  });
  const out = new THREE.Group(); out.name = 'set';
  for (const { m, gs } of groups.values()) {
    const mesh = new THREE.Mesh(mergeGeometries(gs), m);
    const glow = m.emissiveIntensity > 1;
    mesh.castShadow = !glow; mesh.receiveShadow = !glow;
    out.add(mesh);
  }
  return out;
}

function skyDome(look) {
  const s = look.sky, C = (c) => new THREE.Color(c);
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: C(s.top) }, hor: { value: C(s.hor) }, sunCol: { value: C(s.sun) }, cloud: { value: C(s.cloud) }, shadow: { value: C(s.shadow) },
      sunDir: { value: new THREE.Vector3(...look.sunDisk).normalize() } },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform vec3 top, hor, sunCol, cloud, shadow, sunDir; varying vec3 vP;
      float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
        return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
      float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++){ s += a*vn(p); p *= 2.03; a *= .5; } return s; }
      void main(){
        vec3 d = normalize(vP); float h = d.y;
        vec3 c = mix(hor, top, pow(clamp(h, 0., 1.), 0.6));
        float sd = max(dot(d, sunDir), 0.);
        c += sunCol * (pow(sd, 6.) * 0.25 + pow(sd, 60.) * 0.5);
        if (h > 0.0) {
          vec2 uv = d.xz / (h + 0.12) * 1.1;
          float n = fbm(uv * 0.9 + vec2(3.1, 7.7));
          float puff = smoothstep(0.44, 0.6, n) * smoothstep(0.0, 0.12, h) * (1. - smoothstep(0.55, 0.9, h));
          float lit = smoothstep(0.45, 0.75, fbm(uv * 0.9 + vec2(3.1, 7.7) + sunDir.xz * 0.12));
          vec3 cc = mix(cloud, shadow, clamp(lit * 0.8 - 0.1, 0., 1.)) + sunCol * pow(sd, 4.) * 0.3;
          c = mix(c, cc, puff * 0.95);
        }
        c = mix(c, sunCol * 2.4, smoothstep(0.9985, 0.9992, sd)); // sun disk
        gl_FragColor = vec4(c, 1.); }`,
  });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 24), m); dome.name = 'SkyDome';
  return dome;
}

function ground() {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d');
  const rnd = rng(7), tile = 64;
  g.fillStyle = '#9c8a74'; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += tile) for (let x = -tile; x < 512; x += tile) {
    const v = 168 + rnd() * 34, off = (y / tile) % 2 ? tile / 2 : 0;
    g.fillStyle = `rgb(${v},${v * 0.9},${v * 0.78})`;
    g.beginPath(); g.roundRect(x + off + 3, y + 3, tile - 6, tile - 6, 6); g.fill();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(30, 30); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const grp = new THREE.Group(); grp.name = 'Ground';
  const plaza = new THREE.Mesh(new THREE.CircleGeometry(60, 64), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 }));
  plaza.rotation.x = -Math.PI / 2; plaza.receiveShadow = true;
  tex.repeat.set(22, 22);
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(800, 800), new THREE.MeshStandardMaterial({ color: '#7bc35a', roughness: 0.95 }));
  grass.rotation.x = -Math.PI / 2; grass.position.y = -0.02; grass.receiveShadow = true;
  grp.add(plaza, grass);
  return grp;
}

let _dot;
function dotTex() {
  if (_dot) return _dot;
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, '#fff'); gr.addColorStop(0.25, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return (_dot = new THREE.CanvasTexture(c));
}
function hash(s) { let h = 0; for (const ch of s) h = (h * 31 + ch.charCodeAt(0)) | 0; return (Math.abs(h) % 1000) / 159; }
