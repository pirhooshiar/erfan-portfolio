import { Host, isLocal } from './net.js';
import { input, phoneJoin, phoneLeave, phoneData, tickCursors, COLORS } from './input.js';
import { unlock, sfx } from './audio.js';
import { run, stop, setPaused } from './engine.js';

const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/* ---------------- games ---------------- */
// Each sport loads on demand so the menu opens fast.
const SPORTS = [
  { id: 'bowling', name: 'Bowling', ico: '🎳', line: 'Hold B, swing, let go', load: () => import('./games/bowling.js') },
  { id: 'baseball', name: 'Baseball', ico: '⚾', line: 'Home run derby', load: () => import('./games/baseball.js') },
  { id: 'tennis', name: 'Tennis', ico: '🎾', line: 'Swing on time', load: () => import('./games/tennis.js') },
  { id: 'golf', name: 'Golf', ico: '⛳', line: 'Long drive', load: () => import('./games/golf.js') },
  { id: 'practice', name: 'Swing Lab', ico: '💥', line: 'Test your swing', load: () => import('./games/practice.js') },
  { id: 'boxing', name: 'Boxing', ico: '🥊', locked: 'Comment BOXING to unlock' },
  { id: 'archery', name: 'Archery', ico: '🎯', locked: 'Comment ARCHERY to unlock' },
  { id: 'pingpong', name: 'Table Tennis', ico: '🏓', locked: 'Comment PING to unlock' }
];

const TILES = [
  { id: 'sports', label: 'Air Sports', art: 'sports' },
  { id: 'photo', label: 'Photos', art: 'photo', icon: '<svg viewBox="0 0 48 48"><rect x="6" y="12" width="36" height="26" rx="5" fill="#fff"/><circle cx="24" cy="25" r="8" fill="#ff5f8f"/><rect x="14" y="8" width="10" height="6" rx="2" fill="#fff"/></svg>',
    hero: 'linear-gradient(135deg,#ffb36b,#ff5f8f)', title: 'No photos yet', text: 'Put in an SD card. Just kidding, there is no SD card slot.' },
  { id: 'weather', label: 'Weather', art: 'weather', icon: '<svg viewBox="0 0 48 48"><circle cx="20" cy="20" r="9" fill="#ffd84a"/><ellipse cx="28" cy="30" rx="14" ry="8" fill="#fff"/></svg>',
    hero: 'linear-gradient(180deg,#5ab8ff,#a8dcff)', title: '22° and vibey', text: 'Forecast: 100% chance of strikes this evening.' },
  { id: 'news', label: 'News', art: 'news', icon: '<svg viewBox="0 0 48 48"><rect x="8" y="10" width="32" height="28" rx="4" fill="#fff"/><rect x="13" y="16" width="22" height="4" fill="#56627e"/><rect x="13" y="24" width="14" height="3" fill="#9aa4b8"/><rect x="13" y="30" width="18" height="3" fill="#9aa4b8"/></svg>',
    hero: 'linear-gradient(135deg,#2f3b55,#56627e)', title: 'BREAKING', text: 'Local man builds a whole game console in one evening. More at 11.' },
  { id: 'shop', label: 'Shop', art: 'shop', icon: '<svg viewBox="0 0 48 48"><path d="M10 18h28l-3 20H13z" fill="#fff"/><path d="M17 18a7 7 0 0 1 14 0" stroke="#fff" stroke-width="3" fill="none"/></svg>',
    hero: 'linear-gradient(135deg,#7a5cff,#b18cff)', title: 'Air Points: 0', text: 'Good news: everything here is free.' },
  { id: 'faces', label: 'Air Faces', art: 'avatar', icon: '<svg viewBox="0 0 48 48"><circle cx="24" cy="22" r="12" fill="#fff"/><circle cx="20" cy="21" r="1.8" fill="#222"/><circle cx="28" cy="21" r="1.8" fill="#222"/><path d="M19 26q5 4 10 0" stroke="#222" stroke-width="2" fill="none"/></svg>',
    hero: 'linear-gradient(135deg,#2bd47d,#a2f08b)', title: 'Make your face', text: 'Character maker drops in a future episode. Comment FACES.' },
  { id: 'music', label: 'Music', art: 'music', icon: '<svg viewBox="0 0 48 48"><path d="M18 34V12l18-4v22" stroke="#fff" stroke-width="3" fill="none"/><circle cx="14" cy="34" r="5" fill="#fff"/><circle cx="32" cy="30" r="5" fill="#fff"/></svg>',
    hero: 'linear-gradient(135deg,#ff4f7b,#ffa24f)', title: 'Now playing', text: 'Whatever is in the edit. (Hi from the video.)' },
  { id: 'settings', label: 'Settings', art: 'settings', icon: '<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="12" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="5 4"/><circle cx="24" cy="24" r="5" fill="#fff"/></svg>',
    hero: 'linear-gradient(135deg,#9aa4b8,#cfd6e3)', title: 'Remote', text: 'Press ◎ on your phone to re-center the pointer.' }
];

