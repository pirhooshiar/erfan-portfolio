// City kit, Three.js side: loads a city set built by blender/build_city.py (assets/<name>.glb + <name>.layout.json) and
// brings it to life: window grids painted from world position, wet streets with a planar reflection (puddles, rain
// ripples, streaky neon), night sky, fog, rain + splashes, steam, lamp pools and halos, flickering neon, code-drawn
// signs and hero posters (icons only, no text), traffic (cars, bus, tram) with headlights, birds.
// Everything is a function of t (deterministic), so any frame renders the same on any worker.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng } from './clothes.js';

const C = (c) => new THREE.Color(c);
const hash = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const NEON = { pink: '#ff3ea5', cyan: '#2ee6ff', violet: '#a55cff', amber: '#ffae2e', green: '#3dff8a', red: '#ff3a3a', blue: '#3a7bff',
  warm: '#ffb35c', cool: '#8fd0ff' };

export async function buildCity({ scene, renderer, camera, shot, look, loadGLB, mergeStatic, instance, prep }) {
  const name = look.city === true ? 'greywick' : look.city;
  const lay = await (await fetch(`/assets/${name}.layout.json`)).json();
  const LK = lay.look, opt = shot.city || {};
  const U = { uTime: { value: 0 } };
  const [W, H] = shot.size;
  renderer.shadowMap.autoUpdate = false;

  // ---------------------------------------------------------------- sky + fog
  scene.fog = new THREE.FogExp2(LK.fog.color, opt.fog ?? LK.fog.density);
  scene.add(nightSky(LK.sky, U));

  // ---------------------------------------------------------------- the set, with shader-painted materials
  const set = mergeStatic(await loadGLB(name));
  const neonMats = [];
  set.traverse((o) => {
    if (!o.isMesh) return;
    const n = (o.material.name || '').replace(/\.\d+$/, '');
    if (n.startsWith('facade_')) o.material = facadeMaterial(o.material.color, lay.grid, LK.windows, U, hash(n.length, n.charCodeAt(8) || 1));
    else if (n === 'asphalt' || n === 'pavement' || n === 'concrete') o.material = groundMaterial(o.material.color, n, U);
    else if (n === 'roof') { o.material.roughness = 0.25; o.material.envMapIntensity = 1.2; }
    else if (n.startsWith('neon_')) { o.material = o.material.clone(); o.material.userData.base = o.material.emissiveIntensity; neonMats.push(o.material); }
    if (o.material.emissiveIntensity > 1) { o.castShadow = false; o.receiveShadow = false; }
  });
  scene.add(set);

  // ---------------------------------------------------------------- wet ground: planar reflection (additive) over the street
  const reflect = wetReflector(lay, W, H, LK, U, opt);
  scene.add(reflect);

  // ---------------------------------------------------------------- light: halos, ground pools, point lights near the action
  const fx = new THREE.Group(); scene.add(fx);
  const SOFT = softTex();
  const halo = (pos, color, s, op = 0.6) => {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: SOFT, color, transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
    sp.position.set(...pos); sp.scale.set(s, s, 1); fx.add(sp); return sp;
  };
  const POOL = poolTex();
  const pool = (x, z, color, r, op) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), new THREE.MeshBasicMaterial({ map: POOL, color, transparent: true, opacity: op,
      depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
    m.rotation.x = -Math.PI / 2; m.position.set(x, 0.03, z); m.renderOrder = 1; fx.add(m); return m;
  };
  for (const l of lay.lamps) {
    const green = l[3] === 'green';
    halo([l[0], l[1], l[2]], green ? '#4dff9a' : '#ffc77a', green ? 2.2 : 4.2, green ? 0.55 : 0.5);
    if (l[1] > 5) pool(l[0], l[2], '#ffb866', 8, 0.32);
  }
  const neonHalos = lay.neon.map((n, i) => {
    const s = Math.max(n.size[0], n.size[1]) * 1.6;
    const h = halo(n.pos, NEON[n.color] || '#ffffff', s, 0.35);
    if (n.pos[1] < 12) pool(n.pos[0] * 0.92, n.pos[2], NEON[n.color], 5, 0.18);
    return { h, i, base: 0.35 };
  });
  const beacons = lay.beacons.map((b, i) => ({ s: halo(b, '#ff3030', 2.2, 0.8), i }));
  for (const s of lay.signals) halo([s[0], s[1], s[2]], s[3] === 'green' ? '#2aff8a' : s[3] === 'red' ? '#ff2a2a' : '#ffb02a', 1.4, 0.8);

  // point lights: the nearest lamps / neons to where this shot happens
  const focus = new THREE.Vector3(...(opt.lightsAt || shot.camera.keys[0].target || shot.camera.keys[0].pos || [0, 0, 0]));
  const cands = [...lay.lamps.map((l) => ({ p: l, c: l[3] === 'green' ? '#4dff9a' : '#ffc27a', k: l[3] === 'green' ? 18 : 140, d: l[3] === 'green' ? 10 : 30 })),
    ...lay.neon.map((n) => ({ p: n.pos, c: NEON[n.color], k: 45, d: 18 }))];
  cands.sort((a, b) => focus.distanceTo(new THREE.Vector3(...a.p)) - focus.distanceTo(new THREE.Vector3(...b.p)));
  for (const c of cands.slice(0, opt.pointLights ?? LK.point_lights ?? 7)) {
    const L = new THREE.PointLight(c.c, c.k, c.d, 1.6); L.position.set(c.p[0], c.p[1] - 0.6, c.p[2]); scene.add(L);
  }
  for (const r of LK.rims.slice(1)) { // extra coloured rim lights (the first is the look's rim)
    const L = new THREE.DirectionalLight(r.color, r.intensity); L.position.set(...r.dir).multiplyScalar(40); scene.add(L);
  }

  // ---------------------------------------------------------------- signs, posters, billboard (code-drawn, no text)
  for (const p of lay.panels) fx.add(signPanel(p));
  if (lay.billboard) fx.add(signPanel({ kind: 'billboard_halo', ...lay.billboard, tint: 'warm', lit: 1.3 }));

  // ---------------------------------------------------------------- rain, splashes, steam
  const rain = LK.weather === 'rain' && opt.rain !== false ? makeRain(LK.rain, U, LK.fog) : null;
  if (rain) scene.add(rain);
  const splashes = rain ? makeSplashes(LK.rain.splashes, U) : null;
  if (splashes) scene.add(splashes);
  const steam = LK.steam ? lay.steam.map((p, i) => makeSteam(p, i)) : [];
  steam.forEach((s) => scene.add(s));

  // ---------------------------------------------------------------- traffic
  const TR = { ...lay.traffic, ...(opt.traffic || {}) };
  const vehicles = [];
  if (opt.traffic !== false) {
    const r = rng((TR.seed || 3) * 71), zr = lay.traffic_z || lay.zr, span = zr[1] - zr[0]; // a car-free square limits the lanes
    const laneDefs = [{ x: lay.lanes.cars_in, dir: 1 }, { x: lay.lanes.cars_out, dir: -1 }];
    let k = 0;
    for (const ln of laneDefs) {
      const n = Math.ceil(TR.cars / 2), sp = TR.speed[0] + r() * (TR.speed[1] - TR.speed[0]);
      for (let i = 0; i < n; i++) {
        const isBus = TR.bus && ln.dir < 0 && i === 1;
        const o = await instance(isBus ? 'bus' : 'car'); prep(o);
        const col = TR.car_colors[Math.floor(r() * TR.car_colors.length)];
        o.traverse((m) => { if (m.isMesh && m.material.name.startsWith('carpaint')) { m.material = m.material.clone(); if (!isBus) m.material.color.set(col); } });
        addVehicleLights(o, isBus ? 8.05 : 3.65, isBus ? 1.3 : 1.45, isBus ? 1.4 : 1.2, SOFT, POOL);
        scene.add(o);
        vehicles.push({ o, x: ln.x + (r() - 0.5) * 0.4, dir: ln.dir, sp, off: (i / n) * span + r() * 8, span, z0: zr[0], wheels: [], k: k++ });
      }
    }
    if (TR.tram && lay.tram) {
      const o = await instance('tram'); prep(o);
      addVehicleLights(o, 14.15, 1.4, 1.2, SOFT, POOL);
      scene.add(o); vehicles.push({ o, x: lay.lanes.tram_in, dir: 1, sp: 7, off: opt.tramOffset ?? 120, span, z0: zr[0], wheels: [], k: k++ });
    }
    for (const v of vehicles) v.o.traverse((m) => { if (/^Wheel/.test(m.name)) v.wheels.push(m); });
  }

  // ---------------------------------------------------------------- birds (a small flock crossing high up)
  const birds = [];
  for (let i = 0; i < (opt.birds ?? LK.birds ?? 0); i++) {
    const b = makeBird(); scene.add(b); birds.push({ b, i });
  }

  // ---------------------------------------------------------------- per-frame
  let lights = null;
  const bulbs = [];
  return {
    lay,
    setLights(l) { lights = l; },
    addSet(set) { // event set inside the city: every emissive bulb gets a soft halo; the brightest clusters get point lights
      set.updateMatrixWorld(true);
      const pts = [];
      set.traverse((o) => {
        if (!o.isMesh || !(o.material.emissiveIntensity > 1)) return;
        const p = new THREE.Vector3(); o.getWorldPosition(p); pts.push(p);
        const h = halo([p.x, p.y, p.z], o.material.emissive.getStyle(), 1.5, 0.42); bulbs.push({ h, i: bulbs.length });
      });
      const used = [];
      for (const p of pts.sort((a, b) => b.y - a.y)) { // a few warm fill lights spread over the fair
        if (used.length >= (opt.fairLights ?? 5)) break;
        if (used.every((q) => q.distanceTo(p) > 14)) used.push(p);
      }
      for (const p of used) { const L = new THREE.PointLight('#ffb35c', 60, 26, 1.6); L.position.copy(p).y -= 0.8; scene.add(L); }
    },
    update(t, cam) {
      U.uTime.value = t;
      renderer.shadowMap.needsUpdate = true;
      if (lights) { // moon shadow box follows the action
        const f = cam.position.clone().add(new THREE.Vector3(0, 0, -14).applyQuaternion(cam.quaternion)); f.y = 0;
        lights.sun.target.position.copy(f); lights.sun.position.copy(f).add(new THREE.Vector3(...LK.moon.dir).multiplyScalar(40));
        lights.sun.target.updateMatrixWorld();
      }
      if (rain) rain.userData.update(t, cam);
      if (splashes) splashes.userData.update(t, cam);
      steam.forEach((s) => s.userData.update(t));
      neonMats.forEach((m, i) => { // steady neon with a soft buzz; one tube stutters now and then
        const stutter = i === 2 && Math.sin(t * 0.9) > 0.93 ? 0.35 + 0.65 * (Math.sin(t * 61) > 0 ? 1 : 0) : 1;
        m.emissiveIntensity = m.userData.base * (0.94 + 0.06 * Math.sin(t * 7 + i * 1.7)) * stutter;
      });
      neonHalos.forEach((n) => { n.h.material.opacity = n.base * (0.94 + 0.06 * Math.sin(t * 7 + n.i * 1.7)); });
      bulbs.forEach((b) => { b.h.material.opacity = 0.36 + 0.06 * Math.sin(t * 3 + b.i * 0.9); });
      beacons.forEach((b) => { b.s.material.opacity = 0.15 + 0.75 * Math.max(0, Math.sin(t * 2.4 + b.i * 0.7)) ** 6; });
      for (const v of vehicles) {
        const d = ((v.off + v.sp * t) % v.span + v.span) % v.span;
        const z = v.dir > 0 ? v.z0 + d : v.z0 + v.span - d;
        v.o.position.set(v.x, 0, z); v.o.rotation.y = v.dir > 0 ? 0 : Math.PI;
        v.o.position.y = 0.02 * Math.sin(t * 9 + v.k); // a little suspension life
        for (const w of v.wheels) w.rotation.x = (v.sp * t) / 0.62;
      }
      for (const { b, i } of birds) {
        const per = 26, u = ((t + i * 0.37 + 4) % per) / per;
        b.position.set(-70 + u * 140 + Math.sin(i * 2.1) * 3, 30 + Math.sin(i * 1.3) * 3 + 2 * Math.sin(u * 6 + i), -46 + Math.cos(i * 1.7) * 5 - i * 0.8);
        b.rotation.y = Math.PI / 2;
        const fl = Math.sin(t * 13 + i * 1.9) * 0.7;
        b.children[1].rotation.x = fl; b.children[2].rotation.x = -fl;
      }
    },
  };
}

