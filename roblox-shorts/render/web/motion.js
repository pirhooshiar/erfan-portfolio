// Motion system: smooth keyframe curves, baked springs (follow-through), procedural walk/run with planted feet,
// eye darts, and an eased spline camera. Everything is deterministic in t: stateful filters are BAKED once at load
// (sampled from before t=0 to past the end), so any frame range renders identically on any worker.
import * as THREE from 'three';

const D = THREE.MathUtils.degToRad, clamp = THREE.MathUtils.clamp;
export const smooth01 = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
const backC = (s) => (x) => { // in-out back: anticipation dip before, small overshoot after (s = strength)
  const c = s * 1.525;
  return x < 0.5 ? ((2 * x) ** 2 * ((c + 1) * 2 * x - c)) / 2 : ((2 * x - 2) ** 2 * ((c + 1) * (x * 2 - 2) + c) + 2) / 2;
};
export const EASE = {
  linear: (x) => x,
  inOutSine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
  inOutQuad: (x) => (x < 0.5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2),
  outCubic: (x) => 1 - (1 - x) ** 3,
  inCubic: (x) => x ** 3,
  outQuad: (x) => 1 - (1 - x) ** 2,
  inOutCubic: (x) => (x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2),
  outBack: (x) => 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2,
  antic: backC(0.55),
  anticSoft: backC(0.3),
};

export function keyAt(keys, t) {
  let i = 0; while (i < keys.length - 1 && keys[i + 1].t <= t) i++;
  return [keys[i], keys[Math.min(i + 1, keys.length - 1)], i];
}

/** Cubic Hermite through keys [{t, <field>: number|array, cut?, stop?}]: velocity is continuous through inner keys
 *  (Catmull-Rom tangents), zero at the ends of each run (ease in / ease out), so moves never snap or stop-start.
 *  A key with `cut` starts a new run (hard jump); `stop: true` makes a key a full stop (zero velocity). */
export function hermite(keys, t, get) {
  const n = keys.length;
  if (n === 1 || t <= keys[0].t) return get(keys[0]);
  const [, , i] = keyAt(keys, t);
  if (i >= n - 1) return get(keys[n - 1]);
  const a = keys[i], b = keys[i + 1];
  if (b.cut) return get(a);
  const pa = get(a), pb = get(b), h = b.t - a.t, u = clamp((t - a.t) / h, 0, 1);
  if (b.ease === 'linear') return mix(pa, pb, u);
  const tan = (k) => { // velocity at key k
    const K = keys[k];
    if (K.stop || k === 0 || k === n - 1 || K.cut || keys[k + 1].cut) return null;
    const p0 = get(keys[k - 1]), p1 = get(keys[k + 1]);
    return sub(p1, p0, 1 / (keys[k + 1].t - keys[k - 1].t));
  };
  const ma = i === 0 || a.cut ? null : tan(i), mb = tan(i + 1);
  const u2 = u * u, u3 = u2 * u;
  const h00 = 2 * u3 - 3 * u2 + 1, h10 = u3 - 2 * u2 + u, h01 = -2 * u3 + 3 * u2, h11 = u3 - u2;
  const f = (x0, x1, m0, m1) => h00 * x0 + h10 * h * (m0 || 0) + h01 * x1 + h11 * h * (m1 || 0);
  if (Array.isArray(pa)) return pa.map((v, j) => f(v, pb[j], ma?.[j], mb?.[j]));
  return f(pa, pb, ma, mb);
}
const mix = (a, b, u) => (Array.isArray(a) ? a.map((v, j) => v + (b[j] - v) * u) : a + (b - a) * u);
const sub = (a, b, k) => (Array.isArray(a) ? a.map((v, j) => (v - b[j]) * k) : (a - b) * k);

/** Critically-damped-ish 2nd-order spring stepping x towards target (zeta < 1 overshoots = follow-through). */
function springStep(st, target, w, z, dt) {
  const a = w * w * (target - st.x) - 2 * z * w * st.v;
  st.v += a * dt; st.x += st.v * dt;
}

// ---------------------------------------------------------------- per-joint spring settings
// arms are loose (overlap/follow-through), torso firmer, legs firm (they carry the weight), head medium.
const SPR = { Torso: [15, 0.8], LeftArm: [11, 0.55], RightArm: [11.5, 0.55], LeftLeg: [17, 0.85], RightLeg: [17, 0.85], Head: [10, 0.7] };
const HZ = 120;

