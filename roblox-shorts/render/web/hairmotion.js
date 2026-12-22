// Secondary hair motion for clump hair (blender/hair_clump.py): the loose locks ("HairCFlow", origin = head centre)
// lag the head through a damped spring, so hair bounces a little on head turns, jumps, landings and stops.
//
// Deterministic: the whole shot is pre-simulated once when the stage is built (head pose sampled at 60 Hz from the
// actor's own animation, spring sub-stepped at 240 Hz), so sample(t) is a pure function of t: every render chunk and
// the Blender bake (which replays each node's local matrix, blender/eevee_shot.py) see the same hair.
//
// Subtle and clip-free by construction: the locks only ROTATE about the head centre (they slide round the head, never
// into the face), at most ~3.5 deg pitch/roll and ~4.5 deg yaw, soft-clamped, plus <= 0.03 studs of vertical bounce.
// Opt out per shot ("hairMotion": false) or per actor ("hairMotion": false).
import * as THREE from 'three';

const HZ = 60, SUB = 4;
const W = 2 * Math.PI * 3.0, ZETA = 0.36;            // ~3 Hz, a couple of visible wobbles then still
const K = W * W, C = 2 * ZETA * W;
const G_ANG = 0.6, G_LIN = 1.25, G_VERT = 0.3;       // response to angular accel, horizontal accel, vertical accel
const LIM = [3.5, 4.5, 3.5].map(THREE.MathUtils.degToRad), LIM_Y = 0.03;
const soft = (x, l) => l * Math.tanh(x / l);

export function flowNodes(A) {
  const out = [];
  A.parts.Head?.traverse((o) => { if (/^HairCFlow/.test(o.name)) out.push(o); });
  return out;
}

/** Pre-simulate one actor; returns { apply(t) } or null when it has no loose locks. */
export function bakeHair(A, dur, animateActor) {
  const nodes = flowNodes(A);
  if (!nodes.length || A.spec.hairMotion === false || A.spec.crowd) return null;
  for (const n of nodes) n.userData.hairRest = { p: n.position.clone(), q: n.quaternion.clone() };
  const head = A.parts.Head, ref = nodes[0];
  const t0 = -1.0, t1 = dur + 0.6, N = Math.ceil((t1 - t0) * HZ) + 1;
  const Q = [], P = [];
  const q = new THREE.Quaternion(), p = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    animateActor(A, t0 + i / HZ);
    A.root.updateMatrixWorld(true);
    head.getWorldQuaternion(q); ref.getWorldPosition(p);
    Q.push(q.clone()); P.push(p.clone());
  }
  // head-local angular velocity, angular accel, linear accel
  const om = [], dq = new THREE.Quaternion(), ax = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const a = Q[Math.max(0, i - 1)], b = Q[Math.min(N - 1, i + 1)], span = (Math.min(N - 1, i + 1) - Math.max(0, i - 1)) / HZ;
    dq.copy(a).invert().multiply(b); if (dq.w < 0) { dq.x = -dq.x; dq.y = -dq.y; dq.z = -dq.z; dq.w = -dq.w; }
    const ang = 2 * Math.acos(Math.min(1, dq.w)), s = Math.sqrt(Math.max(1e-12, 1 - dq.w * dq.w));
    ax.set(dq.x / s, dq.y / s, dq.z / s).multiplyScalar(ang / span);
    om.push(ang > 1e-7 ? ax.clone() : new THREE.Vector3());
  }
  const r = new THREE.Vector3(), rv = new THREE.Vector3(), out = new Float32Array(N * 4);
  let y = 0, yv = 0;
  const alpha = new THREE.Vector3(), acc = new THREE.Vector3(), inv = new THREE.Quaternion(), drive = new THREE.Vector3();
  for (let i = 0; i < N; i++) {
    const i0 = Math.max(0, i - 1), i1 = Math.min(N - 1, i + 1), span = (i1 - i0) / HZ;
    alpha.copy(om[i1]).sub(om[i0]).divideScalar(span);
    acc.copy(P[i1]).sub(P[i]).sub(P[i]).add(P[i0]).multiplyScalar(HZ * HZ);           // world accel (central diff)
    if (i === 0 || i === N - 1) acc.set(0, 0, 0);
    acc.applyQuaternion(inv.copy(Q[i]).invert());                                       // -> head local (y up, +z = face)
    // drive: the locks resist the head's angular acceleration and trail behind its linear acceleration (pendulum)
    drive.set(-G_ANG * alpha.x + G_LIN * acc.z, -G_ANG * alpha.y, -G_ANG * alpha.z - G_LIN * acc.x);
    const dv = -G_VERT * acc.y;
    for (let k = 0; k < SUB; k++) {
      const dt = 1 / (HZ * SUB);
      rv.x += (drive.x - K * r.x - C * rv.x) * dt; rv.y += (drive.y - K * r.y - C * rv.y) * dt; rv.z += (drive.z - K * r.z - C * rv.z) * dt;
      r.addScaledVector(rv, dt);
      yv += (dv - K * y - C * yv) * dt; y += yv * dt;
    }
    out[i * 4] = soft(r.x, LIM[0]); out[i * 4 + 1] = soft(r.y, LIM[1]); out[i * 4 + 2] = soft(r.z, LIM[2]); out[i * 4 + 3] = soft(y, LIM_Y);
  }
  animateActor(A, 0); A.root.updateMatrixWorld(true);
  const sc = head.getWorldScale(new THREE.Vector3()).y || 1;                            // bounce is in world studs
  const e = new THREE.Euler(), dqq = new THREE.Quaternion();
  return {
    sample(t) {
      const f = THREE.MathUtils.clamp((t - t0) * HZ, 0, N - 1.001), i = Math.floor(f), u = f - i;
      return [0, 1, 2, 3].map((c) => out[i * 4 + c] + (out[(i + 1) * 4 + c] - out[i * 4 + c]) * u);
    },
    apply(t) {
      const [rx, ry, rz, dy] = this.sample(t);
      for (const n of nodes) {
        const R = n.userData.hairRest;
        n.quaternion.copy(R.q).multiply(dqq.setFromEuler(e.set(rx, ry, rz)));
        n.position.copy(R.p); n.position.y += dy / sc;
      }
    },
  };
}