// =============================================================================== materials
function facadeMaterial(base, G, WIN, U, seed) {
  const m = new THREE.MeshStandardMaterial({ color: base, roughness: 0.82, metalness: 0.0 });
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = U.uTime;
    Object.assign(sh.uniforms, { uCell: { value: G.cell }, uFloor: { value: G.floor }, uBase: { value: G.base }, uLit: { value: WIN.lit },
      uWarm: { value: C(WIN.warm) }, uCool: { value: C(WIN.cool) }, uTv: { value: C(WIN.tv) }, uUnlit: { value: C(WIN.unlit) }, uSeed: { value: seed } });
    sh.vertexShader = 'varying vec3 vWP; varying vec3 vWN;\n' + sh.vertexShader.replace('#include <worldpos_vertex>',
      '#include <worldpos_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz; vWN = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = `varying vec3 vWP; varying vec3 vWN; uniform float uTime, uCell, uFloor, uBase, uLit, uSeed;
      uniform vec3 uWarm, uCool, uTv, uUnlit;
      float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7)) + uSeed * 17.0) * 43758.5453); }
      float box2(vec2 f, vec2 a, vec2 b){ return step(a.x, f.x) * step(f.x, b.x) * step(a.y, f.y) * step(f.y, b.y); }
      ` + sh.fragmentShader
      .replace('#include <map_fragment>', `#include <map_fragment>
        vec3 wn = normalize(vWN); float winMask = 0.0; vec3 winEm = vec3(0.0);
        if (abs(wn.y) < 0.5 && vWP.y > uBase + 0.4) {
          bool sx = abs(wn.x) > 0.5;
          float u = sx ? vWP.z : vWP.x, depthC = sx ? vWP.x : vWP.z;
          vec2 cell = vec2(u / uCell, (vWP.y - uBase) / uFloor);
          vec2 id = floor(cell) + vec2(floor(depthC / 9.0) * 13.0, 0.0); vec2 f = fract(cell);
          float win = box2(f, vec2(0.2, 0.2), vec2(0.8, 0.82));
          float glass = box2(f, vec2(0.25, 0.25), vec2(0.75, 0.78));
          float frame = win * (1.0 - glass);
          float mull = glass * step(abs(f.x - 0.5), 0.014);
          float transom = glass * step(abs(f.y - 0.62), 0.012);
          float h = h21(id), h2 = h21(id + 31.7), h3 = h21(id + 77.3);
          // facade texture: faint vertical panel seams + grime towards the bottom of each floor
          diffuseColor.rgb *= 0.93 + 0.07 * step(0.04, fract(cell.x)) ;
          diffuseColor.rgb *= 1.0 - 0.12 * smoothstep(0.9, 1.0, f.y);
          vec3 frameCol = diffuseColor.rgb * 0.55 + 0.05;
          diffuseColor.rgb = mix(diffuseColor.rgb, frameCol, frame);
          if (glass > 0.5) {
            float lit = step(h, uLit);
            vec3 col = h2 < 0.62 ? uWarm : (h2 < 0.88 ? uCool : uTv);
            float tvf = h2 >= 0.88 ? 0.75 + 0.25 * sin(uTime * 11.0 + h3 * 40.0) * sin(uTime * 3.7 + h3 * 9.0) : 1.0;
            // interiors: curtains (sides darker), blinds (stripes), a lamp hot-spot, a silhouette on some
            vec2 g = vec2((f.x - 0.25) / 0.5, (f.y - 0.25) / 0.53);
            float shade = 1.0;
            if (h3 < 0.35) shade *= mix(0.35, 1.0, smoothstep(0.0, 0.28, g.x) * smoothstep(1.0, 0.72, g.x));
            else if (h3 < 0.6) shade *= 0.65 + 0.35 * step(0.45, fract(g.y * 7.0));
            shade *= 0.75 + 0.5 * exp(-8.0 * dot(g - vec2(0.3 + h * 0.4, 0.75), g - vec2(0.3 + h * 0.4, 0.75)));
            if (h3 > 0.9) shade *= 1.0 - 0.8 * box2(g, vec2(0.45, 0.0), vec2(0.62, 0.55));
            vec3 unl = uUnlit + vec3(0.03, 0.04, 0.07) * g.y; // dark glass catches a little sky
            diffuseColor.rgb = mix(unl, col * 0.2, lit);
            winEm = col * lit * shade * tvf * 1.7;
            winMask = 1.0;
          }
          diffuseColor.rgb = mix(diffuseColor.rgb, frameCol * 0.7, mull + transom);
          if (mull + transom > 0.5) winEm *= 0.0;
        }`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix(roughnessFactor, 0.12, winMask);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += winEm;');
  };
  m.customProgramCacheKey = () => 'facade' + seed.toFixed(3);
  return m;
}

function groundMaterial(base, kind, U) {
  const m = new THREE.MeshStandardMaterial({ color: base, roughness: kind === 'asphalt' ? 0.42 : 0.5, metalness: 0.0, envMapIntensity: 1.3 });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = 'varying vec3 vWP;\n' + sh.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = `varying vec3 vWP;
      float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
        return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
      ` + sh.fragmentShader
      .replace('#include <map_fragment>', `#include <map_fragment>
        float n = vn(vWP.xz * 0.15) * 0.6 + vn(vWP.xz * 0.6) * 0.4;
        float puddle = smoothstep(0.55, 0.63, vn(vWP.xz * 0.11 + 3.7));
        ${kind === 'pavement' ? `vec2 tg = fract(vWP.xz / 2.6); float seam = 1.0 - (1.0 - smoothstep(0.0, 0.035, tg.x) * smoothstep(1.0, 0.965, tg.x)) * 0.0;
        seam = smoothstep(0.0, 0.03, tg.x) * smoothstep(1.0, 0.97, tg.x) * smoothstep(0.0, 0.03, tg.y) * smoothstep(1.0, 0.97, tg.y);
        diffuseColor.rgb *= (0.75 + 0.25 * seam) * (0.9 + 0.2 * h21(floor(vWP.xz / 2.6)));` : 'diffuseColor.rgb *= 0.85 + 0.3 * n;'}
        diffuseColor.rgb *= 1.0 - 0.45 * puddle;
        float wetR = 0.0; wetR = puddle;`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix(roughnessFactor, 0.06, wetR);');
  };
  m.customProgramCacheKey = () => 'ground_' + kind;
  return m;
}

// planar reflection of the whole city on the wet street: distorted by rain ripples, smeared vertically like real wet
// asphalt, strongest in puddles and at grazing angles, faded by distance. Added on top of the street (additive).
function wetReflector(lay, W, H, LK, U, opt) {
  const [zf, zn] = lay.zr, wall = lay.wall;
  const shapes = [];
  const rect = (x0, x1, z0, z1) => { const s = new THREE.Shape(); s.moveTo(x0, -z0); s.lineTo(x1, -z0); s.lineTo(x1, -z1); s.lineTo(x0, -z1); s.closePath(); return s; };
  const main = rect(-wall, wall, zf, zn);
  for (const h of lay.holes) { const p = new THREE.Path(); p.moveTo(h[0], -h[2]); p.lineTo(h[0], -h[3]); p.lineTo(h[1], -h[3]); p.lineTo(h[1], -h[2]); p.closePath(); main.holes.push(p); }
  shapes.push(main);
  if (lay.cross) shapes.push(rect(-120, -wall, lay.cross[0], lay.cross[1]), rect(wall, 120, lay.cross[0], lay.cross[1]));
  if (lay.alley) { const a = lay.alley, s = a.side; shapes.push(rect(s > 0 ? wall : -wall - a.depth - 2, s > 0 ? wall + a.depth + 2 : -wall, a.z[0], a.z[1])); }
  const geo = mergeGeometries(shapes.map((s) => new THREE.ShapeGeometry(s)));
  const WET = LK.wet;
  const shader = {
    uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, uTime: U.uTime,
      uStrength: { value: opt.reflect ?? WET.reflect }, uPuddle: { value: WET.puddles }, uRipple: { value: WET.ripples }, uFog: { value: LK.fog.density } },
    vertexShader: `uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 vWP;
      void main(){ vUv = textureMatrix * vec4(position, 1.0); vWP = (modelMatrix * vec4(position, 1.0)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uTime, uStrength, uPuddle, uRipple, uFog; varying vec4 vUv; varying vec3 vWP;
      float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
        return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
      vec2 ripples(vec2 p){ // expanding rain rings, a few per cell, each on its own clock
        vec2 g = floor(p), acc = vec2(0.0);
        for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
          vec2 c = g + vec2(float(i), float(j)); float hh = h21(c);
          float ph = fract(uTime * (0.9 + hh * 0.6) + hh * 7.0);
          vec2 o = c + vec2(h21(c + 3.1), h21(c + 7.7)); vec2 d = p - o; float r = length(d);
          float ring = sin((r - ph * 0.9) * 38.0) * smoothstep(0.12, 0.0, abs(r - ph * 0.9)) * (1.0 - ph);
          acc += ring * d / max(r, 1e-3);
        }
        return acc; }
      void main(){
        vec3 V = cameraPosition - vWP; float dist = length(V); V /= dist;
        float puddle = smoothstep(0.55, 0.63, vn(vWP.xz * 0.11 + 3.7));
        float wet = mix(0.42, 1.0, puddle) * mix(1.0, uPuddle * 2.0, 0.0);
        vec2 rip = ripples(vWP.xz * 1.3) * uRipple * (0.4 + 0.6 * puddle);
        vec2 grain = (vec2(vn(vWP.xz * 3.0), vn(vWP.xz * 3.0 + 9.0)) - 0.5) * (1.0 - puddle);
        vec4 uv = vUv; uv.xy += (rip * 0.012 + grain * 0.02) * uv.w;
        float smear = mix(0.012, 0.003, puddle);
        vec3 c = vec3(0.0); float ws = 0.0;
        for (int k = -4; k <= 4; k++) { float w = exp(-float(k * k) / 8.0); c += texture2DProj(tDiffuse, uv + vec4(0.0, float(k) * smear * uv.w, 0.0, 0.0)).rgb * w; ws += w; }
        c /= ws;
        float fres = 0.25 + 0.75 * pow(1.0 - clamp(V.y, 0.0, 1.0), 4.0);
        float fog = exp(-pow(dist * uFog, 2.0));
        gl_FragColor = vec4(c * wet * fres * uStrength * fog, 1.0);
      }`,
  };
  const ref = new Reflector(geo, { textureWidth: Math.round(W * 0.5), textureHeight: Math.round(H * 0.5), clipBias: 0.003, shader });
  ref.rotation.x = -Math.PI / 2; ref.position.y = 0.012;
  Object.assign(ref.material, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  ref.renderOrder = 0;
  return ref;
}

function nightSky(S, U) {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: C(S.top) }, mid: { value: C(S.mid) }, hor: { value: C(S.hor) }, glow: { value: C(S.glow) }, cloud: { value: C(S.cloud) },
      cloudLit: { value: C(S.cloudLit) }, uTime: U.uTime },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform vec3 top, mid, hor, glow, cloud, cloudLit; uniform float uTime; varying vec3 vP;
      float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
        return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
      float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++){ s += a*vn(p); p *= 2.03; a *= .5; } return s; }
      void main(){
        vec3 d = normalize(vP); float h = max(d.y, 0.0);
        vec3 c = mix(hor, mid, smoothstep(0.0, 0.25, h)); c = mix(c, top, smoothstep(0.2, 0.8, h));
        c += glow * 0.35 * exp(-h * 9.0);                       // city glow on the low clouds
        vec2 uv = d.xz / (h + 0.15) * 0.9 + vec2(uTime * 0.01, 0.0);
        float n = fbm(uv * 0.8);
        float cl = smoothstep(0.35, 0.75, n);
        vec3 cc = mix(cloud, cloudLit, smoothstep(0.5, 0.9, n) * exp(-h * 2.5));
        c = mix(c, cc, cl * smoothstep(0.0, 0.08, h) * 0.85);
        gl_FragColor = vec4(c, 1.); }`,
  });
  return new THREE.Mesh(new THREE.SphereGeometry(800, 48, 24), m);
}