/**
 * Bake one actor's motion. Returns sample(t) -> { pos, heading, speed, dist, phase, gait, joints{J:[x,y,z]}, look[yaw,pitch,roll], lookTarget }
 *  spec.move  : keys [{t, pos, rotY?, stop?}] (Hermite)        spec.path : { from:[x,z], dir:[dx,dz], speed, span, offset } (walkers, wraps)
 *  spec.poses : keys [{t, pose, blend?, antic?}]               spec.look : keys [{t, yaw, pitch, roll} | {t, at:[x,y,z]}]
 *  spec.gait  : 'auto' (default when moving) | false
 */
export function bakeActor(spec, dur, POSES, JOINTS) {
  const t0 = -1.0, t1 = dur + 0.6, N = Math.ceil((t1 - t0) * HZ) + 1, dt = 1 / HZ;
  const base = spec.pos || [0, 0, 0];
  const posAt = (t) => {
    if (spec.path) {
      const p = spec.path, L = Math.hypot(p.dir[0], p.dir[1]) || 1, d = (((p.offset || 0) + p.speed * t) % p.span + p.span) % p.span;
      return [p.from[0] + (p.dir[0] / L) * d, base[1], p.from[1] + (p.dir[1] / L) * d];
    }
    if (spec.move) return hermite(spec.move, t, (k) => k.pos);
    return base;
  };
  const explicitRot = spec.move && spec.move.some((k) => k.rotY !== undefined);
  const rotAt = (t) => hermite(spec.move.filter((k) => k.rotY !== undefined), t, (k) => k.rotY);
  const poses = spec.poses || [{ t: 0, pose: 'stand' }];
  const poseTarget = (t) => { // eased cross-fade (with anticipation) between pose keys
    const [k0, , i] = keyAt(poses, t);
    const nxt = poses[i + 1];
    let p0 = POSES[k0.pose] || POSES.stand, p1 = p0, x = 0;
    if (nxt && t > k0.t - 1e-9) {
      const bl = nxt.blend ?? 0.45, ease = nxt.antic === false ? EASE.inOutCubic : nxt.antic === 'big' ? EASE.antic : EASE.anticSoft;
      x = ease(clamp((t - (nxt.t - bl)) / bl, 0, 1)); p1 = POSES[nxt.pose] || POSES.stand;
    }
    const out = {};
    for (const j of JOINTS) { const a = p0[j] || [0, 0, 0], b = p1[j] || [0, 0, 0]; out[j] = [0, 1, 2].map((c) => a[c] + (b[c] - a[c]) * x); }
    return out;
  };
  const look = spec.look || [{ t: 0, yaw: 0, pitch: 0 }];
  const posK = (t) => posAt(t);

  const S = { pos: [], head: [], speed: [], dist: [], phase: [], gait: [], joints: {}, look: [], feet: [] };
  // feet: forward offsets (studs, along the heading) of each shoe from its hip. A stance foot is PLANTED: its world
  // point is fixed, so its offset is recomputed from the moving hip every sample (no skating, even while speeding up,
  // slowing down or turning). A swing foot eases from where it lifted off to the next landing point.
  const ft = [{ plant: null, lift: 0, x: 0 }, { plant: null, lift: 0, x: 0 }];
  const fwdOf = (hd) => [Math.sin((hd * Math.PI) / 180), Math.cos((hd * Math.PI) / 180)];
  for (const j of JOINTS) S.joints[j] = [];
  let heading = spec.rotY || 0, hv = 0, dist = 0, phase = spec.phase0 ?? ((spec.phase || 0) % 1), gaitW = { x: 0, v: 0 };
  const js = {}; for (const j of JOINTS) js[j] = [0, 1, 2].map(() => ({ x: 0, v: 0 }));
  const ls = [0, 1, 2].map(() => ({ x: 0, v: 0 }));
  let prev = posK(t0);
  const wantsGait = spec.gait !== false && (spec.move || spec.path);
  for (let k = 0; k < N; k++) {
    const t = t0 + k * dt, p = posK(t);
    let dx = p[0] - prev[0], dz = p[2] - prev[2], step = Math.hypot(dx, dz);
    const wrapped = step > 1.0;
    if (wrapped) { dx = dz = 0; step = spec.path ? spec.path.speed * dt : 0; } // walker wrap: not a real move
    const sp = step / dt;
    // heading: explicit keys, else spring towards the direction of travel
    if (explicitRot) heading = rotAt(t);
    else if (wantsGait) {
      if (sp > 0.25) {
        const tgt = (Math.atan2(dx, dz) * 180) / Math.PI;
        let d = ((tgt - heading + 540) % 360) - 180;
        const acc = 9 * 9 * d - 2 * 0.95 * 9 * hv; hv += acc * dt; heading += hv * dt;
      } else { hv *= 0.9; heading += hv * dt; }
    }
    dist += step;
    const gw = wantsGait ? smooth01(0.2, 1.4, sp) : 0;
    springStep(gaitW, gw, 9, 0.9, dt);
    const stride = strideFor(Math.max(sp, 2.5));
    const prevPh = phase;
    if (sp > 0.45) phase += step / (2 * stride);
    else if (wantsGait && ((phase * 2) % 1) > 1e-3) { // stopping: finish the current step, then stand on both feet
      const nxt = Math.floor(phase * 2 + 1) / 2;
      phase = Math.min(nxt, phase + 1.6 * dt);
    }
    const fw = fwdOf(heading);
    for (let s2 = 0; s2 < 2; s2++) {
      const F = ft[s2], u = (((phase + s2 * 0.5) % 1) + 1) % 1, u0 = (((prevPh + s2 * 0.5) % 1) + 1) % 1;
      const stance = u < 0.5;
      if (stance) {
        if (!F.plant || wrapped || u0 >= 0.5 && u < u0) F.plant = [p[0] + fw[0] * F.x, p[2] + fw[1] * F.x]; // touch-down: plant where it is
        F.x = (F.plant[0] - p[0]) * fw[0] + (F.plant[1] - p[2]) * fw[1];
      } else {
        if (F.plant) { F.liftW = F.plant; F.plant = null; }
        if (wrapped || !F.liftW) F.liftW = [p[0] + fw[0] * F.x, p[2] + fw[1] * F.x]; // swing eases in WORLD space: leaves the ground at rest, lands at rest
        const s = (u - 0.5) / 0.5, e = s * s * (3 - 2 * s);
        const land = (stride / 2) * clamp(gw * 1.2, 0, 1); // slowing down: land under the hip
        const ahead = (1 - u) * 2 * stride * clamp(gw * 1.2, 0, 1) + land; // where the hip will be at touch-down, plus the landing offset
        const L0 = F.liftW || [p[0] + fw[0] * F.x, p[2] + fw[1] * F.x], L1 = [p[0] + fw[0] * ahead, p[2] + fw[1] * ahead];
        const W = [L0[0] + (L1[0] - L0[0]) * e, L0[1] + (L1[1] - L0[1]) * e];
        F.x = (W[0] - p[0]) * fw[0] + (W[1] - p[2]) * fw[1];
      }
      F.x = clamp(F.x, -1.6, 1.6);
    }
    S.feet.push([ft[0].x, ft[1].x]);
    // pose springs
    const tgt = poseTarget(t);
    for (const j of JOINTS) for (let c = 0; c < 3; c++) {
      const st = js[j][c];
      if (k === 0) st.x = tgt[j][c]; else springStep(st, tgt[j][c], SPR[j][0], SPR[j][1], dt);
    }
    // head look (yaw/pitch/roll) or look-at a world point
    const lk = lookTarget(look, t, p, heading, spec);
    for (let c = 0; c < 3; c++) { if (k === 0) ls[c].x = lk[c]; else springStep(ls[c], lk[c], SPR.Head[0], SPR.Head[1], dt); }
    S.pos.push(p); S.head.push(heading); S.speed.push(sp); S.dist.push(dist); S.phase.push(phase); S.gait.push(clamp(gaitW.x, 0, 1));
    for (const j of JOINTS) S.joints[j].push(js[j].map((s) => s.x));
    S.look.push([ls[0].x, ls[1].x, ls[2].x, lk[0], lk[1]]);
    prev = p;
  }
  const lerpArr = (A, i, u) => (Array.isArray(A[i]) ? A[i].map((v, c) => v + (A[i + 1][c] - v) * u) : A[i] + (A[i + 1] - A[i]) * u);
  return {
    sample(t) {
      const f = clamp((t - t0) * HZ, 0, N - 1.001), i = Math.floor(f), u = f - i;
      const joints = {}; for (const j of JOINTS) joints[j] = lerpArr(S.joints[j], i, u);
      // position: evaluate exactly (walkers wrap; lerp would smear the wrap)
      return { pos: posK(t), heading: lerpArr(S.head, i, u), speed: lerpArr(S.speed, i, u), dist: lerpArr(S.dist, i, u),
        phase: lerpArr(S.phase, i, u), gait: lerpArr(S.gait, i, u), joints, look: lerpArr(S.look, i, u), feet: lerpArr(S.feet, i, u) };
    },
  };
}

