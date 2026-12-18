"""Rank a day's scripts by the Audience Panel's votes (Script Factory step 4).

Usage: python3 pipeline/tomatometer.py studio/scripts/<date> [--top 3]

Reads panel/*.json, one file per analyst:
  {"analyst": "Kid Viewer", "scripts": {"01_slug": {"scores": {"hook": 8, ... 10 keys},
   "verdict": "FRESH", "switch": ["...", "...", "..."], "theme": "spooky"}}}
Prints a ranked table (Tomatometer % FRESH, then average score) and writes shortlist.md with the top N,
avoiding more than 2 of the same theme in the top N.
"""
import glob, json, os, sys

D = sys.argv[1]
TOP = int(sys.argv[sys.argv.index('--top') + 1]) if '--top' in sys.argv else 3
KEYS = ['hook', 'clarity', 'bad_guy', 'momentum', 'jokes', 'boom', 'outcome', 'finish', 'makes_sense', 'can_make', 'heart', 'tell_a_friend']   # heart + tell_a_friend: rubric v2 (Dec 18); missing keys are skipped
panel = [json.load(open(f)) for f in sorted(glob.glob(f'{D}/panel/*.json'))]
if not panel: sys.exit('no panel/*.json yet')
rows = {}
for p in panel:
    for sid, v in p['scripts'].items():
        r = rows.setdefault(sid, {'fresh': 0, 'votes': 0, 'scores': [], 'switch': [], 'theme': v.get('theme', '')})
        r['votes'] += 1; r['fresh'] += v.get('verdict', '').upper() == 'FRESH'
        sc = [v['scores'].get(k) for k in KEYS if isinstance(v['scores'].get(k), (int, float))]
        if sc: r['scores'].append(sum(sc) / len(sc))
        r['switch'] += [f"{p['analyst']}: {s}" for s in v.get('switch', [])]
        r['theme'] = r['theme'] or v.get('theme', '')
for r in rows.values():
    r['tomato'] = round(100 * r['fresh'] / max(1, r['votes']))
    r['avg'] = round(sum(r['scores']) / max(1, len(r['scores'])), 2)
rank = sorted(rows.items(), key=lambda kv: (-kv[1]['tomato'], -kv[1]['avg']))
print(f"{'script':34} {'tomato':>6} {'avg':>5}  theme")
for sid, r in rank: print(f"{sid:34} {r['tomato']:>5}% {r['avg']:>5}  {r['theme']}")
short, themes = [], {}
for sid, r in rank:
    if len(short) == TOP: break
    if themes.get(r['theme'], 0) >= 2: continue
    short.append((sid, r)); themes[r['theme']] = themes.get(r['theme'], 0) + 1
with open(f'{D}/shortlist.md', 'w') as f:
    f.write(f'# Shortlist ({os.path.basename(D.rstrip("/"))}): top {TOP} of {len(rows)}\n\n')
    for sid, r in short:
        f.write(f"## {sid}: {r['tomato']}% fresh, avg {r['avg']} ({r['theme']})\nPanel says switch:\n")
        f.write(''.join(f'- {s}\n' for s in r['switch']) + '\n')
print('shortlist:', ', '.join(s for s, _ in short))