// =============================================================================== rain, splashes, steam
function makeRain(R, U, F) {
  const n = R.drops, S = 46, Hh = 34;
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0]), 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const seed = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { seed[i * 4] = hash(i, 1); seed[i * 4 + 1] = hash(i, 2); seed[i * 4 + 2] = hash(i, 3); seed[i * 4 + 3] = hash(i, 4); }
  g.setAttribute('seed', new THREE.InstancedBufferAttribute(seed, 4));
  g.instanceCount = n;
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { uTime: U.uTime, uCam: { value: new THREE.Vector3() }, uS: { value: S }, uH: { value: Hh }, uSpeed: { value: R.speed }, uLen: { value: R.length }, uFog: { value: F.density } },
    vertexShader: `attribute vec4 seed; uniform float uTime, uS, uH, uSpeed, uLen; uniform vec3 uCam; varying float vA; varying float vX;
      void main(){
        vec3 base = vec3(seed.x * uS - uS * 0.5, 0.0, seed.y * uS - uS * 0.5);
        vec3 p = vec3(uCam.x + mod(base.x - uCam.x + uS * 0.5, uS) - uS * 0.5, 0.0, uCam.z + mod(base.z - uCam.z + uS * 0.5, uS) - uS * 0.5);
        float y = mod(seed.z * uH - uTime * uSpeed * (0.85 + 0.3 * seed.w), uH);
        p.y = y - 2.0; p.x += (y) * 0.08;                         // a little wind slant
        vec3 side = normalize(cross(vec3(0.08, 1.0, 0.0), p - cameraPosition));
        float w = 0.03 + 0.025 * seed.w;
        vec3 pos = p + side * position.x * w + vec3(0.08, 1.0, 0.0) * position.y * uLen * (0.7 + 0.6 * seed.w);
        vec4 mv = modelViewMatrix * vec4(pos, 1.0);
        float d = -mv.z; vA = smoothstep(0.6, 2.5, d) * exp(-d * 0.035) * step(0.0, p.y); vX = position.x;
        gl_Position = projectionMatrix * mv; }`,
    fragmentShader: 'varying float vA; varying float vX; void main(){ gl_FragColor = vec4(vec3(0.66, 0.74, 0.9) * vA * 0.9 * (1.0 - abs(vX) * 1.6), 1.0); }',
  });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 6;
  mesh.userData.update = (t, cam) => m.uniforms.uCam.value.copy(cam.position);
  return mesh;
}

