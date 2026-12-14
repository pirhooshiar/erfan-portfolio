// Swing Lab: hit a ball off a tee to feel how hard the phone thinks you swung.
import { makeStage, makeAthlete, mat } from '../engine.js';

export default class Practice {
  constructor(api) {
    this.api = api; const { THREE } = api;
    Object.assign(this, makeStage());
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), mat(0x5cc96b));
    ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; this.scene.add(ground);
    for (let i = 1; i <= 6; i++) {
      const ring = new THREE.Mesh(new THREE.RingGeometry(i * 15 - 0.4, i * 15, 64), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.6 }));
      ring.rotation.x = -Math.PI / 2; ring.position.y = 0.01; this.scene.add(ring);
    }
    this.me = makeAthlete(); this.me.position.set(-0.6, 0, 0); this.me.rotation.y = -Math.PI / 2; this.scene.add(this.me);
    this.ball = new THREE.Mesh(new THREE.SphereGeometry(0.11, 24, 16), mat(0xffffff, { roughness: 0.3 }));
    this.ball.castShadow = true; this.scene.add(this.ball);
    this.tee = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.9), mat(0xff8a3c)); this.tee.position.y = 0.45; this.scene.add(this.tee);
    this.camera.position.set(-3.5, 2.2, 5); this.camera.lookAt(0, 1, -4);
    this.best = 0; this.reset();
    api.hud.top.innerHTML = `<div class="scorebox">Swing Lab <span class="big" id="pwr">0</span> power · best <b id="best">0</b></div>`;
    api.setHint('Swing your phone like a bat. Harder swing = longer hit.', 'swing');
    this.swingT = 0;
  }
  reset() { this.ball.position.set(0, 1.0, 0); this.v = null; this.landed = false; }
  onSwing(pl, s) {
    if (this.v) return;
    const { sfx } = this.api;
    this.swingT = 0.35;
    const p = s.p, speed = 8 + p * 38;
    const ang = 0.35 + Math.random() * 0.15;
    this.v = new this.api.THREE.Vector3(Math.sin(s.tw * 0.4) * speed * 0.3, Math.sin(ang) * speed, -Math.cos(ang) * speed);
    sfx.crack(); sfx.whoosh(p); this.api.rumble(pl.slot, 60);
    document.getElementById('pwr').textContent = Math.round(p * 100);
    this.lastP = p;
  }
  update(dt) {
    const arm = this.me.userData.armR;
    if (this.swingT > 0) { this.swingT -= dt; arm.rotation.x = -Math.PI * (1 - this.swingT / 0.35) * 0.9; }
    else arm.rotation.x += (0 - arm.rotation.x) * 0.1;
    if (this.v) {
      this.v.y -= 9.8 * dt;
      this.ball.position.addScaledVector(this.v, dt);
      if (this.ball.position.y < 0.11) {
        this.ball.position.y = 0.11; this.v.y *= -0.4; this.v.x *= 0.7; this.v.z *= 0.7;
        if (!this.landed) {
          this.landed = true;
          const d = Math.round(Math.hypot(this.ball.position.x, this.ball.position.z));
          if (d > this.best) { this.best = d; document.getElementById('best').textContent = this.best + ' m'; }
          this.api.banner(d + ' m', 'power ' + Math.round(this.lastP * 100));
          this.api.sfx.bounce();
          if (d > 60) this.api.sfx.cheer(1);
          setTimeout(() => this.reset(), 1800);
        }
      }
      const b = this.ball.position;
      this.camera.position.lerp(new this.api.THREE.Vector3(b.x - 3, Math.max(2.2, b.y + 2), b.z + 7), 0.08);
      this.camera.lookAt(b);
    } else {
      this.camera.position.lerp(new this.api.THREE.Vector3(-3.5, 2.2, 5), 0.1);
      this.camera.lookAt(0, 1, -4);
    }
  }
}
