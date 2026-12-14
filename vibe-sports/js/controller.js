import { Client } from './net.js';

const $ = id => document.getElementById(id);
const COLORS = ['#2aa8ff', '#ff4f7b', '#2bd47d', '#ffb21e'];
const params = new URLSearchParams(location.search);
let code = (params.get('r') || '').toUpperCase();
let client = null, slot = -1, motionOn = false;

/* ---------- haptics: Android vibrate, iOS 18 switch trick ---------- */
function buzz(ms = 20) {
  if (navigator.vibrate) { navigator.vibrate(ms); return; }
  try { $('haptL').click(); } catch (e) {}
}

/* ---------- connect gate ---------- */
if (!code) { $('codeIn').classList.remove('hidden'); $('gateText').textContent = 'Type the 4-letter code on the TV.'; }
$('go').addEventListener('click', async () => {
  if (!code) {
    code = $('codeIn').value.trim().toUpperCase();
    if (code.length !== 4) { $('gateText').textContent = 'The code has 4 letters.'; return; }
  }
  // iOS needs a tap before it shares motion
  try {
    if (typeof DeviceMotionEvent !== 'undefined' && DeviceMotionEvent.requestPermission) {
      const r = await DeviceMotionEvent.requestPermission();
      if (r !== 'granted') $('gateText').textContent = 'Motion is off. Buttons still work.';
    }
    if (typeof DeviceOrientationEvent !== 'undefined' && DeviceOrientationEvent.requestPermission) {
      await DeviceOrientationEvent.requestPermission();
    }
  } catch (e) {}
  startMotion();
  try { await navigator.wakeLock?.request('screen'); } catch (e) {}
  $('gate').classList.add('hidden');
  connect();
});

function connect() {
  client = new Client(code, {
    onStatus: s => $('status').textContent = s,
    onOpen: () => { $('status').textContent = 'Connected'; buzz(40); },
    onClose: () => { $('status').textContent = 'Reconnecting…'; },
    onData: onMsg
  });
}

function onMsg(m) {
  if (m.t === 'welcome') {
    slot = m.slot;
    const c = COLORS[slot % 4];
    document.documentElement.style.setProperty('--p', c);
    document.querySelectorAll('.led i').forEach((el, i) => el.classList.toggle('on', i === slot));
    $('status').textContent = 'Player ' + (slot + 1);
    buzz(60);
  } else if (m.t === 'mode') {
    $('hint').textContent = m.hint || '';
    $('bsub').textContent = m.b || 'hold';
  } else if (m.t === 'rumble') {
    buzz(m.ms || 30);
  }
}
const send = m => client && client.send(m);

/* ---------- buttons ---------- */
function bindBtn(id, name) {
  const el = $(id);
  const down = e => { e.preventDefault(); el.classList.add('down'); buzz(12);
    send({ t: 'btn', b: name, d: 1 }); if (name === 'B') bHeld = true; };
  const up = e => { e.preventDefault(); if (!el.classList.contains('down')) return; el.classList.remove('down');
    const msg = { t: 'btn', b: name, d: 0 };
    if (name === 'B') { bHeld = false; Object.assign(msg, recent()); }
    send(msg); };
  el.addEventListener('pointerdown', down);
  el.addEventListener('pointerup', up);
  el.addEventListener('pointercancel', up);
  el.addEventListener('pointerleave', up);
}
let bHeld = false;
bindBtn('A', 'A'); bindBtn('B', 'B'); bindBtn('home', 'HOME');
bindBtn('minus', '-'); bindBtn('plus', '+'); bindBtn('one', '1'); bindBtn('center', 'C');
document.addEventListener('contextmenu', e => e.preventDefault());
document.addEventListener('gesturestart', e => e.preventDefault());

/* ---------- motion ---------- */
// Swing = a burst of rotation speed. We report at the peak so the console reacts on time.
const START = 240, END = 90;
let st = 'idle', peak = 0, tStart = 0, emitted = false, lastT = 0;
let integ = { a: 0, b: 0, g: 0 };
const hist = []; // last ~400ms of {t, m, g, dt}
let ori = { a: 0, b: 0, g: 0 }, lastOriSend = 0;

function startMotion() {
  if (motionOn) return; motionOn = true;
  addEventListener('devicemotion', onMotion);
  addEventListener('deviceorientation', e => {
    if (e.alpha === null && e.beta === null) return; // some browsers fire an empty event first
    ori = { a: e.alpha || 0, b: e.beta || 0, g: e.gamma || 0 };
    const now = performance.now();
    if (now - lastOriSend > 30) { lastOriSend = now; send({ t: 'o', a: +ori.a.toFixed(1), b: +ori.b.toFixed(1), g: +ori.g.toFixed(1) }); }
  });
}

function onMotion(e) {
  const r = e.rotationRate; if (!r) return;
  const now = performance.now();
  const dt = lastT ? Math.min(0.05, (now - lastT) / 1000) : 0.016; lastT = now;
  const ra = r.alpha || 0, rb = r.beta || 0, rg = r.gamma || 0;
  const m = Math.hypot(ra, rb, rg);
  hist.push({ t: now, m, g: rg * dt });
  while (hist.length && now - hist[0].t > 400) hist.shift();
  $('meter').style.width = Math.min(100, m / 12) + '%';

  if (st === 'idle') {
    if (m > START) { st = 'swing'; peak = m; tStart = now; emitted = false; integ = { a: 0, b: 0, g: 0 }; }
  }
  if (st === 'swing') {
    integ.a += ra * dt; integ.b += rb * dt; integ.g += rg * dt;
    if (m > peak) peak = m;
    if (!emitted && peak > 300 && m < peak * 0.78) {
      emitted = true;
      send({ t: 'swing', p: power(peak), tw: clamp(integ.g / 100, -1, 1),
             ia: Math.round(integ.a), ib: Math.round(integ.b), ig: Math.round(integ.g), ms: Math.round(now - tStart) });
      buzz(25);
    }
    if (m < END || now - tStart > 900) st = 'idle';
  }
}
function power(pk) { return +clamp((pk - START) / 900, 0, 1).toFixed(3); }
function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
// what the arm was doing just before B was let go (bowling release)
function recent() {
  const now = performance.now();
  let pk = 0, tw = 0;
  for (const s of hist) if (now - s.t < 250) { pk = Math.max(pk, s.m); tw += s.g; }
  return { p: power(pk + START * 0.4), tw: +clamp(tw / 60, -1, 1).toFixed(2) };
}