function makeSplashes(n, U) {
  const tex = ringTex();
  const grp = new THREE.Group(), items = [];
  for (let i = 0; i < n; i++) {
    const s = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: tex, color: '#9fb2d0', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
    s.rotation.x = -Math.PI / 2; grp.add(s); items.push(s);
  }
  grp.userData.update = (t, cam) => {
    const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion); fwd.y = 0; fwd.normalize();
    const c = cam.position.clone().addScaledVector(fwd, 12);
    items.forEach((s, i) => {
      const per = 0.45 + hash(i, 1) * 0.3, k = Math.floor((t + hash(i, 2) * per) / per), ph = ((t + hash(i, 2) * per) % per) / per;
      s.position.set(c.x + (hash(i * 13 + k, 3) - 0.5) * 30, 0.04, c.z + (hash(i * 7 + k, 4) - 0.5) * 30);
      const r = 0.1 + ph * 0.55; s.scale.set(r, r, 1); s.material.opacity = 0.55 * (1 - ph);
    });
  };
  return grp;
}

function makeSteam(p, idx) {
  const tex = puffTex(), grp = new THREE.Group(), items = [];
  for (let i = 0; i < 9; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: '#8d93a8', transparent: true, opacity: 0, depthWrite: false, fog: true }));
    grp.add(s); items.push(s);
  }
  grp.position.set(...p);
  grp.userData.update = (t) => items.forEach((s, i) => {
    const per = 3.2, ph = ((t + i * per / items.length + idx * 0.7) % per) / per;
    s.position.set(Math.sin(i * 2.3 + t * 0.6) * 0.5 + ph * 1.5, ph * 7.5, Math.cos(i * 1.7) * 0.4);
    const sc = 1.6 + ph * 4.5; s.scale.set(sc, sc, 1);
    s.material.opacity = 0.2 * Math.sin(Math.PI * ph) ** 1.5;
    s.material.rotation = i + t * 0.2;
  });
  return grp;
}

