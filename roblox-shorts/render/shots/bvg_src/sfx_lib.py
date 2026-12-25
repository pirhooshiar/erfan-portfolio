"""Cartoon sound effects, synthesized (no samples, no downloads). make(kind, rng) returns a float32 mono array at 44.1 kHz, peak about 0.5.
Kinds: whoosh, whip, pop, boing, thud, step, splash, sparkle, poof, sneeze, zap, slide_up, slide_down, tick, buzz, tada, clap, cheer, squeak, door, drip, rumble.
Used by assemble_bvg.build_audio for any kind that is not click/chime/ting. Keep them short and under the voice: the caller sets the volume."""
import numpy as np
SR = 44100
def _t(d): return np.arange(int(d * SR)) / SR
def _env(n, a, r): e = np.ones(n); i = max(1, int(a * SR)); j = max(1, int(r * SR)); e[:i] = np.linspace(0, 1, i); e[-j:] *= np.linspace(1, 0, j); return e
def _noise(rng, n): return rng.standard_normal(n)
def _lp(x, k):  # one-pole low-pass, k in (0, 1]; k may be an array (a sweep)
    y = np.empty_like(x); s = 0.0; ks = np.broadcast_to(k, x.shape)
    for i in range(len(x)): s += ks[i] * (x[i] - s); y[i] = s
    return y
def _hp(x, k): return x - _lp(x, k)
def _sweep(f0, f1, d, curve=1.0): t = _t(d); f = f0 + (f1 - f0) * (t / d) ** curve; return np.sin(2 * np.pi * np.cumsum(f) / SR)
def _norm(x, peak=.5): m = np.abs(x).max(); return (x * (peak / m) if m > 0 else x).astype(np.float32)
def whoosh(rng, d=.38):  # air rushing past: noise through a low-pass that opens then closes
    n = int(d * SR); k = .02 + .5 * np.sin(np.linspace(0, np.pi, n)) ** 2; return _norm(_lp(_noise(rng, n), k) * np.sin(np.linspace(0, np.pi, n)) ** 1.5)
def whip(rng): return whoosh(rng, .16)
def pop(rng): t = _t(.09); return _norm(_sweep(900, 220, .09, .5) * np.exp(-t / .02) + .3 * _noise(rng, len(t)) * np.exp(-t / .004))
def boing(rng):  # a spring: pitch wobbles and falls
    d = .55; t = _t(d); f = 260 * (1 + .35 * np.sin(2 * np.pi * 11 * t) * np.exp(-t / .25)) * (1 - .25 * t / d); return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .2))
def thud(rng): t = _t(.28); return _norm(_sweep(150, 45, .28, .6) * np.exp(-t / .07) + .25 * _lp(_noise(rng, len(t)), .08) * np.exp(-t / .03))
def step(rng): t = _t(.07); return _norm(_lp(_noise(rng, len(t)), .18) * np.exp(-t / .015) + .5 * _sweep(200, 90, .07) * np.exp(-t / .02), .35)
def splash(rng): n = int(.6 * SR); t = _t(.6)[:n]; return _norm(_hp(_lp(_noise(rng, n), .45), .05) * np.exp(-t / .16) * _env(n, .01, .3))
def sparkle(rng):  # four rising glints
    out = np.zeros(int(.7 * SR))
    for i, f in enumerate((2093, 2637, 3136, 4186)): t = _t(.4); s = np.sin(2 * np.pi * f * t) * np.exp(-t / .12); a = int(i * .07 * SR); out[a:a + len(s)] += s[:len(out) - a]
    return _norm(out, .4)
def poof(rng): n = int(.42 * SR); t = _t(.42)[:n]; return _norm(_lp(_noise(rng, n), np.linspace(.35, .03, n)) * np.exp(-t / .12) + .6 * np.pad(pop(rng), (0, n))[:n])
def sneeze(rng):  # "ah... CHOO": a short breath in, then a burst
    a = _lp(_noise(rng, int(.22 * SR)), np.linspace(.05, .3, int(.22 * SR))) * np.linspace(0, .5, int(.22 * SR)); n = int(.34 * SR); t = _t(.34)[:n]
    b = _hp(_lp(_noise(rng, n), np.linspace(.7, .12, n)), .03) * np.exp(-t / .09) + .5 * _sweep(520, 240, .34)[:n] * np.exp(-t / .06); return _norm(np.concatenate([a, np.zeros(int(.04 * SR)), b * 1.6]))
