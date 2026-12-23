// Roblox-style face decals painted in code (no image files, no AI).
// A face = eyes + brows + mouth (+ extras), drawn on a 512x512 canvas that wraps the front of the head.
// Per frame the actor picks: expression, blink phase, mouth viseme (when talking) and a brow lift.
import * as THREE from 'three';

const INK = '#1b1414';
const cache = new Map();

// ---------------------------------------------------------------- expressions
// eyes: dot | big | wide | scared | angry | half | sad | squeeze | happy | soft | side | focus | confused | wink
// mouth: flat | smile | grin | o | small_o | frown | wobble | smirk | teeth | shout | wail | soft | squiggle | tight | awe
// brows: [y (neg = up), tilt (pos = inner ends up / worried, neg = angry V), asym (right brow extra y)]
export const EXPRESSIONS = {
  neutral:    { eyes: 'dot', brows: [0, 0], mouth: 'flat' },
  happy:      { eyes: 'dot', brows: [-8, 0.05], mouth: 'smile', blush: 1 },
  awe:        { eyes: 'big', brows: [-22, 0.12], mouth: 'awe', blush: 1 },
  shocked:    { eyes: 'wide', brows: [-40, 0.25], mouth: 'o' },
  scared:     { eyes: 'scared', brows: [-26, 0.45], mouth: 'wobble', sweat: 1 },
  angry:      { eyes: 'angry', brows: [12, -0.42], mouth: 'frown' },
  smug:       { eyes: 'half', brows: [0, -0.1, -22], mouth: 'smirk' },
  sad:        { eyes: 'sad', brows: [-6, 0.42], mouth: 'frown' },
  determined: { eyes: 'focus', brows: [8, -0.3], mouth: 'tight' },
  whisper:    { eyes: 'side', brows: [-6, 0.0, -14], mouth: 'small_o', mouthX: 18 },
  cheering:   { eyes: 'happy', brows: [-24, 0.1], mouth: 'shout', blush: 1 },
  shouting:   { eyes: 'angry', brows: [6, -0.3], mouth: 'shout' },
  confused:   { eyes: 'confused', brows: [-6, 0.0, -26], mouth: 'squiggle' },
  relieved:   { eyes: 'soft', brows: [-10, 0.2], mouth: 'soft', blush: 1 },
  gritted:    { eyes: 'angry', brows: [10, -0.45], mouth: 'teeth', sweat: 1 },
  wink:       { eyes: 'wink', brows: [-8, 0, 10], mouth: 'grin', blush: 1 },
  boo:        { eyes: 'angry', brows: [10, -0.4], mouth: 'o' },
  tired:      { eyes: 'half', brows: [14, 0.12], mouth: 'flat' },
  smile_small:{ eyes: 'dot', brows: [-4, 0], mouth: 'soft' },
  grin:       { eyes: 'dot', brows: [-10, 0.05], mouth: 'grin', blush: 1 },
  // ---- v2: classic Roblox-decal reactions, bold enough to read in a wide shot
  heart_eyes:     { eyes: 'heart', brows: [-18, 0.1], mouth: 'open_smile', blush: 2 },
  crying:         { eyes: 'squeeze', brows: [-12, 0.55], mouth: 'wail', tears: 2 },
  big_laugh:      { eyes: 'happy', brows: [-26, 0.12], mouth: 'laugh', blush: 1, joy: 1 },
  nervous_sweat:  { eyes: 'tiny', brows: [-20, 0.42], mouth: 'nervous', sweat: 2 },
  smug_grin:      { eyes: 'half', brows: [2, -0.14, -26], mouth: 'smug_grin' },
  furious:        { eyes: 'furious', brows: [16, -0.55], mouth: 'grimace', vein: 1, blush: 1 },
  shocked_big:    { eyes: 'tiny', brows: [-46, 0.3], mouth: 'scream', sweat: 1 },
  starry_eyes:    { eyes: 'star', brows: [-26, 0.12], mouth: 'open_smile', blush: 1 },
  sleepy:         { eyes: 'sleepy', brows: [10, 0.18], mouth: 'small_o' },
  cringe:         { eyes: 'cringe', brows: [-8, 0.5], mouth: 'grimace', sweat: 1 },
  side_eye:       { eyes: 'sideeye', brows: [4, -0.12, -16], mouth: 'flat_side', mouthX: 14 },
  determined_grin:{ eyes: 'focus', brows: [10, -0.36], mouth: 'smug_grin' },
  sad_wobble:     { eyes: 'glossy', brows: [-14, 0.55], mouth: 'sad_wobble' },
  gasp:           { eyes: 'wide', brows: [-38, 0.2], mouth: 'gasp' },
  yell_happy:     { eyes: 'happy', brows: [-24, 0.1], mouth: 'laugh', blush: 1 },
  pout:           { eyes: 'dot', brows: [6, 0.3], mouth: 'pout', blush: 1 },
  squint_doubt:   { eyes: 'focus', brows: [6, -0.1, -22], mouth: 'flat_side', mouthX: -10 },
  dizzy:          { eyes: 'swirl', brows: [-12, 0.3], mouth: 'squiggle' },
  // ---- v3 face pack (cast v2, Dec 22): huge anime eyes, big reads at phone size. Old faces are unchanged.
  huge_shock:     { eyes: 'huge', brows: [-48, 0.3], mouth: 'scream', sweat: 1, shock: 1 },
  squint_laugh:   { eyes: 'xd', brows: [-26, 0.14], mouth: 'laugh', blush: 2, joy: 1 },
  skeptical:      { eyes: 'skeptic', brows: [8, -0.05, -38], browTilt2: 0.35, mouth: 'flat_side', mouthX: 16 },
  teary:          { eyes: 'teary', brows: [-16, 0.55], mouth: 'sad_wobble', blush: 1 },
  fired_up:       { eyes: 'fierce', brows: [12, -0.45], mouth: 'smug_grin', fire: 1 },
  smirk_cool:     { eyes: 'lidded', brows: [2, -0.12, -24], mouth: 'smirk' },
  sweat_nervous:  { eyes: 'huge', brows: [-22, 0.5], mouth: 'nervous', sweat: 2, pupil: 0.7 },
  starry:         { eyes: 'star', brows: [-28, 0.12], mouth: 'open_smile', blush: 2, sparkles: 1 },
  rage:           { eyes: 'fierce', brows: [18, -0.6], mouth: 'grimace', vein: 1, flush: 1 },
  sleepy_z:       { eyes: 'sleepy', brows: [12, 0.2], mouth: 'small_o', bubble: 1 },
  sob:            { eyes: 'squeeze', brows: [-14, 0.6], mouth: 'wail', tears: 2, blush: 1 },
  evil_grin:      { eyes: 'sharp', brows: [14, -0.55], mouth: 'evil' },
  chill_smirk:    { eyes: 'lidded', brows: [-2, 0.05], mouth: 'smirk', blush: 1 },
  blush_shy:      { eyes: 'side', brows: [-12, 0.3], mouth: 'squiggle', blush: 2 },
  sparkle_eyes:   { eyes: 'sparkle', brows: [-20, 0.1], mouth: 'open_smile', blush: 1, sparkles: 1 },
  glow_red:       { eyes: 'glow', glow: '#ff3b3b', brows: [10, -0.4], mouth: 'tight' },
  glow_green:     { eyes: 'glow', glow: '#3dff7a', brows: [10, -0.4], mouth: 'tight' },
  glow_blue:      { eyes: 'glow', glow: '#3fb8ff', brows: [8, -0.3], mouth: 'tight' },
  glow_gray:      { eyes: 'glow', glow: '#d6dce8', rim: '#16181f', brows: [8, -0.3], mouth: 'tight' }, // Dec 22: pale glow needs a dark rim to read on skin
  // grape dub (Dec 22): the deadpan teacher. quiet = viseme scale while talking (a small, bored mouth on her lines)
  deadpan:        { eyes: 'lidded', brows: [2, 0.0], mouth: 'flat', quiet: 0.5 },
  deadpan_blink:  { eyes: 'sleepy', brows: [2, 0.02], mouth: 'flat', quiet: 0.5 },
  deadpan_side:   { eyes: 'lidded', brows: [4, -0.04, -10], mouth: 'flat', mouthX: 8, quiet: 0.5 },
  yell_angry:     { eyes: 'fierce', brows: [20, -0.62], mouth: 'shout', vein: 1, flush: 1 },
  laugh_glow:     { eyes: 'glow', glow: '#ff3b3b', brows: [-24, 0.12], mouth: 'laugh', blush: 1 },
  glow_blue_calm: { eyes: 'glow', glow: '#3fb8ff', brows: [-4, 0.05], mouth: 'smirk' },
  cheek_scream:   { eyes: 'huge', brows: [-52, 0.38], mouth: 'scream', pupil: 0.55, shock: 1 }, // House: Home Alone nod (pose cheek_scream)
};
export const FACE_NAMES = Object.keys(EXPRESSIONS);

