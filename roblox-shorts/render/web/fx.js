// Effects painted in code: gold sparkles, hero glow halo, gray "boo" puffs, gray-drain / glow shader
// patch for every actor material, and the glove's tiny counter screen (7-segment digits, no words).
import * as THREE from 'three';

const sprite = (draw, size = 128) => {
  const c = document.createElement('canvas'); c.width = c.height = size;
  draw(c.getContext('2d'), size);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const GLINT = sprite((g, s) => {
  const r = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.15, 'rgba(255,240,190,0.9)'); r.addColorStop(1, 'rgba(255,200,80,0)');
  g.fillStyle = r; g.fillRect(0, 0, s, s);
  g.fillStyle = 'rgba(255,255,240,1)';
  for (const rot of [0, Math.PI / 2]) { g.save(); g.translate(s / 2, s / 2); g.rotate(rot); g.beginPath(); g.moveTo(-s / 2, 0); g.quadraticCurveTo(0, -3, s / 2, 0); g.quadraticCurveTo(0, 3, -s / 2, 0); g.fill(); g.restore(); }
});
const SOFT = sprite((g, s) => {
  const r = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.4, 'rgba(255,255,255,0.45)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, s, s);
});
const PUFF = sprite((g, s) => {
  g.fillStyle = '#ffffff';
  for (const [x, y, r] of [[0.35, 0.58, 0.22], [0.6, 0.55, 0.25], [0.48, 0.4, 0.24], [0.7, 0.66, 0.16], [0.28, 0.68, 0.15]]) { g.beginPath(); g.arc(x * s, y * s, r * s, 0, Math.PI * 2); g.fill(); }
}, 256);

const hash = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };

/** Sparkles around a body: rising glints, deterministic in t. */
export function makeSparkles(color = '#ffd34d', n = 70) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  const m = new THREE.PointsMaterial({ map: GLINT, size: 0.55, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true });
  const pts = new THREE.Points(geo, m); pts.frustumCulled = false; pts.renderOrder = 5;
  pts.userData.update = (t, amount, h = 6) => {
    const p = geo.attributes.position.array, k = Math.max(0, Math.min(1, amount));
    for (let i = 0; i < n; i++) {
      const life = 1.4 + hash(i, 1), ph = ((t + hash(i, 2) * life) % life) / life;
      const a = hash(i, 3) * Math.PI * 2 + t * 0.6, r = 1.4 + hash(i, 4) * 1.1;
      const on = i < n * k;
      p[i * 3] = Math.cos(a) * r; p[i * 3 + 1] = on ? 0.3 + ph * h : -999; p[i * 3 + 2] = Math.sin(a) * r * 0.7;
    }
    geo.attributes.position.needsUpdate = true;
    m.size = 0.35 + 0.35 * Math.abs(Math.sin(t * 9));
    m.opacity = k > 0 ? 1 : 0;
  };
  return pts;
}

/** Soft additive glow behind a character (hero aura). */
export function makeHalo(color = '#ffc93a', size = 9) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SOFT, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.5 }));
  s.scale.set(size * 0.75, size, 1); s.position.set(0, 3.3, -0.6); s.renderOrder = 1;
  return s;
}

/** Gray boo puffs rising from a spot (no text). */
export function makePuffs(n = 6, color = '#8d8f96') {
  const grp = new THREE.Group();
  for (let i = 0; i < n; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: PUFF, color, transparent: true, depthWrite: false, opacity: 0 }));
    grp.add(s);
  }
  grp.userData.update = (t, t0) => {
    grp.children.forEach((s, i) => {
      const life = 1.1, st = t0 + i * 0.18 + hash(i, 9) * 0.1, ph = t < st ? -1 : ((t - st) % 1.3) / life;
      if (ph < 0 || ph > 1) { s.material.opacity = 0; return; }
      s.position.set((hash(i, 5) - 0.5) * 1.6, ph * 2.2, (hash(i, 6) - 0.5) * 0.6);
      const k = 0.6 + ph * 1.1; s.scale.set(k * 1.4, k, 1);
      s.material.opacity = 0.85 * Math.sin(Math.PI * Math.min(1, ph * 1.2));
    });
  };
  return grp;
}

/** Patch a standard material so it can be drained to gray (boos) or lit gold (cheers) per actor. */
export function patchMaterial(m, U) {
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uGray = U.gray; sh.uniforms.uGlow = U.glow; sh.uniforms.uGlowCol = U.glowCol;
    sh.fragmentShader = 'uniform float uGray; uniform float uGlow; uniform vec3 uGlowCol;\n' + sh.fragmentShader
      .replace('#include <map_fragment>', `#include <map_fragment>
        float lum = dot(diffuseColor.rgb, vec3(0.299, 0.587, 0.114));
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(lum * 0.78 + 0.05), uGray);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        float fres = pow(1.0 - abs(dot(normalize(vNormal), normalize(vViewPosition))), 2.0);
        totalEmissiveRadiance += uGlowCol * uGlow * 1.6 * fres;`);
  };
  m.customProgramCacheKey = () => 'graydrain';
}