def zap(rng): t = _t(.2); return _norm(np.sign(_sweep(1800, 300, .2, .5)) * np.exp(-t / .07) * .6 + .2 * _noise(rng, len(t)) * np.exp(-t / .03), .4)
def slide_up(rng): t = _t(.3); return _norm(_sweep(300, 1200, .3, 1.6) * _env(len(t), .01, .06), .4)
def slide_down(rng): t = _t(.45); return _norm(_sweep(900, 180, .45, .7) * _env(len(t), .01, .1), .4)
def tick(rng): t = _t(.03); return _norm(np.sin(2 * np.pi * 2400 * t) * np.exp(-t / .006), .4)
def buzz(rng): t = _t(.32); return _norm(np.sign(np.sin(2 * np.pi * 110 * t)) * _env(len(t), .005, .05) * .5 + .3 * np.sign(np.sin(2 * np.pi * 165 * t)), .35)
def tada(rng):  # a tiny fanfare: three notes of a major chord, then all together
    out = np.zeros(int(.9 * SR))
    for i, (f, a) in enumerate(((523, 0), (659, .09), (784, .18), (1047, .27), (523, .27), (784, .27))): t = _t(.55); s = (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t)) * np.exp(-t / .22); k = int(a * SR); out[k:k + len(s)] += s[:len(out) - k]
    return _norm(out, .45)
def clap(rng): t = _t(.06); return _norm(_hp(_noise(rng, len(t)), .3) * np.exp(-t / .012), .4)
def cheer(rng):  # a small crowd: many claps scattered over a second with a noise swell
    n = int(1.3 * SR); out = .25 * _hp(_lp(_noise(rng, n), .3), .05) * np.sin(np.linspace(0, np.pi, n)) ** 1.2
    for k in rng.integers(0, n - int(.07 * SR), 46): c = clap(rng) * rng.uniform(.3, 1); out[k:k + len(c)] += c
    return _norm(out, .45)
def squeak(rng): t = _t(.14); return _norm(_sweep(1500, 2300, .14, .6) * _env(len(t), .01, .05), .3)
def door(rng): t = _t(.5); f = 190 + 60 * np.sin(2 * np.pi * 3 * t); creak = (2 * ((np.cumsum(f) / SR) % 1) - 1) * _env(len(t), .05, .2) * .3; return _norm(np.concatenate([_hp(creak, .1), thud(rng) * .9]), .4)
def drip(rng): t = _t(.12); return _norm(_sweep(1300, 700, .12, .4) * np.exp(-t / .03), .3)
def rumble(rng): n = int(.9 * SR); return _norm(_lp(_noise(rng, n), .012) * _env(n, .15, .4), .5)
KINDS = {k: v for k, v in globals().items() if callable(v) and not k.startswith("_")}
# the words the sound-cue lists use -> (the sound here, its level)
CUE = {"puff": ("poof", .35), "splat": ("splash", .5), "spit": ("pop", .5), "tap": ("click", .55), "creak": ("door", .35), "sniff": ("whip", .3), "inhale": ("whip", .35), "gasp": ("whip", .4), "tension": ("slide_up", .3), "strain": ("slide_up", .25), "crowd_clap": ("cheer", .45), "crowd_gasp": ("whoosh", .4),
       "sting": ("thud", .8), "snip": ("click", .5), "slip": ("slide_down", .4), "slide": ("slide_down", .4), "shutter": ("click", .6), "shiver": ("tick", .35), "roll": ("rumble", .35), "rip": ("whip", .5), "power_swirl": ("whoosh", .5), "power_hum": ("slide_up", .3), "power_burst": ("poof", .55), "rustle": ("whip", .3),
       "paper": ("whip", .35), "flutter": ("whip", .3), "flick": ("click", .4), "clatter": ("step", .7), "clap": ("clap", .6), "chew": ("squeak", .25), "blow": ("whoosh", .4), "blink": ("tick", .3), "crackle": ("zap", .2), "zap": ("zap", .4), "slam": ("thud", .8), "swirl": ("whoosh", .5), "squelch": ("drip", .5), "catch": ("thud", .45),
       "sneeze": ("sneeze", .7), "whoosh": ("whoosh", .4), "pop": ("pop", .45), "boing": ("boing", .4), "thud": ("thud", .6), "footsteps": ("step", .4), "splash": ("splash", .5), "sparkle": ("sparkle", .35), "door": ("door", .45), "tick": ("tick", .35)}  # voices and crowds talking (laugh, hush, murmur) have no sound here: left out
def cues(path):
    """a sound-cue list ("12.30 thud note" or "12.30-13.10 footsteps note") as (kind, time, level) for build_audio"""
    out = []
    for l in open(path):
        p = l.split(None, 2)
        if len(p) < 2 or not p[0][0].isdigit() or p[1] not in CUE: continue
        a, _, b = p[0].partition("-"); k, v = CUE[p[1]]; out.append((k, float(a), v)); t = float(a)
        while b and p[1] in ("footsteps", "tick") and t + (g := .3 if p[1] == "footsteps" else .12) < float(b): t += g; out.append((k, t, v * .8))
    return out
def make(kind, rng): return KINDS[kind](rng)
if __name__ == "__main__":  # python sfx_lib.py out.wav : every kind in a row, to listen to
    import sys; from scipy.io import wavfile; rng = np.random.default_rng(3); x = np.concatenate([np.concatenate([make(k, rng), np.zeros(int(.35 * SR), np.float32)]) for k in KINDS]); wavfile.write(sys.argv[1], SR, (x * 32767).astype(np.int16)); print(list(KINDS), round(len(x) / SR, 1), "s")