// ---------------------------------------------------------------- parts
const EX = [198, 314], EY = 228;
const EXPRESSIONS_PUPIL = { k: 1 };

function oval(g, x, y, w, h, col = INK) { g.fillStyle = col; g.beginPath(); g.ellipse(x, y, w, h, 0, 0, Math.PI * 2); g.fill(); }
function glints(g, x, y, w, h, look = [0, 0]) {
  oval(g, x - w * 0.3 + look[0], y - h * 0.36 + look[1], w * 0.36, h * 0.24, '#fff');
  oval(g, x + w * 0.3 + look[0], y + h * 0.3 + look[1], w * 0.14, w * 0.14, '#fff');
}
// Cast v2 anime eye: big dark eye, coloured iris low in it, pupil, two big shines. Only drawn when opts.anime.
function animeEye(g, x, y, w, h, look, o, k = 1) {
  w *= 1.22 * k; h *= 1.14 * k;
  oval(g, x, y, w, h);
  const ir = o.iris || '#6b3e22';
  const gr = g.createLinearGradient(0, y - h * 0.3, 0, y + h);
  gr.addColorStop(0, shadeHex(ir, -0.35)); gr.addColorStop(1, shadeHex(ir, 0.35));
  g.fillStyle = gr; g.beginPath(); g.ellipse(x + look[0] * 0.5, y + h * 0.12 + look[1] * 0.5, w * 0.78, h * 0.74, 0, 0, Math.PI * 2); g.fill();
  oval(g, x + look[0] * 0.6, y + h * 0.16 + look[1] * 0.6, w * 0.36, h * 0.36);
  oval(g, x - w * 0.32 + look[0] * 0.4, y - h * 0.3 + look[1] * 0.4, w * 0.36, h * 0.27, '#fff');
  oval(g, x + w * 0.34 + look[0] * 0.4, y + h * 0.34 + look[1] * 0.4, w * 0.15, w * 0.15, '#fff');
}
function shadeHex(hex, k) {
  const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).map((v) => Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k));
  return '#' + c.map((v) => Math.max(0, Math.min(255, v)).toString(16).padStart(2, '0')).join('');
}
function eyeBall(g, x, y, w, h, look, o) { if (o.anime) animeEye(g, x, y, w, h, look, o); else { oval(g, x, y, w, h); glints(g, x, y, w, h, look); } }
function arc(g, x, y, r, a0, a1, lw = 15) { g.strokeStyle = INK; g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); g.arc(x, y, r, a0, a1); g.stroke(); }
function stroke(g, pts, lw = 14, col = INK) {
  g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round';
  g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
}