// =============================================================================== vehicles, birds
function addVehicleLights(o, front, y, dx, SOFT, POOL) {
  for (const sx of [-dx, dx]) {
    const h = new THREE.Sprite(new THREE.SpriteMaterial({ map: SOFT, color: '#fff3d0', transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
    h.position.set(sx, y, front + 0.2); h.scale.set(2.4, 2.4, 1); o.add(h);
    const tl = new THREE.Sprite(new THREE.SpriteMaterial({ map: SOFT, color: '#ff2a2a', transparent: true, opacity: 0.8, depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
    tl.position.set(sx, y + 0.05, -front - 0.2); tl.scale.set(1.5, 1.5, 1); o.add(tl);
  }
  const beam = new THREE.Mesh(new THREE.PlaneGeometry(6, 16), new THREE.MeshBasicMaterial({ map: POOL, color: '#fff0c8', transparent: true, opacity: 0.35,
    depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
  beam.rotation.x = -Math.PI / 2; beam.position.set(0, 0.05, front + 8); o.add(beam);
}

function makeBird() {
  const m = new THREE.MeshStandardMaterial({ color: '#1a1c22', roughness: 0.8 });
  const b = new THREE.Group();
  b.add(new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.3, 0.9), m));
  for (const s of [-1, 1]) {
    const w = new THREE.Group(), wm = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.06, 0.45), m);
    wm.position.x = s * 0.5; w.add(wm); b.add(w);
  }
  b.scale.setScalar(1.4);
  return b;
}

// =============================================================================== code-drawn signs (icons only, no text)
const TINT = { ...NEON, warm: '#ffb35c', cool: '#7fd0ff', pink: '#ff6ac0', green: '#3dff8a' };
function signPanel(p) {
  const [w, h] = p.size, aspect = w / h;
  const cw = Math.round(Math.min(1024, 256 * Math.max(1, aspect))), ch = Math.round(cw / aspect);
  const c = document.createElement('canvas'); c.width = cw; c.height = Math.max(32, ch);
  const g = c.getContext('2d');
  const col = TINT[p.tint] || '#ffffff';
  drawSign(g, c.width, c.height, p.kind, col);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const m = new THREE.MeshBasicMaterial({ map: tex, fog: true });
  m.color.setScalar(p.lit ?? (p.kind.startsWith('poster') || p.kind.startsWith('billboard') ? 1.1 : 1.6));
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m);
  mesh.position.set(...p.pos);
  mesh.lookAt(new THREE.Vector3(...p.pos).add(new THREE.Vector3(...p.normal)));
  return mesh;
}

function glowStroke(g, col, wpx, draw) {
  g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
  for (const [k, a] of [[3.2, 0.18], [1.8, 0.35], [1, 1]]) { g.strokeStyle = col; g.globalAlpha = a; g.lineWidth = wpx * k; g.beginPath(); draw(); g.stroke(); }
  g.globalAlpha = 1; g.strokeStyle = '#ffffff'; g.lineWidth = wpx * 0.35; g.beginPath(); draw(); g.stroke(); g.restore();
}

function icon(g, kind, x, y, s, col) {
  const lw = Math.max(2, s * 0.07);
  const st = (f) => glowStroke(g, col, lw, f);
  switch (kind) {
    case 'noodle': st(() => { g.moveTo(x - s * 0.45, y); g.arc(x, y, s * 0.45, 0, Math.PI); g.closePath(); g.moveTo(x - s * 0.1, y - s * 0.05); g.lineTo(x + s * 0.25, y - s * 0.55); g.moveTo(x + s * 0.05, y - s * 0.05); g.lineTo(x + s * 0.4, y - s * 0.5); }); break;
    case 'cup': st(() => { g.rect(x - s * 0.3, y - s * 0.3, s * 0.5, s * 0.6); g.moveTo(x + s * 0.2, y - s * 0.15); g.arc(x + s * 0.3, y, s * 0.15, -Math.PI / 2, Math.PI / 2); g.moveTo(x - s * 0.15, y - s * 0.45); g.quadraticCurveTo(x - s * 0.05, y - s * 0.6, x - s * 0.1, y - s * 0.75); }); break;
    case 'cat': st(() => { g.arc(x, y + s * 0.05, s * 0.35, 0, Math.PI * 2); g.moveTo(x - s * 0.3, y - s * 0.12); g.lineTo(x - s * 0.25, y - s * 0.5); g.lineTo(x - s * 0.08, y - s * 0.28); g.moveTo(x + s * 0.3, y - s * 0.12); g.lineTo(x + s * 0.25, y - s * 0.5); g.lineTo(x + s * 0.08, y - s * 0.28); }); break;
    case 'star': st(() => { for (let i = 0; i <= 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? s * 0.2 : s * 0.48; g.lineTo(x + r * Math.cos(a), y + r * Math.sin(a)); } }); break;
    case 'moon': st(() => { g.arc(x, y, s * 0.42, Math.PI * 0.3, Math.PI * 1.7); g.arc(x + s * 0.18, y, s * 0.32, Math.PI * 1.55, Math.PI * 0.45, true); }); break;
    case 'fish': st(() => { g.ellipse(x - s * 0.05, y, s * 0.35, s * 0.2, 0, 0, Math.PI * 2); g.moveTo(x + s * 0.3, y); g.lineTo(x + s * 0.5, y - s * 0.2); g.lineTo(x + s * 0.5, y + s * 0.2); g.closePath(); }); break;
    case 'note': st(() => { g.arc(x - s * 0.2, y + s * 0.3, s * 0.14, 0, Math.PI * 2); g.moveTo(x - s * 0.06, y + s * 0.3); g.lineTo(x - s * 0.06, y - s * 0.45); g.lineTo(x + s * 0.3, y - s * 0.3); }); break;
    case 'bolt': st(() => { g.moveTo(x + s * 0.1, y - s * 0.5); g.lineTo(x - s * 0.2, y + s * 0.05); g.lineTo(x + s * 0.05, y + s * 0.05); g.lineTo(x - s * 0.1, y + s * 0.5); g.lineTo(x + s * 0.25, y - s * 0.08); g.lineTo(x, y - s * 0.08); g.closePath(); }); break;
    case 'heart': st(() => { g.moveTo(x, y + s * 0.35); g.bezierCurveTo(x - s * 0.6, y - s * 0.05, x - s * 0.2, y - s * 0.5, x, y - s * 0.15); g.bezierCurveTo(x + s * 0.2, y - s * 0.5, x + s * 0.6, y - s * 0.05, x, y + s * 0.35); }); break;
    case 'key': st(() => { g.arc(x - s * 0.25, y, s * 0.18, 0, Math.PI * 2); g.moveTo(x - s * 0.07, y); g.lineTo(x + s * 0.45, y); g.moveTo(x + s * 0.3, y); g.lineTo(x + s * 0.3, y + s * 0.15); g.moveTo(x + s * 0.42, y); g.lineTo(x + s * 0.42, y + s * 0.12); }); break;
    case 'drop': st(() => { g.moveTo(x, y - s * 0.45); g.quadraticCurveTo(x + s * 0.4, y + s * 0.05, x, y + s * 0.4); g.quadraticCurveTo(x - s * 0.4, y + s * 0.05, x, y - s * 0.45); }); break;
    case 'leaf': st(() => { g.moveTo(x - s * 0.4, y + s * 0.3); g.quadraticCurveTo(x - s * 0.3, y - s * 0.45, x + s * 0.4, y - s * 0.35); g.quadraticCurveTo(x + s * 0.3, y + s * 0.4, x - s * 0.4, y + s * 0.3); g.lineTo(x + s * 0.2, y - s * 0.15); }); break;
    case 'arrow': st(() => { g.moveTo(x - s * 0.5, y); g.lineTo(x + s * 0.45, y); g.moveTo(x + s * 0.2, y - s * 0.25); g.lineTo(x + s * 0.45, y); g.lineTo(x + s * 0.2, y + s * 0.25); }); break;
    case 'train': st(() => { g.roundRect(x - s * 0.32, y - s * 0.42, s * 0.64, s * 0.7, s * 0.12); g.moveTo(x - s * 0.32, y); g.lineTo(x + s * 0.32, y); g.moveTo(x - s * 0.2, y + s * 0.42); g.lineTo(x - s * 0.3, y + s * 0.52); g.moveTo(x + s * 0.2, y + s * 0.42); g.lineTo(x + s * 0.3, y + s * 0.52); });
      g.fillStyle = '#ffffff'; for (const dx of [-0.16, 0.16]) { g.beginPath(); g.arc(x + s * dx, y + s * 0.15, s * 0.05, 0, Math.PI * 2); g.fill(); } break;
    default: st(() => { g.arc(x, y, s * 0.4, 0, Math.PI * 2); });
  }
}

function drawSign(g, W, H, kind, col) {
  if (kind.startsWith('poster_halo') || kind === 'billboard_halo') return drawHaloPoster(g, W, H, kind !== 'poster_halo');
  g.fillStyle = '#0d0e14'; g.fillRect(0, 0, W, H);
  const base = kind.replace(/^(blade_|roof_)/, '');
  if (kind === 'arrow_in') { // neon arrow pointing into the alley, with chaser dots
    icon(g, 'arrow', W * 0.45, H / 2, Math.min(W * 0.7, H * 1.6), col);
    for (let i = 0; i < 6; i++) { g.fillStyle = col; g.globalAlpha = 0.5 + 0.5 * (i % 2); g.beginPath(); g.arc(W * (0.12 + i * 0.15), H * 0.15, H * 0.05, 0, Math.PI * 2); g.fill(); }
    g.globalAlpha = 1; return;
  }
  if (kind === 'arrow' || kind === 'train') { g.fillStyle = kind === 'arrow' ? '#1e5a3a' : '#0d0e14'; g.fillRect(0, 0, W, H); icon(g, kind, W / 2, H / 2, Math.min(W, H) * 0.8, kind === 'arrow' ? '#e8f4ea' : col); return; }
  // shop / blade / roof sign: border tube + an icon (+ a row of abstract "glyph" dots, no letters)
  glowStroke(g, col, Math.max(2, Math.min(W, H) * 0.03), () => g.roundRect(W * 0.04, H * 0.08, W * 0.92, H * 0.84, Math.min(W, H) * 0.12));
  const vertical = H > W;
  const s = Math.min(W, H) * 0.62;
  if (vertical) { icon(g, base, W / 2, H * 0.26, s, col); for (let i = 0; i < 4; i++) icon(g, 'dot', W / 2, H * (0.5 + i * 0.12), s * 0.25, col); }
  else {
    icon(g, base, W * 0.18, H / 2, s, col);
    const n = Math.max(2, Math.floor((W * 0.6) / (H * 0.4)));
    for (let i = 0; i < n; i++) { g.fillStyle = col; g.globalAlpha = 0.85; g.beginPath(); g.roundRect(W * 0.34 + i * (W * 0.58) / n, H * 0.38, (W * 0.58) / n * 0.6, H * 0.24, H * 0.08); g.fill(); }
    g.globalAlpha = 1;
  }
}

/** The city's beloved hero on posters and the big billboard: gold glow, blocky smiling head, blonde spikes, a ring of
 *  light, a raised glowing fist, and (the tell) faint thin blue rings radiating from him. Drawn in code, no text. */
function drawHaloPoster(g, W, H, wide) {
  const gr = g.createLinearGradient(0, 0, 0, H);
  gr.addColorStop(0, '#2a1a40'); gr.addColorStop(0.55, '#a8662a'); gr.addColorStop(1, '#ffcf6a');
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const cx = W * (wide ? 0.38 : 0.5), cy = H * 0.48, s = Math.min(W, H) * (wide ? 0.42 : 0.36);
  for (let i = 1; i <= 6; i++) { g.strokeStyle = `rgba(120,190,255,${0.22 - i * 0.025})`; g.lineWidth = s * 0.02; g.beginPath(); g.arc(cx, cy, s * (0.9 + i * 0.32), 0, Math.PI * 2); g.stroke(); }
  const rad = g.createRadialGradient(cx, cy, 0, cx, cy, s * 1.4); rad.addColorStop(0, 'rgba(255,230,150,0.9)'); rad.addColorStop(1, 'rgba(255,200,80,0)');
  g.fillStyle = rad; g.fillRect(0, 0, W, H);
  g.strokeStyle = '#fff1b0'; g.lineWidth = s * 0.07; g.beginPath(); g.arc(cx, cy - s * 0.2, s * 0.72, 0, Math.PI * 2); g.stroke(); // ring of light
  g.fillStyle = '#f3efe6'; g.beginPath(); g.roundRect(cx - s * 0.75, cy + s * 0.42, s * 1.5, s * 0.9, s * 0.2); g.fill(); // shoulders (white armour)
  g.fillStyle = '#e8b443'; g.fillRect(cx - s * 0.75, cy + s * 0.62, s * 1.5, s * 0.06);
  g.fillStyle = '#f0c39e'; g.beginPath(); g.roundRect(cx - s * 0.42, cy - s * 0.55, s * 0.84, s * 0.95, s * 0.28); g.fill(); // head
  g.fillStyle = '#ffd24f'; g.beginPath(); // blonde spikes
  g.moveTo(cx - s * 0.5, cy - s * 0.25);
  for (let i = 0; i <= 6; i++) { const x = cx - s * 0.5 + i * s / 6; g.lineTo(x + s * 0.08, cy - s * (0.85 + 0.15 * (i % 2)) ); g.lineTo(x + s / 6, cy - s * 0.5); }
  g.lineTo(cx + s * 0.5, cy - s * 0.25); g.closePath(); g.fill();
  g.fillStyle = '#1b1b22'; for (const dx of [-0.16, 0.16]) { g.beginPath(); g.ellipse(cx + s * dx, cy - s * 0.12, s * 0.06, s * 0.09, 0, 0, Math.PI * 2); g.fill(); }
  g.fillStyle = '#ffffff'; for (const dx of [-0.14, 0.18]) { g.beginPath(); g.arc(cx + s * dx, cy - s * 0.16, s * 0.025, 0, Math.PI * 2); g.fill(); }
  g.strokeStyle = '#1b1b22'; g.lineWidth = s * 0.05; g.lineCap = 'round'; g.beginPath(); g.arc(cx, cy + s * 0.05, s * 0.2, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); // big smile
  if (wide) { // raised glowing fist on the right
    const fx = W * 0.72, fy = H * 0.35;
    const fr = g.createRadialGradient(fx, fy, 0, fx, fy, s * 0.8); fr.addColorStop(0, 'rgba(255,240,180,1)'); fr.addColorStop(1, 'rgba(255,200,80,0)');
    g.fillStyle = fr; g.fillRect(fx - s, fy - s, s * 2, s * 2);
    g.fillStyle = '#ffd56a'; g.beginPath(); g.roundRect(fx - s * 0.22, fy - s * 0.22, s * 0.44, s * 0.44, s * 0.1); g.fill();
    g.fillStyle = '#f3efe6'; g.fillRect(fx - s * 0.18, fy + s * 0.2, s * 0.36, H - fy);
  }
  g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(0, H * 0.9, W, H * 0.1);
  g.strokeStyle = '#ffe08a'; g.lineWidth = Math.min(W, H) * 0.02; g.strokeRect(0, 0, W, H);
}

// =============================================================================== textures
function softTex() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.2, 'rgba(255,255,255,0.55)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
}
function poolTex() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,0.9)'); r.addColorStop(0.5, 'rgba(255,255,255,0.3)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
}
function ringTex() {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  g.strokeStyle = '#fff'; g.lineWidth = 3; g.beginPath(); g.arc(32, 32, 26, 0, Math.PI * 2); g.stroke(); return new THREE.CanvasTexture(c);
}
let _puff;
function puffTex() {
  if (_puff) return _puff;
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), r = rng(3);
  for (let i = 0; i < 14; i++) {
    const x = 34 + r() * 60, y = 34 + r() * 60, rad = 18 + r() * 26;
    const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  }
  return (_puff = new THREE.CanvasTexture(c));
}
