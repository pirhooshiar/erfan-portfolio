// Droste zoom loop ("in this town there is a town"): the camera dives into the yellow hydrant, whose opening shows the
// same city at 1/k scale; the dive ends exactly on the opening frame, so the clip loops forever with no cut.
//
// The miniature is drawn as a portal, not as a scaled copy: the opening disc samples a render of the SAME full-size world
// from the camera mapped by M^-1 (M = the hydrant-opening similarity, x -> T + x / k). That render is exactly what a
// 1/k copy would look like (same sun, same shadows, same everything), so at the end of the dive (camera = M(P0)) the frame
// is the start frame, pixel for pixel. Three levels are composited deepest-first; the third is under a pixel at most.
//
// Camera path: C(u) = F + (P0 - F) * k^-u, u in [0, 1], fixed orientation. F = T k / (k - 1) is M's fixed point, so the
// path is self-similar (C(u + 1) = M(C(u))): constant zoom speed and no seam in speed either.
//
// shot.droste: { k, period, pitch, yaw, dist, foe: [ndcX, ndcY], tAnim, wave }
import * as THREE from 'three';
import { buildCity, buildHydrant, TOP, HOLE } from './loopcity.js';

export async function droste(stage, shot) {
  const { scene, camera, renderer, composer, lights, actors, look } = stage;
  const o = shot.droste, k = o.k ?? 90, [W, H] = shot.size;
  scene.add(buildCity(o.seed ?? 7));
  scene.add(buildHydrant());
  // the portal disc: same lathe segmentation as the hydrant's top ring, so the edges meet exactly
  const holeMat = new THREE.ShaderMaterial({
    side: THREE.DoubleSide, fog: false,
    uniforms: { map: { value: null }, res: { value: new THREE.Vector2(W, H) }, useMap: { value: 0 }, fallback: { value: new THREE.Color('#5d8a55') } },
    vertexShader: 'void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `uniform sampler2D map; uniform vec2 res; uniform float useMap; uniform vec3 fallback;
      void main(){ gl_FragColor = useMap > .5 ? vec4(texture2D(map, gl_FragCoord.xy / res).rgb, 1.) : vec4(fallback, 1.); }`,
  });
  const hole = new THREE.Mesh(new THREE.LatheGeometry([new THREE.Vector2(HOLE, TOP), new THREE.Vector2(0, TOP)], 128), holeMat);
  hole.name = 'portal'; scene.add(hole);

  const T = new THREE.Vector3(0, TOP, 0);
  const F = T.clone().multiplyScalar(k / (k - 1));
  const Q = new THREE.Quaternion().setFromEuler(new THREE.Euler(THREE.MathUtils.degToRad(-(o.pitch ?? 55)), THREE.MathUtils.degToRad(o.yaw ?? 0), 0, 'YXZ'));
  const fov = shot.camera?.keys?.[0]?.fov ?? 40;
  camera.fov = fov; camera.aspect = W / H; camera.updateProjectionMatrix();
  const [fx, fy] = o.foe ?? [0, -0.1];
  const tv = Math.tan(THREE.MathUtils.degToRad(fov / 2));
  const dirS = new THREE.Vector3(fx * tv * W / H, fy * tv, -1).normalize().applyQuaternion(Q);
  const P0 = F.clone().addScaledVector(dirS, -(o.dist ?? 200));
  const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(Q);
  const sunDir = new THREE.Vector3(...look.sun.dir).normalize();
  const sun = lights.sun;
  // fill light: a fixed direction (it normally rides with the camera) so every level is lit the same
  lights.fill.position.copy(new THREE.Vector3(-1.5, 2, 8).applyQuaternion(Q)); lights.fill.target.position.set(0, 0, 0);
  const rtA = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }), rtB = rtA.clone();

  function place(p) { // camera at p (fixed orientation); near/far and the sun's shadow box fitted to the view (scale-free)
    camera.position.copy(p); camera.quaternion.copy(Q);
    const d = Math.max(p.y, 0.05) / Math.max(-fwd.y, 0.2);
    camera.near = d * 0.003; camera.far = d * 40; camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
    const c = p.clone().addScaledVector(fwd, d); c.y = 0;
    const half = d * 0.95 + 2;
    sun.target.position.copy(c); sun.position.copy(c).addScaledVector(sunDir, half * 3 + 120);
    Object.assign(sun.shadow.camera, { left: -half, right: half, top: half, bottom: -half, near: 1, far: half * 6 + 240 });
    sun.shadow.camera.updateProjectionMatrix(); sun.shadow.normalBias = 0.03 * half / 24;
    sun.target.updateMatrixWorld(); sun.updateMatrixWorld();
    lights.fill.updateMatrixWorld(); lights.fill.target.updateMatrixWorld();
  }
  const Minv = (p) => p.clone().sub(T).multiplyScalar(k);
  window.drosteInfo = { P0: P0.toArray(), F: F.toArray(), T: T.toArray(), k };

  return function renderAt(t) {
    const u = t / (o.period ?? shot.duration);            // no wrap: u = 1 is the next dive's first frame (seam check)
    const tA = o.tAnim ?? 0.8;
    stage.animate(tA);                                     // actors posed at a fixed time (every level shows the same moment)
    const bl = actors[o.actor ?? 'blokko'];
    if (bl && o.wave) { // periodic wave (period = one dive / o.wave), so every dive is identical
      const a = Math.sin(2 * Math.PI * u * o.wave);
      bl.parts.RightArm.rotation.z += THREE.MathUtils.degToRad(18 * a);
      bl.parts.Head.rotation.y += THREE.MathUtils.degToRad(5 * a);
    }
    for (const id in actors) if (actors[id].spec.crowd && o.liftCrowd) actors[id].root.position.y += o.liftCrowd; // extras stand on the kerb-high walks
    lights.fill.position.copy(new THREE.Vector3(-1.5, 2, 8).applyQuaternion(Q)); lights.fill.target.position.set(0, 0, 0);
    const c0 = F.clone().add(P0.clone().sub(F).multiplyScalar(Math.pow(k, -u)));
    const c1 = Minv(c0), c2 = Minv(c1);
    // level 2 (deepest, sub-pixel opening shows a flat fallback), level 1, then level 0 through the post chain
    holeMat.uniforms.useMap.value = 0; place(c2); renderer.setRenderTarget(rtA); renderer.clear(); renderer.render(scene, camera);
    holeMat.uniforms.useMap.value = 1; holeMat.uniforms.map.value = rtA.texture;
    place(c1); renderer.setRenderTarget(rtB); renderer.clear(); renderer.render(scene, camera);
    holeMat.uniforms.map.value = rtB.texture; renderer.setRenderTarget(null);
    place(c0); composer.render();
  };
}