/* ---------------- screens ---------------- */
let screen = 'boot', lastSport = null;
function show(id) {
  document.querySelectorAll('.screen').forEach(s => s.classList.toggle('active', s.id === id));
  screen = id;
  if (id !== 'hud' && id !== 'pause') {
    window.__host?.broadcast({ t: 'mode', hint: id === 'pair' ? 'Point at the screen' : 'Point and press A', b: 'hold' });
  }
}
function fadeTo(fn) {
  $('fade').classList.add('on');
  setTimeout(() => { fn(); $('fade').classList.remove('on'); }, 330);
}
function toast(msg) {
  const t = $('toast'); t.textContent = msg; t.classList.add('show');
  clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove('show'), 2200);
}

/* ---------------- boot ---------------- */
$('bootStart').addEventListener('click', () => {
  unlock(); sfx.boot();
  setTimeout(() => fadeTo(() => { show('pair'); startHost(); }), 500);
});
addEventListener('keydown', e => { if (screen === 'boot' && (e.key === 'Enter' || e.key === ' ')) $('bootStart').click(); });

/* ---------------- pairing ---------------- */
let host = null;
function startHost() {
  if (host) return;
  host = new Host({
    onReady(code) {
      $('roomCode').textContent = code;
      const url = new URL('controller.html', location.href);
      url.searchParams.set('r', code);
      if (isLocal) url.searchParams.set('local', '1');
      $('pairUrl').textContent = url.href.replace(/^https?:\/\//, '');
      $('pairUrl').dataset.href = url.href;
      const qr = qrcode(0, 'M'); qr.addData(url.href); qr.make();
      $('qr').innerHTML = qr.createSvgTag({ cellSize: 6, margin: 0, scalable: true });
      const st = $('pairStatus'); st.classList.add('ok'); st.lastChild.textContent = 'Ready. Scan the code.';
    },
    onJoin(p) {
      phoneJoin(p); unlock(); sfx.join();
      toast(`Player ${p.slot + 1} joined`);
      renderPlayers();
    },
    onLeave(p) { phoneLeave(p); toast(`Player ${p.slot + 1} disconnected`); renderPlayers(); },
    onData: phoneData,
    onError(err) { const st = $('pairStatus'); st.classList.remove('ok'); st.lastChild.textContent = 'Network problem: ' + (err.type || err.message) + '. Retrying…'; setTimeout(() => location.reload(), 4000); }
  });
  window.__host = host;
}
function renderPlayers() {
  const chips = input.players.map(p => `<span class="pchip" style="background:${COLORS[p.slot % 4]}">P${p.slot + 1}</span>`).join('');
  $('pairPlayers').innerHTML = chips; $('homePlayers').innerHTML = chips;
  $('pairContinue').disabled = input.players.length === 0;
}
$('pairContinue').addEventListener('click', () => { sfx.select(); fadeTo(() => show('home')); });
$('pairMouse').addEventListener('click', () => { sfx.select(); fadeTo(() => show('home')); });
$('homePair').addEventListener('click', () => { sfx.select(); show('pair'); });
$('homeLogo').addEventListener('click', () => { sfx.boot(); });

/* ---------------- home ---------------- */
$('homeGrid').innerHTML = TILES.map(t => `
  <button class="tile clickable" data-id="${t.id}">
    <div class="art art-${t.art}">${t.id === 'sports' ? '<div class="ground"></div><div class="shadow"></div><div class="ball"></div>' : (t.icon || '')}</div>
    <div class="label">${esc(t.label)}</div>
  </button>`).join('') + '<div class="tile empty"></div>'.repeat(4);
$('homeGrid').addEventListener('click', e => {
  const b = e.target.closest('.tile'); if (!b) return;
  const t = TILES.find(x => x.id === b.dataset.id);
  sfx.select();
  if (t.id === 'sports') { openChannel(); return; }
  openModal(t.hero, t.title, t.text);
});
function openModal(hero, title, text) {
  $('modal').innerHTML = `<div class="box"><div class="hero" style="background:${hero}">${esc(title)}</div>
    <div class="body"><p>${esc(text)}</p><button class="pill clickable" id="modalOk">OK</button></div></div>`;
  $('modal').classList.add('show');
  $('modalOk').addEventListener('click', () => { sfx.back(); $('modal').classList.remove('show'); });
}
function tickClock() {
  const d = new Date();
  $('clockTime').textContent = d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }).replace(/\s?[AP]M/i, '');
  $('clockDate').textContent = d.toLocaleDateString([], { weekday: 'short', month: 'numeric', day: 'numeric' });
}
tickClock(); setInterval(tickClock, 10000);