export const strideFor = (v) => clamp(1.15 + 0.14 * v, 1.2, 2.7); // studs per step (leg length 2)

function lookTarget(look, t, p, heading, spec) {
  // keys either give yaw/pitch (relative to the body) or `at` (a world point, converted to body-relative yaw/pitch)
  const val = (k) => {
    if (!k.at) return [k.yaw || 0, k.pitch || 0, k.roll || 0];
    const hy = p[1] + 4.6 * (spec.scale || 1) * (spec.assetScale || 0.95);
    const dx = k.at[0] - p[0], dy = k.at[1] - hy, dz = k.at[2] - p[2];
    let yaw = (Math.atan2(dx, dz) * 180) / Math.PI - heading; yaw = ((yaw + 540) % 360) - 180;
    const pitch = -(Math.atan2(dy, Math.hypot(dx, dz)) * 180) / Math.PI; // +pitch looks down
    return [clamp(yaw, -70, 70), clamp(pitch, -50, 40), k.roll || 0];
  };
  const [a, b, i] = keyAt(look, t);
  if (a === b || t <= a.t) return val(a);
  const bl = b.blend ?? Math.min(0.5, b.t - a.t);
  const u = (EASE[b.ease] || EASE.inOutSine)(clamp((t - (b.t - bl)) / bl, 0, 1));
  return mix(val(a), val(b), u);
}