function heart(g, x, y, r, col) {
  g.fillStyle = col; g.strokeStyle = INK; g.lineWidth = 7; g.beginPath();
  g.moveTo(x, y + r * 0.95);
  g.bezierCurveTo(x - r * 1.5, y + r * 0.05, x - r * 1.05, y - r * 1.05, x, y - r * 0.38);
  g.bezierCurveTo(x + r * 1.05, y - r * 1.05, x + r * 1.5, y + r * 0.05, x, y + r * 0.95);
  g.closePath(); g.fill(); g.stroke();
}
function star(g, x, y, r, col) {
  g.fillStyle = col; g.strokeStyle = INK; g.lineWidth = 7; g.lineJoin = 'round'; g.beginPath();
  for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? r * 0.45 : r; k ? g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr) : g.moveTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); }
  g.closePath(); g.fill(); g.stroke();
}

function drawEye(g, type, i, blink, look, opts) {
  const x = EX[i], y = EY, s = i ? 1 : -1;
  if (blink === 2 && !['happy', 'squeeze', 'soft', 'sleepy', 'cringe', 'xd', 'glow'].includes(type)) { arc(g, x, y - 10, 30, Math.PI * 0.15, Math.PI * 0.85, 13); return; }
  g.save();
  if (opts.anime && !['huge', 'glow', 'xd'].includes(type)) { g.translate(x, y + 6); g.scale(1.5, 1.5); g.translate(-x, -y - 6); } // v2 cast: big anime eyes
  if (blink === 1) { g.beginPath(); g.rect(x - 70, y - 2, 140, 120); g.clip(); }
  switch (type) {
    case 'big': if (opts.anime) { animeEye(g, x, y - 6, 30, 44, look, opts); break; } oval(g, x, y - 6, 34, 50); glints(g, x, y - 6, 34, 50, look); oval(g, x - 10, y + 22, 6, 6, '#fff'); break;
    case 'wide': case 'scared': {
      const w = type === 'wide' ? 44 : 38, h = type === 'wide' ? 54 : 46;
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 10;
      g.beginPath(); g.ellipse(x, y - 6, w, h, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      oval(g, x - s * 6 + look[0], y - 10 + look[1], type === 'wide' ? 15 : 12, type === 'wide' ? 15 : 12);
      break;
    }
    case 'angry': eyeBall(g, x, y + 4, 24, 32, look, opts);
      g.fillStyle = '#000'; g.globalCompositeOperation = 'destination-out';
      g.beginPath(); g.moveTo(x - 40, y - (opts.anime ? 70 : 40)); g.lineTo(x + 40, y - (opts.anime ? 70 : 40)); g.lineTo(x + 40, y + (s > 0 ? -16 : 6)); g.lineTo(x - 40, y + (s > 0 ? 6 : -16)); g.fill();
      g.globalCompositeOperation = 'source-over'; break;
    case 'half': eyeBall(g, x, y + 6, 26, 30, look, opts);
      g.globalCompositeOperation = 'destination-out'; if (opts.anime) g.fillRect(x - 50, y - 70, 100, 72); else g.fillRect(x - 40, y - 40, 80, 42); g.globalCompositeOperation = 'source-over';
      stroke(g, [[x - 32, y + 2], [x + 32, y + 2]], 11); break;
    case 'sad': eyeBall(g, x, y + 8, 22, 30, [look[0], 6], opts); break;
    case 'squeeze': stroke(g, [[x - s * 26, y - 22], [x + s * 22, y], [x - s * 26, y + 20]], 14); break;
    case 'happy': g.strokeStyle = INK; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 27, y + 12); g.quadraticCurveTo(x, y - 34, x + 27, y + 12); g.stroke(); break;
    case 'soft': g.strokeStyle = INK; g.lineWidth = 14; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 26, y - 6); g.quadraticCurveTo(x, y + 24, x + 26, y - 6); g.stroke(); break;
    case 'side': if (opts.anime) animeEye(g, x, y, 24, 34, [10, 0], opts); else { oval(g, x, y, 24, 34); glints(g, x + 12, y, 18, 30, [8, 0]); } break;
    case 'focus': eyeBall(g, x, y + 4, 24, 32, look, opts);
      g.globalCompositeOperation = 'destination-out'; if (opts.anime) g.fillRect(x - 50, y - 70, 100, 60); else g.fillRect(x - 40, y - 40, 80, 30); g.globalCompositeOperation = 'source-over';
      stroke(g, [[x - 30, y - 10], [x + 30, y - 10]], 10); break;
    case 'confused': { const k = i ? 1.15 : 0.8; eyeBall(g, x, y, 24 * k, 34 * k, look, opts); break; }
    case 'wink': if (i) { g.strokeStyle = INK; g.lineWidth = 15; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - 26, y + 12); g.quadraticCurveTo(x, y - 30, x + 26, y + 12); g.stroke(); } else { eyeBall(g, x, y, 25, 36, look, opts); } break;
    case 'heart': heart(g, x, y - 2, 36, '#e8283c'); oval(g, x - 13, y - 14, 8, 6, 'rgba(255,255,255,0.9)'); break;
    case 'star': star(g, x, y - 4, 40, '#ffd23a'); oval(g, x - 9, y - 12, 6, 5, '#fff'); break;
    case 'tiny': {
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 11;
      g.beginPath(); g.ellipse(x, y - 8, 44, 54, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      oval(g, x + look[0] * 0.6, y - 8 + look[1] * 0.6, 8, 8); break;
    }
    case 'furious': {
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 10;
      g.beginPath(); g.moveTo(x - 36, y + (s > 0 ? -24 : 0)); g.lineTo(x + 36, y + (s > 0 ? 0 : -24)); g.quadraticCurveTo(x + 30, y + 34, x, y + 34); g.quadraticCurveTo(x - 30, y + 34, x - 36, y + (s > 0 ? -24 : 0)); g.closePath(); g.fill(); g.stroke();
      oval(g, x + s * -4 + look[0] * 0.5, y + 12, 10, 10); break;
    }
    case 'sleepy': stroke(g, [[x - 30, y + 6], [x - 10, y + 14], [x + 10, y + 14], [x + 30, y + 6]], 14); break;
    case 'sideeye': {
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 10;
      g.beginPath(); g.ellipse(x, y + 4, 38, 28, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      oval(g, x + 22, y + 8, 14, 16);
      g.globalCompositeOperation = 'source-over'; stroke(g, [[x - 40, y - 8], [x + 40, y - 14]], 14); break;
    }
    case 'cringe': stroke(g, [[x - s * 28, y - 20], [x + s * 18, y + 2], [x - s * 28, y + 22]], 15);
      stroke(g, [[x - s * 34, y - 34], [x - s * 44, y - 46]], 7); break;
    case 'glossy': oval(g, x, y + 2, 32, 42); oval(g, x - 10, y - 14, 12, 14, '#fff'); oval(g, x + 12, y + 14, 7, 7, '#fff');
      oval(g, x, y + 30, 22, 7, 'rgba(140,210,255,0.95)'); break;
    case 'swirl': g.strokeStyle = INK; g.lineWidth = 12; g.lineCap = 'round'; g.beginPath();
      for (let a = 0; a < Math.PI * 5; a += 0.2) { const r = 4 + a * 2.4; const px = x + Math.cos(a * s) * r, py = y + Math.sin(a * s) * r; a ? g.lineTo(px, py) : g.moveTo(px, py); } g.stroke(); break;
    // ---- v3 eye types
    case 'huge': { // giant white eyes, tiny shaking pupil
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 11;
      g.beginPath(); g.ellipse(x, y - 10, 56, 70, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      const pr = 14 * (EXPRESSIONS_PUPIL.k || 1);
      oval(g, x + look[0] * 0.5, y - 6 + look[1] * 0.5, pr, pr); oval(g, x - 4 + look[0] * 0.5, y - 10 + look[1] * 0.5, pr * 0.35, pr * 0.35, '#fff'); break;
    }
    case 'xd': stroke(g, [[x + s * 38, y - 34], [x - s * 32, y], [x + s * 38, y + 34]], 20); break; // the > < squint
    case 'skeptic': if (i) { eyeBall(g, x, y - 4, 28, 40, look, opts); } else { eyeBall(g, x, y + 8, 24, 30, look, opts);
      g.globalCompositeOperation = 'destination-out'; g.fillRect(x - 50, y - 70, 100, 72); g.globalCompositeOperation = 'source-over'; stroke(g, [[x - 34, y + 2], [x + 34, y + 2]], 12); } break;
    case 'teary': animeEye(g, x, y, 28, 40, [0, 4], { ...opts, iris: opts.iris || '#4a6fb0' }, 1.05);
      oval(g, x - 16, y - 8, 9, 9, '#fff'); g.fillStyle = 'rgba(120,200,255,0.85)'; g.beginPath(); g.ellipse(x, y + 40, 40, 13, 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = 'rgba(255,255,255,0.9)'; g.lineWidth = 4; g.beginPath(); g.ellipse(x, y + 40, 40, 13, 0, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); break;
    case 'fierce': eyeBall(g, x, y + 6, 26, 32, look, opts);
      g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.moveTo(x - 60, y - 80); g.lineTo(x + 60, y - 80); g.lineTo(x + 60, y + (s > 0 ? -12 : 10)); g.lineTo(x - 60, y + (s > 0 ? 10 : -12)); g.fill();
      g.globalCompositeOperation = 'source-over'; stroke(g, [[x - 38, y + (s > 0 ? 12 : -10)], [x + 38, y + (s > 0 ? -10 : 12)]], 13); break;
    case 'lidded': eyeBall(g, x, y + 8, 26, 30, look, opts);
      g.globalCompositeOperation = 'destination-out'; g.fillRect(x - 50, y - 70, 100, 76); g.globalCompositeOperation = 'source-over';
      stroke(g, [[x - 34, y + 6], [x + 34, y + 4]], 12); break;
    case 'sharp': { // narrow slanted eye, small bright pupil (cartoon villain, not scary)
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 10; g.beginPath();
      g.moveTo(x - 40, y + (s > 0 ? -12 : 10)); g.quadraticCurveTo(x, y - 18, x + 40, y + (s > 0 ? 10 : -12)); g.quadraticCurveTo(x, y + 30, x - 40, y + (s > 0 ? -12 : 10));
      g.closePath(); g.fill(); g.stroke();
      oval(g, x + s * -6, y + 6, 11, 14, opts.iris || '#c0182a'); oval(g, x + s * -6, y + 6, 5, 8); break;
    }
    case 'sparkle': animeEye(g, x, y - 2, 28, 40, look, opts, 1.05); star(g, x - 12, y - 16, 13, '#fff'); break;
    case 'glow': { // power eyes: filled glowing colour, bright core (the decal turns emissive for these)
      const gc = opts.glow || '#3fb8ff';
      g.save(); g.shadowColor = gc; g.shadowBlur = 36; oval(g, x, y, 42, 52, gc); g.restore();
      oval(g, x, y + 4, 28, 36, shadeHex(gc, 0.2)); oval(g, x - 6, y - 4, 9, 13, '#ffffff');
      if (opts.rim) { // pale glows (gray): a thick dark outer rim + a dark ring round the core so the eye reads on skin
        g.strokeStyle = opts.rim; g.lineWidth = 12; g.beginPath(); g.ellipse(x, y, 46, 56, 0, 0, Math.PI * 2); g.stroke();
        g.strokeStyle = shadeHex(gc, -0.45); g.lineWidth = 5; g.beginPath(); g.ellipse(x, y + 4, 28, 36, 0, 0, Math.PI * 2); g.stroke(); break;
      }
      g.strokeStyle = shadeHex(gc, -0.55); g.lineWidth = 7; g.beginPath(); g.ellipse(x, y, 42, 52, 0, 0, Math.PI * 2); g.stroke(); break;
    }
    default: eyeBall(g, x, y, 25, 36, look, opts);
  }
  g.restore();
  if (blink === 1 && !['happy', 'squeeze', 'soft', 'half', 'sleepy', 'cringe', 'heart', 'star', 'swirl', 'xd', 'glow', 'lidded', 'fierce', 'sharp'].includes(type)) stroke(g, [[x - 32, y - 2], [x + 32, y - 2]], 11);
  if (opts.lashes && !['happy', 'squeeze', 'soft', 'sleepy', 'cringe', 'heart', 'star', 'swirl', 'xd', 'glow'].includes(type) && blink !== 2) {
    stroke(g, [[x + s * 22, y - 30], [x + s * 36, y - 42]], 7); stroke(g, [[x + s * 28, y - 20], [x + s * 44, y - 26]], 7);
  }
  if (opts.tired && ['dot', 'side', 'big'].includes(type) && blink === 0) stroke(g, [[x - 30, y - 12], [x + 30, y - 12]], 9);
}

function drawBrows(g, [y0 = 0, tilt = 0, asym = 0], lift, opts) {
  const thick = opts.brow || 15;
  for (const i of [0, 1]) {
    const x = EX[i], y = 150 + y0 + (i ? asym : 0) - lift * 14;
    const ang = (i ? 1 : -1) * (i && opts._tilt2 !== undefined ? opts._tilt2 : tilt);
    g.save(); g.translate(x, y); g.rotate(ang);
    g.fillStyle = opts.browColor || INK; g.beginPath(); g.roundRect(-32, -thick / 2, 64, thick, thick / 2); g.fill();
    g.restore();
  }
}

const MY = 330;
function drawMouth(g, type, dx = 0, big = 1) {
  const x = 256 + dx, y = MY;
  switch (type) {
    case 'smile': arc(g, x, y - 52, 62, Math.PI * 0.2, Math.PI * 0.8, 16); break;
    case 'soft': arc(g, x, y - 40, 40, Math.PI * 0.27, Math.PI * 0.73, 14); break;
    case 'grin': case 'E': {
      const w = type === 'E' ? 44 * big : 58, h = type === 'E' ? 22 * big : 36;
      g.fillStyle = INK; g.beginPath(); g.moveTo(x - w, y - 10); g.quadraticCurveTo(x, y - 4, x + w, y - 10); g.quadraticCurveTo(x, y + h * 1.6, x - w, y - 10); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(x - w * 0.8, y - 8); g.quadraticCurveTo(x, y - 2, x + w * 0.8, y - 8); g.lineTo(x + w * 0.7, y + 4); g.quadraticCurveTo(x, y + 8, x - w * 0.7, y + 4); g.fill();
      break;
    }
    case 'o': oval(g, x, y + 10, 30, 40); oval(g, x, y + 32, 18, 11, '#c4505c'); break;
    case 'A': oval(g, x, y + 4, 30 * big, 30 * big); oval(g, x, y + 4 + 18 * big, 16 * big, 8 * big, '#c4505c'); break;
    case 'O': oval(g, x, y + 4, 20 * big, 26 * big); break;
    case 'U': oval(g, x, y + 2, 13 * big, 15 * big); break;
    case 'small_o': oval(g, x, y + 4, 15, 17); break;
    case 'awe': oval(g, x, y + 2, 28, 24); g.globalCompositeOperation = 'destination-out'; g.fillRect(x - 40, y - 30, 80, 28); g.globalCompositeOperation = 'source-over';
      oval(g, x, y + 14, 14, 7, '#d9606a'); break;
    case 'frown': arc(g, x, y + 46, 44, Math.PI * 1.25, Math.PI * 1.75, 15); break;
    case 'wobble': stroke(g, [[x - 40, y + 10], [x - 22, y - 2], [x - 6, y + 10], [x + 10, y - 2], [x + 26, y + 10], [x + 40, y]], 12); break;
    case 'smirk': stroke(g, [[x - 30, y + 2], [x + 10, y + 4], [x + 38, y - 12]], 14); break;
    case 'teeth':
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 10; g.beginPath(); g.roundRect(x - 50, y - 14, 100, 34, 10); g.fill(); g.stroke();
      stroke(g, [[x - 48, y + 3], [x + 48, y + 3]], 6); for (const k of [-25, 0, 25]) stroke(g, [[x + k, y - 12], [x + k, y + 18]], 5); break;
    case 'shout': {
      const k = big;
      g.fillStyle = INK; g.beginPath(); g.moveTo(x - 52 * k, y - 18); g.quadraticCurveTo(x, y - 30, x + 52 * k, y - 18); g.quadraticCurveTo(x + 40 * k, y + 62 * k, x, y + 66 * k);
      g.quadraticCurveTo(x - 40 * k, y + 62 * k, x - 52 * k, y - 18); g.fill();
      oval(g, x, y + 44 * k, 26 * k, 14 * k, '#d9606a');
      g.fillStyle = '#fff'; g.fillRect(x - 36 * k, y - 22, 72 * k, 12);
      break;
    }
    case 'wail': g.fillStyle = INK; g.beginPath(); g.ellipse(x, y + 14, 44, 32, 0, Math.PI, 0); g.lineTo(x + 44, y + 30); g.quadraticCurveTo(x, y + 52, x - 44, y + 30); g.fill();
      oval(g, x, y + 34, 22, 9, '#d9606a'); break;
    case 'squiggle': stroke(g, [[x - 34, y + 4], [x - 16, y - 6], [x, y + 4], [x + 16, y - 6], [x + 34, y + 4]], 12); break;
    case 'tight': stroke(g, [[x - 34, y + 6], [x, y + 2], [x + 34, y + 6]], 15); break;
    case 'M': stroke(g, [[x - 26, y + 4], [x + 26, y + 4]], 14); break;
    case 'laugh': { // huge open D with teeth and tongue
      g.fillStyle = INK; g.beginPath(); g.moveTo(x - 66, y - 16); g.quadraticCurveTo(x, y - 6, x + 66, y - 16); g.quadraticCurveTo(x + 56, y + 78, x, y + 80); g.quadraticCurveTo(x - 56, y + 78, x - 66, y - 16); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(x - 56, y - 12); g.quadraticCurveTo(x, y - 2, x + 56, y - 12); g.lineTo(x + 52, y + 4); g.quadraticCurveTo(x, y + 12, x - 52, y + 4); g.fill();
      oval(g, x, y + 56, 34, 18, '#e2616e'); break;
    }
    case 'open_smile': {
      g.fillStyle = INK; g.beginPath(); g.moveTo(x - 50, y - 12); g.quadraticCurveTo(x, y - 4, x + 50, y - 12); g.quadraticCurveTo(x + 40, y + 52, x, y + 54); g.quadraticCurveTo(x - 40, y + 52, x - 50, y - 12); g.fill();
      oval(g, x, y + 36, 24, 12, '#e2616e'); break;
    }
    case 'nervous': // wide wobbly grin of clenched teeth
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 9; g.beginPath(); g.moveTo(x - 56, y - 6); g.quadraticCurveTo(x, y + 6, x + 56, y - 6); g.quadraticCurveTo(x + 50, y + 30, x, y + 32); g.quadraticCurveTo(x - 50, y + 30, x - 56, y - 6); g.fill(); g.stroke();
      stroke(g, [[x - 50, y + 10], [x - 30, y + 6], [x - 10, y + 14], [x + 10, y + 6], [x + 30, y + 14], [x + 50, y + 8]], 5); break;
    case 'grimace':
      g.fillStyle = '#fff'; g.strokeStyle = INK; g.lineWidth = 11; g.beginPath(); g.roundRect(x - 62, y - 18, 124, 44, 14); g.fill(); g.stroke();
      stroke(g, [[x - 60, y + 4], [x + 60, y + 4]], 6); for (const k of [-36, -12, 12, 36]) stroke(g, [[x + k, y - 16], [x + k, y + 24]], 5); break;
    case 'smug_grin': { // lopsided toothy grin, high on one side
      g.fillStyle = INK; g.beginPath(); g.moveTo(x - 54, y - 2); g.quadraticCurveTo(x, y + 8, x + 62, y - 30); g.quadraticCurveTo(x + 46, y + 50, x - 54, y - 2); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(x - 42, y + 2); g.quadraticCurveTo(x, y + 10, x + 52, y - 22); g.lineTo(x + 48, y - 8); g.quadraticCurveTo(x, y + 22, x - 38, y + 10); g.fill(); break;
    }
    case 'scream': oval(g, x, y + 20, 40, 56); oval(g, x, y + 52, 24, 14, '#e2616e'); break;
    case 'gasp': oval(g, x, y + 12, 26, 32); break;
    case 'sad_wobble': stroke(g, [[x - 46, y + 26], [x - 30, y + 8], [x - 14, y + 2], [x, y + 8], [x + 14, y + 2], [x + 30, y + 8], [x + 46, y + 26]], 13); break;
    case 'flat_side': stroke(g, [[x - 24, y + 2], [x + 26, y - 4]], 14); break;
    case 'evil': {
      g.fillStyle = INK; g.beginPath(); g.moveTo(x - 72, y - 26); g.quadraticCurveTo(x, y + 8, x + 72, y - 26); g.quadraticCurveTo(x + 40, y + 46, x, y + 46); g.quadraticCurveTo(x - 40, y + 46, x - 72, y - 26); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.moveTo(x - 60, y - 16); g.quadraticCurveTo(x, y + 14, x + 60, y - 16);
      for (let k = 6; k >= -6; k--) g.lineTo(x + k * 9.5, y + (k % 2 ? 22 : 10) - Math.abs(k) * 2.4);
      g.closePath(); g.fill(); break;
    }
    case 'pout': stroke(g, [[x - 12, y - 4], [x + 6, y + 4], [x - 12, y + 12]], 12); break;
    default: stroke(g, [[x - 30, y - 8], [x, y], [x + 30, y - 8]], 15); // flat
  }
}

function extras(g, ex, opts) {
  if (ex.blush || opts.blushAlways) { g.fillStyle = 'rgba(232,90,90,0.25)'; for (const x of [140, 372]) { g.beginPath(); g.ellipse(x, 300, 34, 18, 0, 0, Math.PI * 2); g.fill(); } }
  if (opts.freckles) { g.fillStyle = 'rgba(120,60,40,0.55)'; for (const [x, y] of [[132, 286], [150, 300], [118, 304], [380, 286], [362, 300], [394, 304]]) { g.beginPath(); g.arc(x, y, 4.5, 0, Math.PI * 2); g.fill(); } }
  if (opts.stubble) { g.fillStyle = 'rgba(60,40,30,0.18)'; g.beginPath(); g.ellipse(256, 400, 150, 70, 0, Math.PI, 0, true); g.fill(); }
  if (ex.blush === 2) { g.fillStyle = 'rgba(240,70,90,0.45)'; for (const x of [140, 372]) { g.beginPath(); g.ellipse(x, 300, 40, 20, 0, 0, Math.PI * 2); g.fill(); } }
  if (ex.flush) { g.fillStyle = 'rgba(210,40,40,0.22)'; g.beginPath(); g.ellipse(256, 170, 200, 70, 0, 0, Math.PI * 2); g.fill(); }
  if (ex.gloom) { for (const k of [0, 1, 2, 3, 4]) stroke(g, [[176 + k * 40, 96], [176 + k * 40, 136]], 9, 'rgba(70,90,200,0.75)'); }
  if (ex.tears === 2) { // two streams running down, edged so they read on any skin
    for (const x of [EX[0], EX[1]]) {
      g.fillStyle = 'rgba(90,180,255,0.95)'; g.strokeStyle = 'rgba(255,255,255,0.9)'; g.lineWidth = 5;
      g.beginPath(); g.moveTo(x - 10, 250); g.quadraticCurveTo(x - 18, 360, x - 10, 470); g.lineTo(x + 12, 470); g.quadraticCurveTo(x + 18, 360, x + 10, 250); g.closePath(); g.fill(); g.stroke();
    }
  } else if (ex.tears) { g.fillStyle = 'rgba(120,200,255,0.9)'; for (const x of [EX[0], EX[1]]) { g.beginPath(); g.roundRect(x - 10, 250, 20, 200, 10); g.fill(); } }
  if (ex.joy) { g.fillStyle = 'rgba(120,200,255,0.95)'; for (const [x, s] of [[EX[0] - 44, -1], [EX[1] + 44, 1]]) { g.beginPath(); g.moveTo(x, 214); g.quadraticCurveTo(x + s * 22, 246, x + s * 6, 256); g.quadraticCurveTo(x - s * 14, 246, x, 214); g.fill(); } }
  const drop = (x, y, k) => { g.fillStyle = 'rgba(120,200,255,0.97)'; g.strokeStyle = 'rgba(255,255,255,0.9)'; g.lineWidth = 4; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 26 * k, y + 50 * k, x, y + 58 * k); g.quadraticCurveTo(x - 26 * k, y + 50 * k, x, y); g.fill(); g.stroke(); };
  if (ex.sweat) drop(402, 110, 1);
  if (ex.sweat === 2) { drop(110, 150, 0.7); drop(430, 200, 0.6); }
  if (ex.vein) { // cartoon anger mark on the forehead corner
    g.strokeStyle = '#d0202a'; g.lineWidth = 10; g.lineCap = 'round';
    for (const [a, b, c, d] of [[384, 150, 398, 168], [416, 150, 402, 168], [384, 196, 398, 178], [416, 196, 402, 178]]) { g.beginPath(); g.moveTo(a, b); g.quadraticCurveTo((a + c) / 2 + 6, (b + d) / 2, c, d); g.stroke(); }
  }
  if (ex.shock) for (const [a, b, c, d] of [[96, 120, 70, 92], [86, 170, 56, 166], [416, 120, 442, 92], [426, 170, 456, 166]]) stroke(g, [[a, b], [c, d]], 8); // shock lines
  if (ex.sparkles) for (const [x, y, r] of [[96, 150, 16], [430, 140, 20], [452, 210, 10], [70, 220, 11]]) star(g, x, y, r, '#fff6b0');
  if (ex.fire) { g.fillStyle = 'rgba(255,150,40,0.35)'; for (const x of EX) { g.beginPath(); g.ellipse(x, EY + 4, 46, 40, 0, 0, Math.PI * 2); g.fill(); } }
  if (ex.bubble) { g.strokeStyle = 'rgba(120,200,255,0.95)'; g.fillStyle = 'rgba(200,235,255,0.55)'; g.lineWidth = 5; g.beginPath(); g.arc(300, 352, 22, 0, Math.PI * 2); g.fill(); g.stroke(); }
  if (ex.shade) { const sg = g.createLinearGradient(0, 70, 0, 190); sg.addColorStop(0, 'rgba(40,20,60,0.4)'); sg.addColorStop(1, 'rgba(40,20,60,0)'); g.fillStyle = sg; g.fillRect(60, 70, 392, 120); }
  if (opts.glasses) { g.strokeStyle = '#3a2a22'; g.lineWidth = 9; for (const x of EX) { g.beginPath(); g.arc(x, EY, 50, 0, Math.PI * 2); g.stroke(); } stroke(g, [[EX[0] + 50, EY - 6], [EX[1] - 50, EY - 6]], 8, '#3a2a22'); }
  if (opts.mustache) {
    g.fillStyle = opts.mustache;
    for (const s of [-1, 1]) { g.beginPath(); g.ellipse(256 + s * 38, 292, 44, 22, s * 0.25, 0, Math.PI * 2); g.fill(); }
    g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 4; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(256 + s * 38, 292, 44, 22, s * 0.25, 0, Math.PI * 2); g.stroke(); }
  }
}

