"""Hype Editor's check: is the story moving, and is the hidden CTA in it?

Usage: python3 pipeline/check_story.py episodes/epNN

Reads script.txt (+ words.json if the narration exists) and fails on:
  - no '# Action: ___ (lever: ___)' header                    (hidden CTA rule, Dec 17)
  - the narrator asking for likes / subs / comments / follows  (CTA must be hidden)
  - last line with no question mark or "you/your" (the ending must turn to the viewer; a
    '(lever: part two)' episode, or one with a '# Pinned comment:' header, may end on a sting instead)
  - a 3-word phrase repeated within 2 lines, or an echo line     (owner: "repeating, filler")
  - filler words ("just", "really", "suddenly", "then I remembered", ...)
  - slow middle: words per second from 30 s to 70 s < 85% of the first 30 s
  - dead air: a gap over 1.3 s between narrated words (0.9-1.3 s is noted)
  - long sentences: average over 10 words per sentence (rival engine: ~7; Dec 17 playbook)
Notes (not fails) for the 8-step engine (studio/research/rival_playbook.md): "everyone except" hero
beat by ~25% of the script, overall pace under 3.6 words/s.
Also accepts a bare .txt path (Script Factory drafts): python3 pipeline/check_story.py drafts/01_x.txt
Owner rule (Dec 17): "Keep it moving. The first 20-30 s is good, then the middle is dull."
"""
import json, os, re, sys

EP = sys.argv[1]
SP = EP if EP.endswith('.txt') else f'{EP}/script.txt'
lines = open(SP).read().splitlines()
if EP.endswith('.txt'): EP = os.path.dirname(EP) or '.'
head = [l for l in lines if l.startswith('#')]
body = [l.strip() for l in lines if l.strip() and not l.startswith('#')]
text = ' '.join(body)
problems, notes = [], []

if not any(re.match(r'#\s*Action:\s*\w+.*lever:', l, re.I) for l in head):
    problems.append("no '# Action: ___ (lever: ___)' header: pick ONE hidden action before writing")

ask = re.compile(r"\b(like|subscribe|subscribed|comment|comments|follow|hit the bell|smash)\b", re.I)
for l in body[-3:]:
    if ask.search(l):
        problems.append(f'CTA is not hidden, the narrator asks for it: "{l}"')
last = body[-1] if body else ''
loop = any(re.search(r'lever:\s*(part two|next part)', l, re.I) for l in head)   # a part-two cliffhanger may end on an open loop
loop = loop or any(re.match(r'#\s*pinned comment:', l, re.I) for l in head)       # Dec 19 panel: the debate question lives in the pinned comment, not spoken
if not loop and '?' not in last and not re.search(r'\byou(r)?\b', last, re.I):
    problems.append(f'last line does not turn to the viewer (no question, no "you/your"): "{last}"')

swear = re.compile(r"\b(damn|hell|crap|shit\w*|fuck\w*|ass|asshole|bitch\w*|bastard|piss\w*|dick)\b", re.I)   # owner Dec 18: no cussing; write [BEEP]
for i, l in enumerate(body):
    if swear.search(l): problems.append(f'swear word in line {i + 1} (demonetization risk): write [BEEP] instead: "{l}"')
if any('[BEEP]' in l for l in body[:3]): problems.append('[BEEP] in the first lines: keep beeps out of the first 10 s (ad-safety)')
filler = ['just', 'really', 'very', 'suddenly', 'basically', 'actually', 'kind of', 'sort of',
          'then i remembered', 'little did', 'and then', 'all of a sudden']
low = ' ' + re.sub(r'[^\w\s\']', ' ', text.lower()) + ' '
for f in filler:
    n = low.count(f' {f} ')
    if n: problems.append(f'filler "{f}" x{n}: cut it or replace it with action')

first = re.findall(r"[\w']+", body[0].lower()) if body else []
rule = {' '.join(first[i:i+3]) for i in range(len(first) - 2)}   # the world rule may come back at the end
# Repeats close together (within 2 lines) = stalling ("closer. And closer."): FAIL.
# A phrase that comes back later is a callback/motif ("under my bed"): note only.
toks = [re.findall(r"[\w']+", l.lower()) for l in body]
grams = {}
for li, tk in enumerate(toks):
    for i in range(len(tk) - 2):
        grams.setdefault(' '.join(tk[i:i+3]), []).append(li)
for g, at in grams.items():
    if len(at) < 2 or g in rule: continue
    close = [b for a, b in zip(at, at[1:]) if b - a <= 2]
    if close: problems.append(f'"{g}" repeats within 2 lines (line {close[0] + 1}): say it once, then move on')
    else: notes.append(f'callback "{g}" x{len(at)} (fine if it pays off at the end)')
for a, b in zip(toks, toks[1:]):   # word echo: "And closer." after "It crawled closer."
    if len(b) <= 3 and b and a and b[-1] == a[-1] and len(b[-1]) > 3:
        problems.append(f'echo line "{" ".join(b)}" repeats the line before: cut it')

sents = [s for s in re.split(r'[.!?…]+', text) if re.search(r'\w', s)]
avg = sum(len(re.findall(r"[\w']+", s)) for s in sents) / max(1, len(sents))
notes.append(f'sentences: {len(sents)}, average {avg:.1f} words (rival engine ~7)')
if avg > 10: problems.append(f'sentences too long (average {avg:.1f} words): cut to <= 10, rival engine runs ~7')
words = re.findall(r"[\w']+", text.lower())
cut = ' '.join(words[:max(40, len(words) // 4)])
if not re.search(r'\b(except|but not|everyone but|nobody but|all but)\b', cut):
    notes.append('engine step 3: no "everyone... except [hero]" beat in the first quarter (fine if the hero is set apart another way)')

wp = f'{EP}/words.json'
if SP == f'{EP}/script.txt' and os.path.exists(wp):   # timing only for a real episode
    W = [w for w in json.load(open(wp))['words'] if w.get('type') == 'word']
    end = W[-1]['end'] if W else 0
    def rate(a, b):
        n = sum(1 for w in W if a <= w['start'] < b)
        return n / max(0.1, min(b, end) - a)
    r1, r2 = rate(0, 30), rate(30, 70)
    notes.append(f'pace: {r1:.2f} words/s in 0-30 s, {r2:.2f} words/s in 30-70 s, length {end:.1f} s')
    if end and len(W) / end < 3.6: notes.append(f'overall pace {len(W)/end:.2f} words/s: rival engine runs ~4.1; tighten lines or speed the voice')
    if end > 45 and r2 < 0.85 * r1:
        problems.append(f'slow middle: {r2:.2f} words/s vs {r1:.2f} in the opening (want >= 85%)')
    for a, b in zip(W, W[1:]):
        gap = b['start'] - a['end']
        msg = f'pause {gap:.1f} s at {a["end"]:.1f} s (after "{a["text"]}")'
        if gap > 1.3: problems.append('dead air: ' + msg)
        elif gap > 0.9: notes.append(msg + ': OK only for a punchline or the CTA beat')

for n in notes: print(n)
for p in problems: print('FAIL:', p)
print('story OK: keep it moving' if not problems else f'{len(problems)} story problem(s): send back to the Script Writer / Voice')
sys.exit(1 if problems else 0)
