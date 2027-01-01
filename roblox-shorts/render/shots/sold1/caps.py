"""times.json + word times -> caps.json: [start, end, text, loud, key word]. White captions, CAPS when shouted, only the key word red."""
import json, re, difflib, sys
T, J, O = sys.argv[1:4]; at = json.load(open(T)); ws = [w for w in json.load(open(J))["words"] if w.get("type") == "word"]; n = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
KEY = open(sys.argv[4]).read().split() if len(sys.argv) > 4 else """school mine who paper sale sandwich earth planet cheese read horse good sir hook towed free back ate half diet piano peterson hear waved chain down where house both seagull hey leg throne ship return number nobody million one please receipt refund shrinking cute moms small thing chair trevor what chef not noodles best toast deal spins toaster fire blow bigger smoky jar out two pay full fifty lid fine cents friend basketball got button do find press okay sky again inch no late cheater running sorry mom another mommy yes nice crown give but now off about second spaceship monday landed soup sign relax sell sweeties us mikeeeeey""".split()
out = []; bad = []; left = set(KEY)
for s, e, who, _, _, tx in at:
    loud = bool(re.search(r"\[[^\]]*(scream|shout|boom)", tx)); tk = [w for w in re.sub(r"\[[^\]]*\]", "", tx).split() if n(w)]; W = [w for w in ws if s - .12 <= (w["start"] + w["end"]) / 2 <= e + .15]; a = [n(w) for w in tk]; b = [n(w["text"]) for w in W]; st = [None] * len(tk); en = [None] * len(tk)
    for o, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if o in ("equal", "replace") and j - i == l - k:
            for q in range(j - i): st[i + q], en[i + q] = W[k + q]["start"], W[k + q]["end"]
    known = [(-1, s)] + [(i, v) for i, v in enumerate(st) if v is not None] + [(len(tk), e)]; miss = sum(v is None for v in st)
    if miss: bad.append((round(s, 2), miss, " ".join(tk)))
    for i in range(len(tk)):
        if st[i] is None: p = [k for k in known if k[0] < i][-1]; q = [k for k in known if k[0] > i][0]; st[i] = p[1] + (q[1] - p[1]) * (i - p[0]) / (q[0] - p[0])
    st = [max(s, min(e, v)) for v in st]; st = [max(st[:i + 1]) for i in range(len(st))]
    hit = [i for i, w in enumerate(a) if w in KEY]; caps_ = [i for i, w in enumerate(tk) if w.strip(".,!?") .isupper() and len(n(w)) > 1]; key = (caps_ or hit or [len(tk) - 1])[-1]; cur = []
    for i, w in enumerate(tk):
        cur.append(i); L = len(" ".join(tk[c] for c in cur))
        if w[-1] in ".,!?" or len(cur) == 4 or L > 13 or i == len(tk) - 1: g = [tk[c].upper() if loud else tk[c] for c in cur]; out.append([st[cur[0]], (st[i + 1] if i + 1 < len(tk) else e), g, loud, cur.index(key) if key in cur else -1]); cur = []
for i, c in enumerate(out): c[0] = round(c[0] - .02, 3); c[1] = round(min(out[i + 1][0] - .02 if i + 1 < len(out) else 1e9, c[1] + .25), 3)
json.dump(out, open(O, "w")); print(len(out), "captions; shortest", min(round(c[1] - c[0], 2) for c in out), "; lines with guessed words:", bad)
