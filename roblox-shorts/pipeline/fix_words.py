"""Fix Scribe words that swallow the silence before them (captions then show a word too early).

Usage: python3 pipeline/fix_words.py episodes/epNN
For every word longer than 0.55 s, move its start to where the voice actually begins
(the first 20 ms frame inside the word louder than -35 dBFS). Run after each re-scribe, before render.py.
"""
import json, subprocess, sys
import numpy as np

EP = sys.argv[1]; SR = 16000
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{EP}/narration.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                   capture_output=True, check=True).stdout
a = np.frombuffer(r, np.float32)
D = json.load(open(f'{EP}/words.json')); n = 0
for w in D['words']:
    if w.get('type') != 'word' or w['end'] - w['start'] <= 0.55: continue
    db = lambda t: 20 * np.log10(np.sqrt(np.mean(a[int(t * SR):int((t + 0.02) * SR)] ** 2)) + 1e-9)
    # the word may start on the tail of the previous word: find the last quiet frame, then the first loud one after it
    ts = np.arange(w['start'], w['end'] - 0.1, 0.02)
    quiet = [t for t in ts if db(t) < -45]
    t = w['start']
    if quiet:
        t = next((u for u in np.arange(quiet[-1], w['end'], 0.01) if db(u) > -35), w['start'])
    if t - w['start'] > 0.1:
        print(f"  {w['text']!r}: start {w['start']:.2f} -> {t:.2f}"); w['start'] = round(t, 2); n += 1
json.dump(D, open(f'{EP}/words.json', 'w'))
print(f'fixed {n} stretched word(s)')