function paint(g, st) {
  const ex = EXPRESSIONS[st.expr] || EXPRESSIONS.neutral;
  let o = st.opts || {};
  if (ex.glow || ex.browTilt2 !== undefined) o = { ...o, glow: ex.glow || o.glow, rim: ex.rim, _tilt2: ex.browTilt2 };
  EXPRESSIONS_PUPIL.k = ex.pupil || 1;
  for (const i of [0, 1]) drawEye(g, ex.eyes, i, st.blink, st.look || [0, 0], o);
  drawBrows(g, ex.brows || [0, 0], st.lift || 0, o);
  const loud = ['shout', 'wail', 'laugh', 'scream'].includes(ex.mouth);
  const m = st.viseme && st.viseme !== 'rest' ? (loud ? { A: 'shout', O: 'shout', E: 'shout', U: 'o', M: ex.mouth }[st.viseme] : st.viseme) : ex.mouth;
  drawMouth(g, m === 'M' && ex.mouth !== 'flat' ? ['smile', 'grin', 'open_smile', 'smug_grin'].includes(ex.mouth) ? 'soft' : 'M' : m, ex.mouthX || 0,
    loud && st.viseme ? { A: 1.05, O: 0.85, E: 0.92 }[st.viseme] || 1 : ex.quiet && st.viseme ? ex.quiet : 1);
  extras(g, ex, o);
}

