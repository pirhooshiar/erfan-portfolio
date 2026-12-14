// One place where phones, mouse and keyboard turn into game events.
// Events: swing(player, {p, tw, src}), button(player, name, down, extra), join(player), leave(player)
import { sfx } from './audio.js';

export const COLORS = ['#2aa8ff', '#ff4f7b', '#2bd47d', '#ffb21e'];
const listeners = {};
export const input = {
  on(ev, fn) { (listeners[ev] ||= []).push(fn); return () => listeners[ev] = listeners[ev].filter(f => f !== fn); },
  emit(ev, ...a) { (listeners[ev] || []).forEach(f => f(...a)); },
  pointer: true,           // cursors visible and clicking (menus)
  players: [],             // phones: {slot, id, ori, cursor:{x,y}, center, el}
  mouse: { slot: 0, kind: 'mouse', aim: 0 },
  keys: {},
  /** -1..1 left/right lean of the phone (or arrow keys) for aiming */
  tilt(slot = 0) {
    const p = this.players.find(x => x.slot === slot);
    if (p && p.ori) return clamp((p.ori.g - (p.center?.g || 0)) / 35, -1, 1);
    return (this.keys.ArrowRight ? 1 : 0) - (this.keys.ArrowLeft ? 1 : 0);
  },
  hasPhone() { return this.players.length > 0; },
  playerCount() { return Math.max(1, this.players.length); }
};
function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
const wrap = d => ((d + 540) % 360) - 180;

/* ---------- phone players ---------- */
export function phoneJoin(p) {
  let pl = input.players.find(x => x.slot === p.slot);
  if (!pl) {
    pl = { slot: p.slot, cursor: { x: innerWidth / 2, y: innerHeight / 2 }, tx: 0.5, ty: 0.5, hover: null };
    pl.el = document.createElement('div');
    pl.el.className = 'pcursor';
    pl.el.innerHTML = `<div class="ring"></div><div class="tag">P${p.slot + 1}</div>`;
    pl.el.style.setProperty('--c', COLORS[p.slot % 4]);
    document.body.appendChild(pl.el);
    input.players.push(pl);
    input.players.sort((a, b) => a.slot - b.slot);
  }
  pl.net = p;
  input.emit('join', pl);
}
export function phoneLeave(p) {
  const i = input.players.findIndex(x => x.slot === p.slot);
  if (i < 0) return;
  const pl = input.players[i];
  pl.el.remove(); input.players.splice(i, 1);
  input.emit('leave', pl);
}
export function phoneData(p, m) {
  const pl = input.players.find(x => x.slot === p.slot); if (!pl) return;
  if (m.t === 'o') {
    pl.ori = m;
    if (!pl.center) pl.center = { a: m.a, b: m.b, g: m.g };
    // yaw moves the cursor sideways, pitch moves it up and down
    let dx = -wrap(m.a - pl.center.a) / 44, dy = -(m.b - pl.center.b) / 30;
    // drag the center along when pointing past an edge so it never gets lost
    if (Math.abs(dx) > 0.5) { pl.center.a = wrap(pl.center.a - (Math.abs(dx) - 0.5) * 44 * Math.sign(dx)); dx = 0.5 * Math.sign(dx); }
    if (Math.abs(dy) > 0.5) { pl.center.b += (Math.abs(dy) - 0.5) * 30 * -Math.sign(dy); dy = 0.5 * Math.sign(dy); }
    pl.tx = 0.5 + dx; pl.ty = 0.5 + dy;
  } else if (m.t === 'swing') {
    input.emit('swing', pl, { p: m.p, tw: m.tw || 0, ia: m.ia, ib: m.ib, ig: m.ig, src: 'phone' });
  } else if (m.t === 'btn') {
    const down = !!m.d;
    if (m.b === 'C' && down && pl.ori) { pl.center = { ...pl.ori }; }
    if (m.b === 'A' && input.pointer) {
      pl.el.classList.toggle('press', down);
      if (down) clickAt(pl);
    }
    input.emit('button', pl, m.b, down, m);
  }
}

function clickAt(pl) {
  const el = pickable(pl.cursor.x, pl.cursor.y);
  if (el && !el.disabled) { el.click(); }
}
function pickable(x, y) {
  const els = document.elementsFromPoint(x, y);
  for (const e of els) { const c = e.closest && e.closest('.clickable'); if (c && c.offsetParent !== null) return c; }
  return null;
}

/* ---------- per-frame cursor smoothing and hover ---------- */
export function tickCursors() {
  for (const pl of input.players) {
    const tx = pl.tx * innerWidth, ty = pl.ty * innerHeight;
    pl.cursor.x += (tx - pl.cursor.x) * 0.35;
    pl.cursor.y += (ty - pl.cursor.y) * 0.35;
    pl.el.style.transform = `translate(${pl.cursor.x}px,${pl.cursor.y}px)`;
    pl.el.style.display = input.pointer && pl.ori ? 'block' : 'none';
    if (!input.pointer) { if (pl.hover) { pl.hover.classList.remove('hover'); pl.hover = null; } continue; }
    const h = pickable(pl.cursor.x, pl.cursor.y);
    if (h !== pl.hover) {
      pl.hover && pl.hover.classList.remove('hover');
      h && h.classList.add('hover');
      if (h) { sfx.tick(); pl.net && window.__host?.send(pl.net, { t: 'rumble', ms: 8 }); }
      pl.hover = h;
    }
  }
}

/* ---------- mouse + keyboard fallback ---------- */
// In games: press, flick the mouse up, let go = swing. Speed = power. Sideways drift = spin.
let trail = [], mdown = false;
addEventListener('pointerdown', e => {
  if (e.pointerType !== 'mouse' || input.pointer) return;
  mdown = true; trail = [{ x: e.clientX, y: e.clientY, t: performance.now() }];
  input.emit('button', input.mouse, 'B', true, {});
});
addEventListener('pointermove', e => {
  if (!mdown) return;
  trail.push({ x: e.clientX, y: e.clientY, t: performance.now() });
  if (trail.length > 30) trail.shift();
});
addEventListener('pointerup', e => {
  if (!mdown) return; mdown = false;
  const now = performance.now();
  const rec = trail.filter(s => now - s.t < 120);
  let p = 0, tw = 0;
  if (rec.length > 1) {
    const a = rec[0], b = rec[rec.length - 1], dt = Math.max(16, b.t - a.t) / 1000;
    const vy = (a.y - b.y) / dt, vx = (b.x - a.x) / dt;
    p = clamp(vy / 2600, 0, 1);
    tw = clamp(vx / 1800, -1, 1);
  }
  const extra = { p, tw };
  input.emit('button', input.mouse, 'B', false, extra);
  if (p > 0.05) input.emit('swing', input.mouse, { p, tw, src: 'mouse' });
});
addEventListener('keydown', e => {
  if (e.repeat) return;
  input.keys[e.key] = true;
  if (e.key === ' ') { e.preventDefault(); input.emit('swing', input.mouse, { p: 0.72 + Math.random() * 0.1, tw: input.tilt() * 0.5, src: 'key' }); }
  if (e.key === 'Escape') input.emit('button', input.mouse, 'HOME', true, {});
  if (e.key === 'Enter') input.emit('button', input.mouse, 'A', true, {});
});
addEventListener('keyup', e => { input.keys[e.key] = false; });