/** Glove counter: 7-segment digits on a tiny screen. Returns { mesh, set(value) }. */
export function makeCounter(w = 0.56, h = 0.26) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 112;
  const g = c.getContext('2d');
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
  const SEG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg' };
  let last = null;
  const set = (v) => {
    const s = String(Math.max(0, Math.round(v))).padStart(4, '0');
    if (s === last) return; last = s;
    g.fillStyle = '#071a10'; g.fillRect(0, 0, 256, 112);
    g.fillStyle = 'rgba(80,255,150,0.07)'; for (let y = 0; y < 112; y += 4) g.fillRect(0, y, 256, 2);
    const dw = 50, dh = 80, x0 = 18, y0 = 16, th = 9;
    [...s].forEach((d, i) => {
      const x = x0 + i * (dw + 10);
      const segs = { a: [x + 4, y0, dw - 8, th], d: [x + 4, y0 + dh - th, dw - 8, th], g: [x + 4, y0 + dh / 2 - th / 2, dw - 8, th],
        f: [x, y0 + 3, th, dh / 2 - 4], b: [x + dw - th, y0 + 3, th, dh / 2 - 4], e: [x, y0 + dh / 2 + 1, th, dh / 2 - 4], c: [x + dw - th, y0 + dh / 2 + 1, th, dh / 2 - 4] };
      for (const k in segs) { g.fillStyle = SEG[d].includes(k) ? '#7dffb0' : 'rgba(125,255,176,0.08)'; g.fillRect(...segs[k]); }
    });
    tex.needsUpdate = true;
  };
  set(0);
  return { mesh, set };
}

/** One-shot puff burst (cotton-candy crash, dust): soft blobs fly out from a point, grow and fade. */
export function makeBurst({ t = 0, pos = [0, 0, 0], color = '#ff9ccf', n = 18, size = 1.6, spread = 3.5, life = 1.1 }) {
  const grp = new THREE.Group(); grp.position.set(...pos);
  const parts = [];
  for (let i = 0; i < n; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: PUFF, color, transparent: true, depthWrite: false, opacity: 0 }));
    const a = hash(i, 3) * Math.PI * 2, e = hash(i, 4) * 1.2 - 0.2;
    parts.push({ s, dir: new THREE.Vector3(Math.cos(a) * Math.cos(e), Math.sin(e) + 0.25, Math.sin(a) * Math.cos(e)), sp: 0.5 + hash(i, 7) });
    grp.add(s);
  }
  grp.userData.update = (time) => {
    const ph = (time - t) / life;
    for (const p of parts) {
      if (ph < 0 || ph > 1.6) { p.s.material.opacity = 0; continue; }
      const k = 1 - Math.pow(1 - Math.min(ph, 1), 3);
      p.s.position.copy(p.dir).multiplyScalar(k * spread * p.sp);
      const sc = size * (0.5 + k * 0.9); p.s.scale.set(sc, sc, 1);
      p.s.material.opacity = 0.95 * (ph < 0.6 ? 1 : Math.max(0, 1 - (ph - 0.6)));
    }
  };
  return grp;
}

// ---------------------------------------------------------------- lead power looks (all code-drawn, deterministic in t)
const STREAK = sprite((g, s) => { // soft vertical flame streak
  const r = g.createLinearGradient(0, s, 0, 0);
  r.addColorStop(0, 'rgba(255,255,255,0)'); r.addColorStop(0.35, 'rgba(255,255,255,0.9)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.beginPath(); g.ellipse(s / 2, s / 2, s * 0.16, s * 0.5, 0, 0, Math.PI * 2); g.fill();
});
const RINGTEX = sprite((g, s) => { // thin glowing ring (for the hum / ripples), drawn flat
  for (const [w, a] of [[10, 0.15], [5, 0.4], [2, 1]]) { g.strokeStyle = `rgba(255,255,255,${a})`; g.lineWidth = w; g.beginPath(); g.arc(s / 2, s / 2, s * 0.42, 0, Math.PI * 2); g.stroke(); }
}, 256);
const add = (map, color, opacity = 0) => new THREE.SpriteMaterial({ map, color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending });

/** Aura: pulsing soft glow behind the body + flame streaks licking upward. amount 0..1. */
export function makeAura(root, color = '#ffd34d', scale = 1) {
  const grp = new THREE.Group();
  const glow = new THREE.Sprite(add(SOFT, color)); glow.scale.set(7 * scale, 9 * scale, 1); glow.position.set(0, 3.2, -0.5); grp.add(glow);
  const core = new THREE.Sprite(add(SOFT, '#ffffff')); core.scale.set(3.2 * scale, 5.5 * scale, 1); core.position.set(0, 3.2, -0.7); grp.add(core);
  const fl = [];
  for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(add(STREAK, color)); grp.add(s); fl.push(s); }
  grp.renderOrder = 1;
  grp.userData.update = (t, k) => {
    const pulse = 0.85 + 0.15 * Math.sin(t * 5.3);
    glow.material.opacity = 0.42 * k * pulse; core.material.opacity = 0.12 * k * pulse;
    fl.forEach((s, i) => {
      const life = 0.7 + hash(i, 1) * 0.5, ph = ((t + hash(i, 2) * life) % life) / life;
      const a = hash(i, 3) * Math.PI * 2, r = (1.3 + hash(i, 4) * 0.6) * scale;
      s.position.set(Math.cos(a) * r, (0.6 + ph * 5.2) * scale, Math.sin(a) * r * 0.5 - 0.3);
      s.scale.set(0.5 * scale, (1.4 + hash(i, 5)) * scale * (1 - ph * 0.5), 1);
      s.material.opacity = k * 0.55 * Math.sin(Math.PI * ph);
    });
  };
  return grp;
}

