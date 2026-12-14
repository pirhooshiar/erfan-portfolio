// All sounds are synthesized here, so the game ships no audio files.
let ctx = null, master = null, noiseBuf = null;

export function unlock() {
  if (!ctx) {
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    master = ctx.createGain(); master.gain.value = 0.8; master.connect(ctx.destination);
    noiseBuf = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const d = noiseBuf.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  }
  if (ctx.state === 'suspended') ctx.resume();
}
const now = () => ctx.currentTime;

function tone(freq, dur, { type = 'sine', vol = 0.3, at = 0, slide = 0, attack = 0.005 } = {}) {
  if (!ctx) return;
  const t = now() + at, o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type; o.frequency.setValueAtTime(freq, t);
  if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(20, freq * slide), t + dur);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + attack);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(g); g.connect(master); o.start(t); o.stop(t + dur + 0.05);
}
function noise(dur, { vol = 0.3, at = 0, type = 'bandpass', freq = 1000, q = 1, attack = 0.005, sweep = 0 } = {}) {
  if (!ctx) return;
  const t = now() + at, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = noiseBuf; s.loop = true;
  f.type = type; f.frequency.setValueAtTime(freq, t); f.Q.value = q;
  if (sweep) f.frequency.exponentialRampToValueAtTime(freq * sweep, t + dur);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + attack);
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  s.connect(f); f.connect(g); g.connect(master);
  s.start(t, Math.random()); s.stop(t + dur + 0.05);
}

export const sfx = {
  tick() { tone(1800, 0.04, { type: 'triangle', vol: 0.08 }); },
  select() { tone(880, 0.12, { type: 'triangle', vol: 0.2 }); tone(1320, 0.18, { type: 'triangle', vol: 0.18, at: 0.07 }); },
  back() { tone(660, 0.1, { type: 'triangle', vol: 0.18 }); tone(440, 0.14, { type: 'triangle', vol: 0.16, at: 0.06 }); },
  boot() { [523, 659, 784, 1046].forEach((f, i) => tone(f, 0.6, { type: 'triangle', vol: 0.16, at: i * 0.09 })); tone(1568, 1.2, { vol: 0.08, at: 0.4 }); },
  join() { [784, 988, 1318].forEach((f, i) => tone(f, 0.25, { type: 'square', vol: 0.06, at: i * 0.07 })); },
  whoosh(p = 0.6) { noise(0.25 + p * 0.2, { vol: 0.15 + p * 0.25, freq: 500, sweep: 4, q: 0.8, attack: 0.06 }); },
  thud() { tone(90, 0.25, { vol: 0.5, slide: 0.5 }); noise(0.08, { vol: 0.2, freq: 400 }); },
  roll(dur = 2) { noise(dur, { vol: 0.12, type: 'lowpass', freq: 180, attack: 0.2 }); },
  pins(n = 10) {
    for (let i = 0; i < Math.min(n, 10) + 3; i++) {
      const at = Math.random() * 0.35;
      noise(0.12, { vol: 0.25, freq: 1800 + Math.random() * 2500, q: 6, at });
      tone(400 + Math.random() * 500, 0.1, { type: 'square', vol: 0.04, at });
    }
    tone(120, 0.3, { vol: 0.4, slide: 0.5 });
  },
  crack() { noise(0.06, { vol: 0.7, freq: 2500, q: 0.7 }); tone(220, 0.12, { type: 'square', vol: 0.15, slide: 0.4 }); },
  pop() { noise(0.05, { vol: 0.5, freq: 1200, q: 2 }); tone(500, 0.06, { vol: 0.2 }); },
  bounce() { tone(300, 0.08, { vol: 0.2, slide: 0.6 }); },
  net() { noise(0.2, { vol: 0.2, freq: 800, q: 3 }); },
  cheer(level = 1, dur = 2.5) {
    noise(dur, { vol: 0.12 * level, freq: 1100, q: 0.5, attack: 0.3 });
    noise(dur, { vol: 0.08 * level, freq: 2400, q: 0.7, attack: 0.4 });
    for (let i = 0; i < 6 * level; i++) tone(700 + Math.random() * 700, 0.25, { type: 'sawtooth', vol: 0.015, at: Math.random() * dur * 0.6, slide: 1.3 });
  },
  aww() { noise(1.2, { vol: 0.1, freq: 600, q: 0.6, attack: 0.2, sweep: 0.6 }); },
  fanfare() { [523, 659, 784, 1046, 784, 1046].forEach((f, i) => tone(f, i === 5 ? 0.6 : 0.16, { type: 'square', vol: 0.07, at: i * 0.11 })); },
  whistle() { tone(2600, 0.35, { vol: 0.12 }); tone(2650, 0.35, { vol: 0.08, at: 0.02 }); }
};