export function faceTexture(st) {
  const key = JSON.stringify(st);
  if (cache.has(key)) return cache.get(key);
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d');
  // the decal spans 1.44 x 0.86 studs: squash x so circles stay round, and scale features up
  g.translate(256, 244); g.scale(0.62 * 1.36, 1.3); g.translate(-256, -256);
  paint(g, st);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  cache.set(key, tex);
  return tex;
}

// Front-wrapping decal for a head whose neck pivot is `head` (cylinder r=0.62, centre +0.62 up).
export function addFaceDecal(head, opts) {
  const geo = new THREE.CylinderGeometry(0.628, 0.628, 0.86, 48, 1, true, -1.15, 2.3);
  const m = new THREE.MeshStandardMaterial({ transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false });
  const mesh = new THREE.Mesh(geo, m);
  mesh.position.y = 0.6; mesh.name = 'FaceDecal'; mesh.renderOrder = 2;
  mesh.userData.opts = opts || {};
  head.add(mesh);
  return mesh;
}

export function setFace(decal, st) {
  st.opts = decal.userData.opts;
  const tex = faceTexture(st);
  if (decal.material.map === tex) return;
  decal.material.map = tex;
  const glow = !!(EXPRESSIONS[st.expr] || {}).glow;
  if (glow || decal.material.emissiveMap) { // v3 power eyes light up; everything else stays as before
    decal.material.emissive.set(glow ? '#ffffff' : '#000000'); decal.material.emissiveMap = glow ? tex : null; decal.material.emissiveIntensity = glow ? 1.0 : 1;
  }
  decal.material.needsUpdate = true;
}

