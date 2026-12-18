"""Re-cut an animated episode: cut, reorder or replace narrated lines without new animation.

Usage: python3 pipeline/recut.py episodes/epNN recut.json

recut.json:
  {"base": "episodes/epNN/v_before",        # folder holding the OLD narration.mp3 + shots.json
   "items": [
     {"src": [a, b]},                       # keep old narration a..b (seconds) with the shots under it
     {"wav": "path.wav", "vis": [a, b]},    # NEW voice line; shows the old shots of a..b, retimed to the new line's length
     {"wav": "path.wav", "shots": [[0, 1.2, "s05_x", 0, 1.0, 1.08, [.5,.5], [.5,.5], 0, "", 0.4]]},  # new line, own shots (times relative)
     {"pad": 0.3}                           # silence; the previous shot holds
   ]}

Cut points should sit in the silence between lines (use retime.py map for line times).
Clip offsets follow the cut, so a clip keeps playing from where the kept piece starts.
New lines are gain-matched to the old narration. Writes narration.mp3 + shots.json (old ones must be in base).
Then: re-scribe words.json, mix.sh, render.py, check_assets.py, check_pacing.py.
"""
import json, subprocess, sys
import numpy as np

EP, EDL = sys.argv[1], json.load(open(sys.argv[2]))
BASE = EDL['base']
SR = 48000

def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()

def rms(a):
    a = a[np.abs(a) > 300 / 32768]
    return float(np.sqrt(np.mean(a ** 2))) if len(a) else 1.0

old = load(f'{BASE}/narration.mp3')
OLD_DUR = len(old) / SR
ref = rms(old)
D = json.load(open(f'{BASE}/shots.json'))
shots = [list(s) for s in D['shots']]
for s in shots:
    if s[1] == 'end': s[1] = OLD_DUR + 0.35
    while len(s) < 11: s.append('' if len(s) == 9 else 0)

def fade(a, n=int(0.012 * SR)):
    a = a.copy()
    if len(a) > 2 * n:
        a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
    return a

def map_shots(a, b, T, k=1.0):
    out = []
    for s in shots:
        s0, s1 = s[0], s[1]
        if s1 <= a or s0 >= b: continue
        x0, x1 = max(s0, a), min(s1, b)
        n = list(s)
        n[0] = round(T + (x0 - a) * k, 3); n[1] = round(T + (x1 - a) * k, 3)
        n[10] = round(float(s[10] or 0) + (x0 - s0), 3)
        out.append(n[:11] + [shots.index(s)])   # remember the original shot, so real cuts stay cuts
    return out

audio, new_shots, T = [], [], 0.0
for it in EDL['items']:
    if 'src' in it:
        a, b = it['src']
        seg = old[int(a * SR):int(min(b, OLD_DUR) * SR)]
        new_shots += map_shots(a, b, T)
    elif 'wav' in it:
        seg = load(it['wav']); seg *= ref / rms(seg)
        L = len(seg) / SR
        if 'vis' in it:
            a, b = it['vis']; new_shots += map_shots(a, b, T, L / (b - a))
        else:
            for s in it['shots']:
                n = list(s)[:11]; n[0] = round(T + s[0], 3); n[1] = round(T + min(s[1], L), 3); new_shots.append(n + [('new', T)])
    else:
        seg = np.zeros(int(it['pad'] * SR), np.float32)
        if new_shots: new_shots[-1][1] = round(T + len(seg) / SR, 3)
    audio.append(fade(seg)); T += len(seg) / SR

# tidy: close gaps, merge continuous pieces of the same clip, absorb slivers
new_shots.sort(key=lambda s: s[0])
for i in range(1, len(new_shots)): new_shots[i][0] = new_shots[i - 1][1]
merged = []
for s in new_shots:
    p = merged[-1] if merged else None
    if p and p[11] == s[11] and abs(p[10] + (p[1] - p[0]) - s[10]) < 0.05:
        p[1] = s[1]; continue
    if s[1] - s[0] < 0.45 and p:
        p[1] = s[1]; continue
    merged.append(s)
merged = [m[:11] for m in merged]
merged[0][0] = 0
merged[-1][1] = 'end'
D['shots'] = merged
json.dump(D, open(f'{EP}/shots.json', 'w'))
y = np.concatenate(audio)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                '-c:a', 'libmp3lame', '-b:a', '192k', f'{EP}/narration.mp3'], input=y.tobytes(), check=True)
print(f'narration {OLD_DUR:.2f}s -> {len(y) / SR:.2f}s, shots {len(shots)} -> {len(merged)}')
for s in merged: print(f'  {s[0]:7.2f} {s[1] if s[1] == "end" else round(s[1], 2):>7} {s[2]} off {s[10]}')
