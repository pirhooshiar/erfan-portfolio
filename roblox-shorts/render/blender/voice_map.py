"""Fit a film to a new recording of its voice, without touching the shots.
python voice_map.py OLD.words.json NEW_ASR.json SCRIPT.txt OUT.words.json OUT_timemap.json
OLD = the words the shots were timed on; NEW_ASR = Fish's /v1/asr answer for the new recording; SCRIPT = the new text, one line per line (the opening's lines first).
Writes the caption words (script spelling, new times) and the time map [[film second, story second], ...]: one knot at the start of every phrase."""
import json, re, sys, difflib
NUM = [("two hundred and ninety-nine", "299"), ("three hundred and fifty", "350"), ("three hundredth", "300th"), ("eight hundred", "800"), ("five hundred", "500"), ("four hundred", "400"), ("three hundred", "300"), ("one thousand", "1000"), ("tenth", "10th")]
def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
def num(s):
    for a, b in NUM: s = re.sub(r"(?i)\b" + a + r"\b", b, s)
    return s
old = [w for w in json.load(open(sys.argv[1]))["words"] if w.get("type", "word") == "word"]; asr = json.load(open(sys.argv[2])); text = num(open(sys.argv[3]).read())
new = [(norm(x), s["start"] + (s["end"] - s["start"]) * i / n, s["start"] + (s["end"] - s["start"]) * (i + 1) / n) for s in asr["segments"] for q in [num(s["text"]).replace("1,000", "1000").split()] for n in [len(q)] for i, x in enumerate(q)]
sw = text.split(); m = difflib.SequenceMatcher(None, [norm(w) for w in sw], [n[0] for n in new], autojunk=False); out = [None] * len(sw)
for op, a, b, c, d in m.get_opcodes():
    if op != "insert" and d > c:
        for i in range(a, b): j = c + (i - a) * (d - c) // (b - a); out[i] = dict(text=sw[i], start=round(new[j][1], 3), end=round(new[j][2], 3), type="word")
    if op != "equal": print("check:", op, sw[a:b], "heard", [n[0] for n in new[c:d]])
assert all(out), [sw[i] for i, o in enumerate(out) if not o]
json.dump(dict(words=out), open(sys.argv[4], "w"))
m = difflib.SequenceMatcher(None, [norm(w["text"]) for w in out], [norm(w["text"]) for w in old], autojunk=False); knots = []
for a, b, n in m.get_matching_blocks():
    if n < 3: continue
    for i in range(n):
        k = a + i; phrase = k == 0 or re.search(r"[.,!?:]\"?$", out[k - 1]["text"]) or i == 0
        if phrase and (not knots or (out[k]["start"] - knots[-1][0] > .45 and old[b + i]["start"] - knots[-1][1] > .4)): knots.append([round(out[k]["start"], 3), old[b + i]["start"]])
json.dump(knots, open(sys.argv[5], "w")); sl = [((q[1] - p[1]) / (q[0] - p[0]), p) for p, q in zip(knots, knots[1:])]
print(len(knots), "knots; story seconds per film second: min %.2f max %.2f" % (min(sl)[0], max(sl)[0]), "fast:", [(round(s, 2), p) for s, p in sl if s > 1.25], "slow:", [(round(s, 2), p) for s, p in sl if s < .65])
