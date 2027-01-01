"""sold2_sound.py base.wav cues.txt out.wav : the small sound effects, quiet, under the approved mix (its music and voice are not touched)"""
import sys, os, numpy as np; from scipy.io import wavfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../bvg_src")); import sfx_lib as L
sr, x = wavfile.read(sys.argv[1]); assert sr == L.SR, (sr, L.SR); x = x.astype(np.float64) / 32768; x = x if x.ndim == 2 else np.stack([x, x], 1); rng = np.random.default_rng(5); f = np.zeros(len(x))
import assemble_bvg as AB
for k, t, v in L.cues(sys.argv[2]):
    s = getattr(AB.E, "sfx_" + k)(rng) if k in ("click", "chime", "ting") else L.make(k, rng); i = int(t * sr); s = np.asarray(s)[: max(0, len(x) - i)]; f[i:i + len(s)] += s * v * .33
y = x + f[:, None]; p = np.abs(y).max(); y = y if p < .97 else np.where(np.abs(y) > .9, np.sign(y) * (.9 + .07 * np.tanh((np.abs(y) - .9) / .07)), y)
r = lambda z: round(20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9), 1); print("mix", r(x), "effects", r(f[np.abs(f) > 1e-3]), "peak", round(float(np.abs(y).max()), 3)); wavfile.write(sys.argv[3], sr, (y * 32767).astype(np.int16))