// ---------------------------------------------------------------- automatic blink + lip flap
/** 0 open, 1 half, 2 closed. Deterministic blink schedule per actor seed. */
export function blinkAt(t, seed) {
  let a = Math.floor(seed * 1000) + 7, tt = 0.4 + (seed % 1) * 1.5;
  const r = () => { a = (a * 16807) % 2147483647; return a / 2147483647; };
  while (tt < t + 1) {
    const d = t - tt;
    if (d >= 0 && d < 0.05) return 1; if (d >= 0.05 && d < 0.11) return 2; if (d >= 0.11 && d < 0.16) return 1;
    tt += 2.0 + r() * 2.6;
  }
  return 0;
}
const VIS = ['A', 'E', 'O', 'M', 'A', 'U', 'E', 'A', 'M', 'O'];
const OPEN = ['A', 'E', 'O', 'A', 'U', 'E', 'A', 'O'];
/** Mouth shape at time t. `ranges` items are either [t0, t1] (free flap: changes every ~85 ms) or
 *  [t0, t1, syllables] (one spoken word: the mouth opens once per syllable and closes briefly between them;
 *  between words it rests on the expression's own mouth). Deterministic. */
export function visemeAt(t, seed, ranges) {
  for (const r of ranges || []) {
    const [a, b, n] = r;
    if (!(t >= a && t < b)) continue;
    if (n) {
      const d = (b - a) / n, k = Math.min(n - 1, Math.floor((t - a) / d)), f = (t - a - k * d) / d;
      if (f < 0.12 && k > 0) return 'M';               // lips meet between syllables
      const h = Math.abs(Math.sin((a * 31.7 + k) * 12.9898 + seed * 78.233) * 43758.5453) % 1;
      if (d < 0.07) return f < 0.5 ? OPEN[Math.floor(h * OPEN.length)] : 'U';
      return f > 0.82 && k === n - 1 ? 'U' : OPEN[Math.floor(h * OPEN.length)];
    }
    const k = Math.floor((t - a) / 0.085), h = Math.abs(Math.sin(k * 12.9898 + seed * 78.233) * 43758.5453) % 1;
    return VIS[Math.floor(h * VIS.length)];
  }
  return null;
}
