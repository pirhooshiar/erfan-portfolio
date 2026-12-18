"""Re-time an animated episode after its narration is rewritten (owner rule: change the words, never the pictures).

Usage:
  python3 pipeline/retime.py map  episodes/epNN            # which shots each narrated line covers (for the Editor)
  python3 pipeline/retime.py apply episodes/epNN old_dir    # old_dir holds the OLD script.txt + words.json + shots.json

How: every shot cut is pinned to (line index, fraction of that line's spoken time) using the OLD narration.
The new narration must keep the same number of narrated lines in the same order; each cut is moved to the
same spot in the NEW line timing. Clip offsets stay. Run check_pacing.py + check_assets.py after.
"""
import difflib, json, re, sys

def lines_of(script):
    return [l.strip() for l in open(script).read().splitlines() if l.strip() and not l.startswith('#')]

def norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower())

def line_spans(script, words_json):
    """[(start, end)] per narrated line, aligning script tokens to STT words."""
    L = lines_of(script)
    toks, owner = [], []
    for i, l in enumerate(L):
        for t in re.findall(r"[\w']+", l):
            toks.append(norm(t)); owner.append(i)
    W = [w for w in json.load(open(words_json))['words'] if w.get('type') == 'word']
    ww = [norm(w['text']) for w in W]
    sm = difflib.SequenceMatcher(None, toks, ww, autojunk=False)
    t2w = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): t2w[a + k] = b + k
    spans = []
    for i in range(len(L)):
        idx = [t2w[k] for k in range(len(toks)) if owner[k] == i and k in t2w]
        if not idx: spans.append(None); continue
        spans.append((W[min(idx)]['start'], W[max(idx)]['end']))
    # fill gaps by interpolation
    for i, s in enumerate(spans):
        if s is None:
            prev = next((spans[j][1] for j in range(i - 1, -1, -1) if spans[j]), 0.0)
            nxt = next((spans[j][0] for j in range(i + 1, len(spans)) if spans[j]), prev + 1)
            spans[i] = (prev, nxt)
    return L, spans, (W[-1]['end'] if W else 0)

def locate(t, spans):
    """time -> (line index, fraction); between lines -> fraction 0 of the next line."""
    for i, (a, b) in enumerate(spans):
        if t < a: return i, 0.0
        if a <= t <= b: return i, (t - a) / max(0.01, b - a)
    return len(spans) - 1, 1.0

def place(pos, spans, gap_before=0.15):
    i, f = pos
    a, b = spans[i]
    if f == 0.0 and i > 0: a = max(spans[i - 1][1], a - gap_before)
    return round(a + f * (b - a), 2)

cmd, ep = sys.argv[1], sys.argv[2]
if cmd == 'map':
    L, spans, _ = line_spans(f'{ep}/script.txt', f'{ep}/words.json')
    S = json.load(open(f'{ep}/shots.json'))['shots']
    for i, (l, (a, b)) in enumerate(zip(L, spans)):
        shots = [s[2] for s in S if s[0] < b and (s[1] == "end" or s[1] > a)]
        print(f'{i + 1:2}. [{a:5.1f}-{b:5.1f}] {" + ".join(dict.fromkeys(shots))} | {l}')
elif cmd == 'apply':
    old = sys.argv[3]
    Lo, so, _ = line_spans(f'{old}/script.txt', f'{old}/words.json')
    Ln, sn, end = line_spans(f'{ep}/script.txt', f'{ep}/words.json')
    if len(Lo) != len(Ln): sys.exit(f'line count changed: old {len(Lo)} vs new {len(Ln)}: keep one new line per old line')
    D = json.load(open(f'{old}/shots.json'))
    shots = D['shots']
    cuts = [locate(s[1], so) for s in shots[:-1]]
    new_cuts = [place(c, sn) for c in cuts]
    t = 0.0
    import os, subprocess
    na = f'{ep}/narration.mp3'
    tail = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', na])) + 0.35 if os.path.exists(na) else end + 1.5
    for s, c in zip(shots, new_cuts + [round(tail, 2)]):   # last shot ends with mix.sh's tail
        s[0], s[1] = t, max(t + 0.4, c); t = s[1]
    json.dump(D, open(f'{ep}/shots.json', 'w'))
    print(f'retimed {len(shots)} shots to new narration ({end:.1f} s)')