/** Particles around a lead. mode: rise (gold motes), water (teal droplets spiralling up), memory (slow drifting motes). */
export function makeEmbers(color = '#ffd34d', mode = 'rise', n = 46) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  const m = new THREE.PointsMaterial({ map: mode === 'rise' ? GLINT : SOFT, size: mode === 'water' ? 0.32 : 0.42, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const pts = new THREE.Points(geo, m); pts.frustumCulled = false; pts.renderOrder = 5;
  pts.userData.update = (t, k) => {
    const p = geo.attributes.position.array;
    for (let i = 0; i < n; i++) {
      const life = (mode === 'memory' ? 3 : 1.6) + hash(i, 1), ph = ((t + hash(i, 2) * life) % life) / life;
      const on = i < n * Math.min(1, k);
      let x, y, z;
      if (mode === 'water') { const a = hash(i, 3) * 6.28 + ph * 5, r = 1.2 + 0.8 * (1 - ph); x = Math.cos(a) * r; z = Math.sin(a) * r * 0.8; y = ph * 6; }
      else if (mode === 'memory') { const a = hash(i, 3) * 6.28 + t * 0.3; x = Math.cos(a) * (1.6 + hash(i, 4)); z = Math.sin(a) * 1.2; y = 1 + hash(i, 5) * 5 + Math.sin(t + i) * 0.3; }
      else { const a = hash(i, 3) * 6.28 + t * 0.6, r = 1.3 + hash(i, 4); x = Math.cos(a) * r; z = Math.sin(a) * r * 0.7; y = 0.3 + ph * 6.5; }
      p[i * 3] = x; p[i * 3 + 1] = on ? y : -999; p[i * 3 + 2] = z;
    }
    geo.attributes.position.needsUpdate = true;
    m.opacity = Math.min(1, k) * (mode === 'memory' ? 0.7 : 1);
  };
  return pts;
}

/** A floating ring of light behind the head (Halo's crown): slow spin, glow. Child of the Head. */
export function makeRing(color = '#ffd56a') {
  const grp = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0, toneMapped: false, depthWrite: false });
  mat.color.multiplyScalar(2.2);
  const tor = new THREE.Mesh(new THREE.TorusGeometry(1.05, 0.07, 10, 72), mat); grp.add(tor);
  const inner = new THREE.Mesh(new THREE.TorusGeometry(0.86, 0.025, 6, 64), mat); grp.add(inner);
  const glow = new THREE.Sprite(add(RINGTEX, color)); glow.scale.set(3, 3, 1); grp.add(glow);
  grp.position.set(0, 0.85, -0.85);
  grp.userData.update = (t, k) => {
    mat.opacity = k; glow.material.opacity = 0.7 * k;
    tor.rotation.z = t * 0.6; inner.rotation.z = -t * 0.9;
    grp.position.y = 0.85 + 0.05 * Math.sin(t * 2.1);
  };
  return grp;
}

/** The hum: thin rings pulsing out from a character (flat on the ground and around the head). */
export function makeHum(color = '#6fb8ff', n = 4) {
  const grp = new THREE.Group(), rings = [];
  for (let i = 0; i < n * 2; i++) {
    const m = new THREE.MeshBasicMaterial({ map: RINGTEX, color, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false });
    const r = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m);
    r.rotation.x = -Math.PI / 2; r.position.y = i < n ? 0.06 : 5.4; grp.add(r); rings.push(r);
  }
  grp.userData.update = (t, k) => rings.forEach((r, i) => {
    const per = 1.6, ph = ((t + (i % n) / n * per) % per) / per, R = 1 + ph * (i < n ? 14 : 6);
    r.scale.set(R * 2, R * 2, 1); r.material.opacity = k * 0.8 * (1 - ph) * Math.min(1, ph * 6);
  });
  return grp;
}