// ---------------------------------------------------------------- walk / run cycle with planted feet
// R6 leg: hip pivot 2 studs above the sole. A foot in stance moves back under the hip at exactly ground speed
// (x linear in distance), so it stays planted; the swing foot eases forward. Hip height follows the stance leg
// (lowest shoe corner touches y=0), so feet never sink into the floor.
const LEG = 2.0, TOE = 0.74, HEEL = 0.56; // hip-to-sole; shoe tip/heel reach (chunky soles included)
const hipFor = (th) => LEG * Math.cos(th) + (th > 0 ? HEEL : TOE) * Math.abs(Math.sin(th));
/** feet: [left, right] forward offsets of each shoe from its hip (baked, planted). */
export function gaitPose(phase, speed, feet) {
  const ang = (x) => Math.asin(clamp(x / LEG, -0.95, 0.95));
  const aL = ang(feet[0]), aR = ang(feet[1]);
  const uL = ((phase % 1) + 1) % 1, stL = uL < 0.5;
  const stance = stL ? aL : aR;
  const bob = hipFor(stance) - LEG; // the stance shoe's lowest corner touches y = 0
  const swingU = stL ? (uL + 0.5) % 1 : uL; // swing leg progress 0.5..1
  const lift = Math.min(1, 1.8 * Math.sin(Math.PI * clamp((swingU - 0.5) / 0.5, 0, 1))); // quick heel-off / late touch-down: the swing shoe never drags // swing leg tucks up (fake knee) so it clears the floor
  const run = smooth01(6, 10, speed);
  return { L: aL, R: aR, bob, run, liftL: stL ? 0 : lift, liftR: stL ? lift : 0, lean: 2.5 + 0.9 * Math.min(speed, 8) + run * 6, armAmp: 0.85 + run * 0.7,
    twist: 4 * Math.sin(2 * Math.PI * phase) * smooth01(0.3, 1.5, speed), sway: 1.4 * Math.sin(2 * Math.PI * phase + Math.PI / 2) * smooth01(0.3, 1.5, speed) };
}

// ---------------------------------------------------------------- eyes: quick saccades between held gazes
export function eyeDart(t, seed) {
  const seg = 0.9 + (seed % 1) * 0.9, k = Math.floor((t + seed * 3.1) / seg), u = (t + seed * 3.1) / seg - k;
  const h = (n, s) => { const v = Math.sin(n * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
  const at = (n) => (h(n, seed) < 0.55 ? [0, 0] : [Math.round((h(n, seed + 1) - 0.5) * 12), Math.round((h(n, seed + 2) - 0.5) * 5)]);
  const a = at(k - 1), b = at(k), s = smooth01(0, 0.06 / seg, u); // ~60 ms saccade
  return [Math.round(a[0] + (b[0] - a[0]) * s), Math.round(a[1] + (b[1] - a[1]) * s)];
}

// ---------------------------------------------------------------- camera: eased spline + angular handheld
export function noise1(t, s) { return Math.sin(t * 1.31 + s) * 0.5 + Math.sin(t * 2.17 + s * 2.3) * 0.3 + Math.sin(t * 3.73 + s * 4.1) * 0.2; }
