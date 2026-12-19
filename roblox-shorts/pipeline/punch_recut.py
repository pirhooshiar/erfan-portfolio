"""Apply voice-only line edits to an ANIMATED episode (no new clips, no credits).

Usage: python3 pipeline/punch_recut.py episodes/epNN edits.json [--speed 1.2] [--dry]

edits.json: {"edits": [{"op": "replace"|"add_after"|"delete", "line": i, "new": "text"}, ...]}  (i = line_times index)

What it does:
  1. backs up narration/shots/words/line_times/script to <ep>/v_punch_before/ (first run only)
  2. records each new line with line_tts.py (with the lines around it as context)
  3. builds a recut.json and runs recut.py: a replaced line keeps its own shots (retimed);
     an added line keeps the shot that was on screen (held across both lines, not replayed)
  4. any clip that would now run out gets fx 'slow:K' (>= 0.5) instead of freezing
  5. rewrites script.txt, re-scribes words.json, rebuilds line_times.json
Then run: pipeline/mix.sh, render.py, check_assets.py, check_pacing.py.
"""
import json, os, shutil, subprocess, sys

EP, EDITS = sys.argv[1], json.load(open(sys.argv[2]))['edits']
SPEED = float(sys.argv[sys.argv.index('--speed') + 1]) if '--speed' in sys.argv else 1.2
HERE = os.path.dirname(os.path.abspath(__file__))
BK = f'{EP}/v_punch_before'
if not os.path.isdir(BK):
    os.makedirs(BK)
    for f in ['narration.mp3', 'shots.json', 'words.json', 'line_times.json', 'script.txt', 'audio_mix.mp3']:
        if os.path.exists(f'{EP}/{f}'): shutil.copy(f'{EP}/{f}', BK)
LT = json.load(open(f'{BK}/line_times.json'))
TXT = [l[3] for l in LT]
N = len(LT)
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{BK}/narration.mp3']))
def cut_after(i): return dur if i >= N - 1 else round((LT[i][2] + LT[i + 1][1]) / 2, 3)
def cut_before(i): return 0.0 if i == 0 else cut_after(i - 1)

# 1. record
wdir = f'{EP}/.punch'; os.makedirs(wdir, exist_ok=True)
for k, e in enumerate(EDITS):
    i = e['line']
    if e['op'] == 'delete': e['len'] = 0; continue
    prev = TXT[i] if e['op'] == 'add_after' else (TXT[i - 1] if i else '')
    nxt = TXT[i + 1] if i + 1 < N else ''
    e['wav'] = f'{wdir}/e{k}.wav'
    if '--dry' not in sys.argv or not os.path.exists(e['wav']):
        out = subprocess.run([sys.executable, f'{HERE}/line_tts.py', e['wav'], e['new'], '--prev', prev, '--next', nxt,
                              '--speed', str(SPEED)], capture_output=True, text=True, check=True).stdout.strip()
        print(f'line {i} {e["op"]}: {out}')
    e['len'] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', e['wav']]))

# 2. recut plan
items, pos = [], 0.0
holds = []   # (shot name, new time span) of added lines, to merge into the shot before
for e in sorted(EDITS, key=lambda e: (e['line'], e['op'] == 'add_after')):
    i = e['line']
    if e['op'] == 'delete':
        a = cut_before(i)
        if a > pos: items.append({'src': [pos, a]})
        pos = cut_after(i); continue
    if e['op'] == 'replace':
        a, b = cut_before(i), cut_after(i)
        if a > pos: items.append({'src': [pos, a]})
        items += [{'pad': 0.25}, {'wav': e['wav'], 'vis': [LT[i][1], LT[i][2]]}, {'pad': 0.25}]
        pos = b
    else:
        a = cut_after(i)
        if a > pos: items.append({'src': [pos, a]})
        items += [{'pad': 0.12}, {'wav': e['wav'], 'shots': [[0, e['len'], '__HOLD__', 0, 1.0, 1.0, [.5, .5], [.5, .5], 0, '', 0]]}, {'pad': 0.12}]
        pos = a
if pos < dur: items.append({'src': [pos, dur]})
plan = {'base': BK, 'items': items}
json.dump(plan, open(f'{wdir}/recut.json', 'w'), indent=1)
subprocess.run([sys.executable, f'{HERE}/recut.py', EP, f'{wdir}/recut.json'], check=True, stdout=subprocess.DEVNULL)

# 3. hold: merge '__HOLD__' pieces into the shot before; then slow clips that would run out
D = json.load(open(f'{EP}/shots.json')); S = D['shots']
out = []
for s in S:
    if s[2] == '__HOLD__' and out: out[-1][1] = s[1]; continue
    out.append(s)
for k in range(1, len(out)):  # neighbours of the same clip that recut split: join them
    pass
def clipdur(n):
    p = f'{EP}/images/{n}.mp4'
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p])) if os.path.exists(p) else None
nar = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{EP}/narration.mp3']))
for s in out:
    cl = clipdur(s[2]); end = s[1] if s[1] != 'end' else nar + 0.35
    if cl is None: continue
    span = end - s[0]; off = float(s[10] or 0)
    if off + span > cl - 0.05:
        k = max(0.5, round((cl - 0.08 - off) / span, 2))
        fx = [x for x in (s[9] or '').split(';') if x and not x.startswith('slow:')] + [f'slow:{k}']
        s[9] = ';'.join(fx)
        print(f'  slow {s[2]} x{k} ({span:.2f}s on {cl - off:.2f}s of clip)')
D['shots'] = out; json.dump(D, open(f'{EP}/shots.json', 'w'))

# 4. script.txt
lines = open(f'{BK}/script.txt').read().split('\n')
idx = [j for j, l in enumerate(lines) if l.strip() and not l.startswith('#')]
for _, e in sorted(enumerate(EDITS), key=lambda ke: (-ke[1]['line'], -ke[0])):  # same line: insert last-first so order holds
    j = idx[e['line']]
    if e['op'] == 'replace': lines[j] = e['new']
    elif e['op'] == 'delete': del lines[j]
    else: lines.insert(j + 1, e['new'])
open(f'{EP}/script.txt', 'w').write('\n'.join(lines))

# 5. words + line_times
w = subprocess.check_output(['curl', '-sf', 'https://api.elevenlabs.io/v1/speech-to-text', '-H', 'xi-api-key: dummy',
                             '-F', 'model_id=scribe_v1', '-F', f'file=@{EP}/narration.mp3'])
open(f'{EP}/words.json', 'wb').write(w)
src = open(f'{HERE}/retime.py').read().split('\ncmd, ep =')[0]
g = {}; exec(src, g)
L, sp, _ = g['line_spans'](f'{EP}/script.txt', f'{EP}/words.json')
json.dump([[k, a, b, L[k]] for k, (a, b) in enumerate(sp)], open(f'{EP}/line_times.json', 'w'))
print(f'narration {dur:.2f}s -> {nar:.2f}s; {len(EDITS)} edits; next: mix.sh, render.py, checks')