/* ---------------- channel + sports select ---------------- */
function openChannel() {
  $('channelStage').innerHTML = `<div class="chan-sports"><div class="big">AIR<small>SPORTS</small></div>
    <div class="icons"><span>🎳</span><span>⚾</span><span>🎾</span><span>⛳</span></div></div>`;
  show('channel');
}
$('channelBack').addEventListener('click', () => { sfx.back(); show('home'); });
$('channelStart').addEventListener('click', () => { sfx.select(); fadeTo(() => show('sports')); });
$('sportsBack').addEventListener('click', () => { sfx.back(); fadeTo(() => show('home')); });

$('sportsGrid').innerHTML = SPORTS.map(s => `
  <button class="sport clickable ${s.locked ? 'locked' : ''}" data-id="${s.id}">
    ${s.locked ? '<span class="lock">LOCKED</span>' : ''}
    <div class="ico">${s.ico}</div><h3>${esc(s.name)}</h3><p>${esc(s.locked || s.line)}</p>
  </button>`).join('');
$('sportsGrid').addEventListener('click', e => {
  const b = e.target.closest('.sport'); if (!b) return;
  const s = SPORTS.find(x => x.id === b.dataset.id);
  if (s.locked) { sfx.back(); openModal('linear-gradient(135deg,#1d2433,#56627e)', s.name + ' 🔒', s.locked + '. Most comments wins the next episode.'); return; }
  sfx.select(); startSport(s);
});

async function startSport(s) {
  let mod;
  try { mod = await s.load(); }
  catch (e) { openModal('linear-gradient(135deg,#ffb21e,#ff4f7b)', s.name, 'Still being built. Coming in the next phase.'); return; }
  lastSport = s;
  fadeTo(() => {
    document.body.classList.add('in-game');
    input.pointer = false;
    show('hud');
    run(mod.default, { players: input.playerCount() }, () => quitToSports());
  });
}
function quitToSports() {
  stop(); input.pointer = true;
  document.body.classList.remove('in-game');
  show('sports');
}

/* ---------------- pause / HOME button ---------------- */
function togglePause() {
  if (screen === 'hud') { setPaused(true); input.pointer = true; show('pause'); sfx.back(); }
  else if (screen === 'pause') { resume(); }
  else if (screen === 'sports' || screen === 'channel') { sfx.back(); fadeTo(() => show('home')); }
  else if ($('modal').classList.contains('show')) { $('modal').classList.remove('show'); }
}
function resume() { setPaused(false); input.pointer = false; show('hud'); sfx.select(); }
$('pauseResume').addEventListener('click', resume);
$('pauseRestart').addEventListener('click', () => { if (lastSport) { setPaused(false); show('hud'); startSport(lastSport); } });
$('pauseQuit').addEventListener('click', () => { setPaused(false); sfx.back(); fadeTo(quitToSports); });
input.on('button', (pl, b, down) => { if (b === 'HOME' && down) togglePause(); });

/* ---------------- frame loop for cursors ---------------- */
(function frame() { tickCursors(); requestAnimationFrame(frame); })();

// Dev shortcut: ?go=bowling jumps straight into a game with mouse controls.
const go = new URLSearchParams(location.search).get('go');
if (go) { const s = SPORTS.find(x => x.id === go); if (s) { unlock(); startSport(s); } }
