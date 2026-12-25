# The motion layer of Sneeze: easing, a gesture library, the word beats for talk acting, game-style FX and the town's background life. Loaded by sneeze.py just before sneeze_shots.py.
# A gesture is a list of items laid over a pose by gmix(): a dict is ADDED (degrees; "sq" multiplies), a (target, k) pair BLENDS the pose toward target by k (k may overshoot past 1).
# Every gesture takes the shot clock t and its own start t0, and carries its own anticipation (a 2-4 frame dip the other way), overshoot and settle.
pi = math.pi
# ---------------- hair (Dec 25): more styles and brighter colours for classmates, crowd and neighbours. Only hair= and style= of people in cast.py are overridden, in memory;
# cast.py itself is not touched. Max, his mom and dad, Pip, grandpa (the barber) and grandpal keep their hair; named grown-ups keep natural colours.
_T = cast.soft_hair.TINT
HAIR = dict(finn=("spiky", _T["blonde"]), sam=("spiky", _T["silver"]), june=("buns", _T["purple"]), curly=("afro", _T["copper"]), junie=("puffs", _T["black"] + ("#3fb8ff",)), milo=("hawk", _T["green"]), kid2=("swoop", _T["blue"]),
            jdad=("choppy", None), gramps=("swoop", None))  # (None: their own natural colour, only the cut changes, so that no two people share both cut and colour)
NEWKIDS = dict(  # four more classmates, each a copy of a kid from cast.py with other clothes and hair: name=(copy of, style, hair, shirt, shirt shade, trousers)
    ava=("finn", "bob", _T["teal"], "#e8604a", "#cf5140", "#3a3f5a"), zoe=("junie", "braids", _T["brown"] + ("#ffc04a",), "#3f7fd0", "#356cb4", "#2e3a52"),
    lena=("june", "waves", _T["black"] + ("#8a5cff",), "#f1ede2", "#ddd8cb", "#5a4a86"), ruby=("milo", "pony", _T["red"], "#2f9e6a", "#27875a", "#3b3a44"))
for _w, (_st, _h) in HAIR.items(): cast.CAST[_w] = dict(cast.CAST[_w], style=_st, **({"hair": _h} if _h else {}))
for _w, (_b, _st, _h, _c, _c2, _l) in NEWKIDS.items(): cast.CAST[_w] = dict({k: v for k, v in cast.CAST[_b].items() if k != "ears"}, style=_st, hair=_h, cloth=_c, cloth2=_c2, legs=_l); SCALE[_w] = SCALE[_b]
KIDS = KIDS + tuple(NEWKIDS); EXTRAS = KIDS + GROWN
def ov(t, s=1.9): t = max(0, min(1, t)) - 1; return 1 + (s + 1) * t ** 3 + s * t * t  # ease out past the mark (~12 %) and settle
def go(t, t0=0, up=.14, hold=None, dn=.22, ant=.05, a=.16):
    """0 -> 1 from t0: a small dip of anticipation just before, an overshoot on the way up, and (if hold is given) an eased way back down"""
    if t < t0 - ant: return 0.0
    if t < t0: return -a * math.sin(pi * (t - t0 + ant) / ant)
    k = ov((t - t0) / up); return k * (1 - ez((t - t0 - up - hold) / dn)) if hold is not None else k
def bump(t, t0, up=.05, dn=.16): return ez((t - t0) / up) * (1 - ez((t - t0 - up) / dn)) if t > t0 else 0.0  # one quick pulse
def spring(t, t0, f=16, d=6): return math.sin((t - t0) * f) * math.exp(-(t - t0) * d) if t > t0 else 0.0  # a wobble that dies away
# ---------------------------------------------------------------- energy: camera travel per set, second angles at word starts (times baked from the voice's word list)
TRAV = dict(box=0, lid=0, store=.5, field=1.9)  # how much the camera arcs in each set (default 1): none inside the magic box, less between the freezer doors
CUT2 = dict(a07=[(0.46, "side"), (1.16, "in")], a08=[(0.5, "low")], a09=[(0.42, "in")], a10=[(0.38, "side")], a11=[(0.7, "out")], a12=[(0.44, "in")], a13=[(0.4, "in")], a14=[(0.98, "low")], a16=[(0.56, "in")], a17=[(0.72, "in")], a18=[(0.56, "in"), (0.98, "out")], a19=[(0.64, "side")], a20=[(0.48, "in")], a26=[(0.4, "in")], a27=[(0.52, "in")], a29=[(0.62, "side")], a33=[(0.48, "side")], a34=[(0.58, "in")], a35=[(0.42, "in")], a36=[(0.62, "in"), (1.1, "side")], a40=[(0.56, "low")], a41=[(0.46, "in")], a42=[(0.76, "in")], a43=[(0.52, "in")], a44=[(0.52, "in")], a48=[(0.42, "in")], a50=[(0.74, "side")], a51=[(0.38, "side")], a52=[(0.38, "in")], a53=[(0.44, "in")], a56=[(0.48, "in")], a57=[(0.48, "in")], a58=[(0.3, "in")], a60=[(0.54, "in"), (0.86, "side")], a61=[(0.36, "in")], a63=[(0.5, "in")], a65=[(0.52, "in"), (1.0, "side", -1)], a66=[(0.66, "out")], a67=[(0.34, "in")], a68=[(0.62, "side")], a69=[(0.64, "in")], a70=[(0.46, "in")], a71=[(0.46, "in")], a73=[(0.4, "in")], a75=[(0.58, "in"), (1.08, "side")], a76=[(0.42, "in")], a78=[(0.48, "in")], a80=[(0.5, "in")], a81=[(0.58, "in")], a82=[(0.38, "in")], a88=[(0.54, "in")], a91=[(0.32, "in"), (0.86, "out")], a93=[(0.84, "in")], a94=[(0.42, "out")], a95=[(0.44, "in"), (0.86, "side")], a98=[(0.46, "in")], a99=[(0.52, "in")], b00=[(0.68, "in")], b01=[(0.54, "side")], b02=[(0.74, "side")], b04=[(0.56, "side")], b05=[(0.48, "side")], b06=[(0.54, "in"), (0.98, "out")], b07=[(0.58, "in")], b08=[(0.48, "in")])
CALM = float(os.environ.get("CALM", ".35"))  # THE CAMERA DIAL (owner, Dec 25: "the camera moves way too much"): 1 = the old busy camera, 0 = nearly locked off
if CALM < 1: CUT2 = {k: [q for q in v if q[1] in ("in", "out")][:1] for k, v in CUT2.items()}  # one simple punch in or out at most, no jumps to the side or the floor
GDEF = dict(sq=1.0, chest=0.0, dz=0.0)
def gmix(p, g):
    q = dict(cast.REST); q.update(p)
    def lay(x):
        if not x: return
        if isinstance(x, list): [lay(y) for y in x]; return
        if isinstance(x, tuple):
            for n, v in x[0].items(): a = q.get(n, GDEF.get(n, (0, 0, 0))); q[n] = tuple(u + (w - u) * x[1] for u, w in zip(a, v)) if isinstance(v, tuple) else a + (v - a) * x[1]
            return
        for n, v in x.items(): a = q.get(n, GDEF.get(n, (0, 0, 0))); q[n] = tuple(u + w for u, w in zip(a, v)) if isinstance(v, tuple) else a * v if n == "sq" else a + v
    lay(g); return q
c01 = lambda k: max(0, min(1, k))
# ---------------------------------------------------------------- the gesture library
def crouch(k): a = 17 * k; return {"lL": (0, a, 0), "lR": (0, a, 0), "dz": -1.7 * (1 - math.cos(math.radians(a))), "sq": 1 - .12 * k}  # no knees: the feet slide apart, the body squashes
def wave(t, t0=0, side="R", hold=None, f=13, up=156):
    k = go(t, t0, .16, hold); c = c01(k); a = "a" + side; s = 1 if side == "L" else -1; return [({a: (up, 20, 0)}, k), {a: (0, 15 * c * math.sin((t - t0) * f), 0), "head": (0, 0, -4 * s * c), "lean": (0, 0, 2 * s * c)}]
def point(t, t0=0, side="R", up=88, out=-8, hold=None): k = go(t, t0, .12, hold); return [({"a" + side: (up, out, 0)}, k), {"lean": (4 * c01(k), 0, 0)}]
def shrug(t, t0=0, hold=.3): k = go(t, t0, .12, hold, .2); c = c01(k); return [({"aL": (22, 48, 0), "aR": (22, 48, 0)}, k), {"head": (-3 * c, 0, 6 * c), "sq": 1 + .05 * c}]
def ohno(t, t0=0, hold=None): k = go(t, t0, .14, hold); return [({"aL": (164, -14, 0), "aR": (164, -14, 0)}, k), {"head": (6 * c01(k), 0, 0)}]  # both hands on top of the head (never across the face)
def hips(t, t0=0, hold=None): k = go(t, t0, .14, hold); return [({"aL": (-8, 30, 0), "aR": (-8, 30, 0)}, k), {"lean": (-2 * c01(k), 0, 0)}]
def jump(t, t0=0, h=.7, air=.4, ant=.07, arms=1, keep=1):
    """a game jump: crouch (anticipation), stretch in the air, squash on landing, settle. keep: how far the arms stay up afterwards"""
    v = t - t0 - air; U = {"aL": (164, 20, 0), "aR": (164, 20, 0)}
    if t < t0 - ant: return []
    if t < t0: c = ez((t - t0 + ant) / ant); return [crouch(c), ({"aL": (-28, 12, 0), "aR": (-28, 12, 0)}, c * arms)]
    if v < 0: u = (t - t0) / air; return [{"dz": h * 4 * u * (1 - u), "sq": 1 + .1 * math.sin(pi * u), "lL": (12 * math.sin(pi * u), 6, 0), "lR": (-9 * math.sin(pi * u), 6, 0)}, (U, arms * ov(u * 2.5))]
    return [crouch(math.exp(-v * 11) * max(0, math.cos(v * 12))), (U, arms * (keep + (1 - keep) * (1 - ez(v / .25))))]
def recoil(t, t0, k=1.0, arms=1):  # a flinch: back, hands up, a shiver of the head, and it eases off
    b = bump(t, t0, .05, .32) * k; return [{"lean": (-11 * b, 0, 0), "head": (-9 * b, 0, 5 * spring(t, t0, 30, 8) * k), "sq": 1 - .05 * bump(t, t0, .04, .1) * k}, ({"aL": (58, 34, 0), "aR": (58, 34, 0)}, b * arms)]
def cower(t, t0=0, hold=None): k = go(t, t0, .1, hold); c = c01(k); return [({"aL": (150, -6, 0), "aR": (150, -6, 0)}, k), {"lean": (12 * c, 0, 0), "head": (14 * c, 0, 0), "sq": 1 - .06 * c}]
def slump(t, t0=0, d=.3, k=1.0): c = ez((t - t0) / d) * k; return [{"lean": (7 * c, 0, 0), "head": (12 * c, 0, 0), "sq": 1 - .05 * c, "aL": (5 * c, -3 * c, 0), "aR": (5 * c, -3 * c, 0)}]
def nod(t, t0=0, n=2, amp=9, per=.2): return [{"head": (amp * sum(bump(t, t0 + i * per, .05, per - .07) for i in range(n)), 0, 0)}]
def noway(t, t0=0, n=2, amp=14, per=.22): w = ez((t - t0) / .06) * (1 - ez((t - t0 - n * per) / .08)); return [{"head": (0, amp * w * math.sin((t - t0) * 2 * pi / per), 0)}]  # a head shake
def dtake(t, t0, yaw=30, away=.3): return [{"head": (0, yaw * go(t, t0, .1, None, ant=.09, a=away), 0)}]  # double take: a flick the wrong way, then the head snaps round past the mark
def look(t, keys): return [{"head": (0, keyed(keys, t), 0)}]  # look around: [(time, yaw)]
def laugh(t, t0=0, hold=None, f=17): c = c01(go(t, t0, .1, hold)); s = math.sin((t - t0) * f); return [{"head": (-9 * c + 3 * c * s, 0, 4 * c * s), "lean": (-5 * c + 2.5 * c * s, 0, 0), "sq": 1 - .03 * c * abs(s), "aL": (8 * c, 8 * c, 0), "aR": (8 * c, 8 * c, 0)}]
def stumble(t, t0, k=1.0, legs=True, air=0):
    """landing off balance at t0: a squash, the body rocks, the arms windmill (from `air` seconds before, while still falling), it dies away"""
    u = t - t0 + air
    if u <= 0: return []
    v = max(0, t - t0); s = spring(t, t0, 15, 4.2) * k; s2 = spring(t, t0 + .05, 12, 4.2) * k; c = min(1, u / .07) * math.exp(-max(0, v) * 3.4) * min(1, k); w = u * 15
    return [{"lean": (11 * s, 0, 10 * s2), "head": (-7 * s, 0, -5 * s2), "sq": 1 - (.13 * k * math.exp(-v * 11) * math.cos(v * 24) if t > t0 else 0)}, ({"aL": (80 + 70 * math.sin(w), 50, 0), "aR": (80 - 70 * math.sin(w), 50, 0)}, c), crouch(.7 * math.exp(-v * 10) * k) if legs and t > t0 else None]
def teeter(t, t0, k=1.0, side=1, dur=.55):
    """nearly falling off: one long tip to the side with the arms windmilling against it, then hauled back"""
    u = t - t0
    if u <= 0: return []
    e = math.sin(pi * min(1, u / dur)) ** .8 * k; w = math.sin(u * 17)
    return [{"lean": (-7 * e, 0, side * (22 * e + 3 * w * e)), "head": (-8 * e, 0, -side * 13 * e)}, ({"aL": (95 + 75 * w, 58, 0), "aR": (95 - 75 * w, 58, 0)}, min(1, e))]
def clap(t, t0=0, hold=None, f=24, up=64): k = go(t, t0, .1, hold); c = c01(k); w = -18 * c * abs(math.sin((t - t0) * f / 2)); return [({"aL": (up, -20, 0), "aR": (up, -20, 0)}, k), {"aL": (0, w, 0), "aR": (0, w, 0)}]
def salute(t, t0=0, hold=None): return [({"aR": (150, -30, 0)}, go(t, t0, .12, hold)), {"head": (-3 * c01(go(t, t0, .12, hold)), 0, 0)}]
def dance(t, t0=0, f=10, k=1.0):  # a game-style emote: arms pump one up one down, the body rocks, feet hop
    s = math.sin((t - t0) * f); return [({"aL": (90 + 70 * s, 26, 0), "aR": (90 - 70 * s, 26, 0)}, k), {"lean": (0, 0, 7 * s * k), "head": (0, 0, -5 * s * k), "dz": .16 * abs(s) * k, "lL": (0, 10 * max(0, s) * k, 0), "lR": (0, 10 * max(0, -s) * k, 0)}]
def sneak(t, f=7): s = math.sin(t * f); return [{"lean": (12, 0, 2 * s), "head": (-6, 10 * s, 0), "lL": (16 * s, 6, 0), "lR": (-16 * s, 6, 0), "aL": (30, 16, 0), "aR": (30, 16, 0), "dz": -.05}]
def talk(t, beats, amp=7, arm=None):
    """talk acting: the head dips and the body leans in on each word beat of a quoted line; arm = an arm that gestures with it"""
    b = sum(bump(t, q, .05, .14) for q in beats); g = {"head": (amp * b, 0, 0), "lean": (.35 * amp * b, 0, 0)}
    if arm: g[arm] = (12 * b, 5 * b, 0)
    return [g]
def tremble(t, k=1.0, f=34): return [{"head": (0, 0, 2.2 * k * math.sin(t * f)), "aL": (3 * k * math.sin(t * f + 1), 0, 0), "aR": (3 * k * math.sin(t * f + 2), 0, 0), "lean": (0, 0, .7 * k * math.sin(t * f * .9))}]
def breathe(t, k=1.0, f=5): c = .5 + .5 * math.sin(t * f); return [{"chest": .5 * k * c, "head": (-1.5 * k * c, 0, 0)}]  # breathing you can see
def wind(t, ts): return ez((t - (ts - .62)) / .4) * (1 - ez((t - (ts - .13)) / .07))  # how far into a sneeze wind-up (for an arm the sneeze itself leaves alone)
def seatbounce(t, f=9, h=.1, k=1.0): s = abs(math.sin(t * f)); return [{"dz": h * s * k, "sq": 1 + .04 * k * (s - .5)}]
# ---------------------------------------------------------------- word beats for talk acting: seconds into the shot, baked from the approved voice (long/sn2.words.json)
BEAT = {
 "a06": (.0, .12, .38),            # My[5.04] name's[5.16] Max,[5.42]
 "a37": (.0, .36),                 # "Bless[37.94] you,"[38.30]
 "a44": (.0, .36, .52),            # "Promise[44.94] you'll[45.30] stay,"[45.46]
 "a46": (.0, .26),                 # "Just[46.32] once."[46.58]
 "a47": (.10,),                    # I[47.00] promised.[47.10]
 "a48": (.14, .28, .42, .60),      # there[47.78] is[47.92] one[48.06] trick.[48.24]
 "a54": (.0, .22),                 # Try[53.78] it.[54.00]
 "b04": (.56, .94),                # "Bless[103.70] you."[104.08]
 "b05": (.48, .64, .90),           # "I'm[104.86] still[105.02] here.[105.28]
 "b07": (.0, .18, .58, .82),       # I[107.42] sneeze[107.60] to[107.88] show[108.00] up."[108.24]
 "b08": (.14, .30, .48, .60),      # next[108.66] time[108.82] you[109.00] sneeze,[109.12]
 "b09": (.0, .16, .30, .52),       # keep[109.60] your[109.76] eyes[109.90] open[110.12]
}
# ---------------------------------------------------------------- game-style FX (small bright meshes; put them beside or above a head, never across a face or in the caption band)
def scr(u, v, d): c = R["cam"]; k = 18 / c.data.lens; return V(c.location) + c.rotation_euler.to_matrix() @ V((u * d * k * .5625, v * d * k, -d))  # a point on screen (u, v in -1..1) d metres out; call after cam()
def later(f): X["post"].append(f)  # run after the shot has placed its camera
def emote(n, r, t, t0=0, dur=.8, s=.8, off=(.95, 0, 6.3)):
    """an emote bubble ("!", "?", "...") pops up beside the top of r's head (or at a world point), faces the lens, wobbles, pops away"""
    if not t0 <= t < t0 + dur: return
    p = hp(r, off) if hasattr(r, "head") else V(r); k = ov((t - t0) / .12, 2.6) * (1 - ez((t - t0 - dur + .08) / .08)) * s
    def f(): e = use("em" + n); e.location = p + V((0, 0, .06 * math.sin(t * 9))); e.rotation_euler = R["cam"].rotation_euler.copy(); e.rotation_euler.rotate_axis("Z", math.radians(10 * spring(t, t0, 22, 7))); e.scale = (max(k, .001),) * 3
    later(f)
def dust(t, t0, loc, s=.5, i=2): return puff(i, t, t0, loc, s, .45, "dust", (.1, 0, .35))  # a scuff of dust for a landing or a run
def sparkle(t, t0, loc, s=.4, i=3): return puff(i, t, t0, loc, s, .5, "spark")  # a burst of little stars
def warmface(): later(lambda: setattr(X["flit"].data, "color", (1, .74, .52)))  # after facelit(): the face light turns peach, for shade that would leave a face grey
def facelit(p, e=90, d=3.4):
    """a soft key on one face in a wide shot: p = the head (world), lit from the camera's side and a little above; call after cam()"""
    def f(): q = V(p); v = (V(R["cam"].location) - q).normalized(); X["flit"].location = q + v * d + V((0, 0, .9)); X["flit"].data.energy = e
    later(f)
def drive(t, t0, x0, x1, y, dur=.5, rot=None):
    """the car drives past along y from x0 to x1 (a foreground wipe low in the frame, or far traffic); it rocks a little on its springs"""
    u = (t - t0) / dur
    if 0 <= u <= 1: at(use("pcar"), (x0 + (x1 - x0) * u, y, .03 * abs(math.sin(t * 30))), (0, 0, (0 if x1 > x0 else 180) if rot is None else rot))
def catjump(t, t0, base, rot=0, h=1.0, turn=40):
    """the gray cat (street) sits at base; at t0 it shoots straight up with its fur on end, turns in the air and lands"""
    u = (t - t0) / .36; k = math.sin(pi * u) if 0 < u < 1 else 0; sq = 1 + .25 * k - (.16 * spring(t, t0 + .36, 26, 9) if u >= 1 else 0); e = R["catS"]
    e.location = (base[0], base[1], base[2] + h * k); e.rotation_euler = (math.radians(-14 * k), 0, math.radians(rot + turn * ez(u))); e.scale = (1 / sq ** .5 * (1 + .2 * k), 1 / sq ** .5 * (1 + .2 * k), sq)
def birds(t, T, a=(-1.25, .8), b=(1.25, .9), d=70, n=5, s=1.5):
    """a small flock crosses the sky along a screen path (keep it in an empty top corner: never over a face or a top caption)"""
    def f():
        use("birds")
        for i, e in enumerate(X["birds"]):
            k = t / max(T, .1); u = a[0] + (b[0] - a[0]) * k - .1 * ((i + 1) // 2); v = a[1] + (b[1] - a[1]) * k + .045 * (i % 2 * 2 - 1) * ((i + 1) // 2) + .012 * math.sin(X["now"] * 3 + i)
            e.location = scr(u, v, d) if i < n else (0, 0, -80); e.rotation_euler = R["cam"].rotation_euler.copy(); e.scale = (s * (1 if b[0] > a[0] else -1), s * math.sin(X["now"] * 11 + i * 1.7), s)
    later(f)
def capefx(r, t, kick=0):  # Pip's cape swings from the shoulders, a beat behind him
    a = math.radians(3 + 4 * math.sin(t * 2.6) + kick); P = V((0, .56, 3.98)); o = r.cape[0]
    if not hasattr(r, "cape0"): r.cape0 = o.location.copy()
    o.rotation_euler = (a, 0, 0); o.location = r.cape0 + P - Euler((a, 0, 0)).to_matrix() @ P
# ---------------------------------------------------------------- the power you can see: teleporting has a colour of its own for everybody (Max: blue and purple)
POW = dict(max=("#2f9bff", "#a04dff"), maxdad=("#ff8a1f", "#ffd23f"), maxmom=("#ff4fa3", "#ffa6e6"), mailman=("#27d37a", "#c9ff57"), jdad=("#ff5a36", "#ffb52e"), june=("#19d3c5", "#9af7ea"), milo=("#b06cff", "#ff8be0"), kid2=("#ff7a2f", "#ffe14a"))
PAL = [("#19d3c5", "#9af7ea"), ("#27d37a", "#c9ff57"), ("#ff5a36", "#ffb52e"), ("#ff4fa3", "#ffa6e6")]
def power(who): return POW.get(who) or PAL[sum(map(ord, who)) % 4]
def tint(m, c, e=None):
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = cast.lin(c)
    if e is not None: b.inputs["Emission Strength"].default_value = e
import mathutils
def pale(c, k=.6): return "#" + "".join("%02x" % round(int(c[n:n + 2], 16) * (1 - k) + 255 * k) for n in (1, 3, 5))
def pfx(i, t, t0, s, kind, col, flat=False, hold=0, white=True):
    """the coloured part of teleport burst i (see puff()): colours, the flash, the two swirling rings, the pieces (spinning in before t0, flying out after).
    hold: the sneezer is still standing there for this long after t0: until then the flash stays BEHIND them (seen from the camera) and no piece is shown above the chest.
    flat: somebody ARRIVING: the rings lie flat at the feet and run out along the ground (a landing ring), so nothing circles in front of the new face"""
    d = X[f"pfx{i}"]; v = t - t0; pz = kind == "puff"; k = max(0, min(1, (v + .16) / .16)); e = X[f"puff{i}"][0]
    tint(d["a"], col[0] if pz else "#ffe36a", 1.5); tint(d["b"], col[1] if pz else "#fff2b0", 1.5); tint(d["ca"], pale(col[0], .6), 3.2); tint(d["cb"], pale(col[1], .6), 3.2); tint(d["ga"], col[0], 2.2); tint(d["gb"], col[1], 2.2); d["heart"].hide_render = not (white and not flat)  # white=False: the blue and purple burst without its white heart (fast runs of sneezes; arrivals never have it)
    tint(d["core"], pale(col[0], .55) if pz else "#efeae0", .9 if pz else .8); tint(d["core2"], pale(col[1], .55) if pz else "#e4ddd0", .9 if pz else .8); tint(d["wh"], "#ffffff", 2.6); tint(d["fl"], pale(col[0], .25) if white and not flat else col[0], 1.6)
    w = max(0, min(1, v / .3)); q = 1 - (1 - w) ** 3; on = pz and v >= 0 and w < 1
    for n, o in enumerate(d["rings"]):
        sg = 1 if n == 0 else -1; o.scale = ((.5 + (2.3 + .5 * n) * q,) * 2 + (max(.05, 1 - w),)) if on else ((1.9 - .9 * k,) * 2 + (1,)) if pz and v < 0 and not flat else (.001,) * 3
        o.location = (0, 0, -2.95 + .1 * n) if flat else (0, 0, -.75 + .5 * min(1, w * 3) if v >= 0 else -.75)
        o.rotation_euler = (math.radians((5 if flat else 16) * sg + (0 if flat else 6 * math.sin(t * 9 + n))), math.radians(0 if flat else 10 * (1 - sg)), sg * (t * 13 + n))
    fd = hold + .14; fs = ((1.2 if white else 0) if flat else 3.3 if white else 2.2) * s * math.sin(pi * max(0, v) / fd) ** .35 if pz and 0 <= v < fd else 0; f = d["flash"]; f.scale = (max(.001, fs),) * 3; c = V(e.location) - V(R["cam"].location); cz = c.z; c.z = 0  # the flash: a starburst that faces the lens,
    f.location = V(e.location) + ((c.normalized() * 2.6 * s) if v < hold and c.length > .01 else V((0, 0, 0))) + V((0, 0, (-1.2 if flat else .1) * s)); c.z = cz; f.rotation_euler = (mathutils.Matrix.Rotation(t * 5, 4, "Z") @ mathutils.Matrix.Identity(4)).to_euler() if c.length < .01 else ((-c).to_track_quat("Z", "Y").to_matrix().to_4x4() @ mathutils.Matrix.Rotation(t * 5, 4, "Z")).to_euler()  # BEHIND the sneezer while they are still there
    for n, (o, dv) in enumerate(d["bits"]):
        if not pz: o.scale = (.001,) * 3; continue
        if v < 0: a = n * .628 + k * 7; r = 2.7 * (1 - k) + .3; o.location = (r * math.cos(a), r * math.sin(a), -.9 + (n % 3 - 1) * .7 * (1 - k)); sc = .1 + .1 * k  # spinning in
        else: g = 1 - (1 - min(1, v / .5)) ** 3; o.location = dv * (.4 + 4.0 * g) + V((0, 0, -1.6 * v * v)); sc = .2 * max(0, 1 - v / .5) * (0 if v < hold and dv.z > -.1 else 1)  # flying out
        o.scale = (max(.001, sc),) * 3; o.rotation_euler = (t * 13 + n, t * 9, t * 11 + 2 * n)
def aura(j, t, ts, loc, k=1.0, col=None, top=5.3, rad=2.15, gs=None):
    """the trail that builds up round somebody who is about to sneeze at ts: a ring of light on the ground, motes spiralling up round the body and a soft halo of their colour
    BEHIND the head and shoulders; brighter, faster and bigger with each gasp (gs = the gasp times; default: the three of sneeze()). A mote that would pass in front of the
    head is not shown, and the halo and its light sit behind the sneezer as seen from the camera: nothing ever crosses the face."""
    gs = gs or (ts - .62, ts - .43, ts - .25); w0 = gs[0]
    if not w0 - .1 <= t < ts + .012: return
    col = col or POW["max"]; up = sum(ov((t - g) / .12, 1.5) for g in gs if t > g) / len(gs); pul = sum(bump(t, g, .04, .14) for g in gs); lead = ez((t - w0 + .1) / .1)
    F.COL[f"aura{j}"].hide_render = False; d = X["aura"][j]; e = d["e"]; e.location = loc; e.scale = (k,) * 3; tint(d["a"], col[0], 1.0 + .7 * up + .9 * pul); tint(d["b"], col[1], 1.0 + .7 * up + .9 * pul)
    tc = V(R["cam"].location) - V(loc); tc.z = 0; tc = tc.normalized() if tc.length > .01 else V((0, -1, 0)); n_ = len(d["motes"])
    for n, o in enumerate(d["motes"]):
        h = (n * .137 + t * (.5 + .9 * up)) % 1; a = n * 2.399 + t * (5 + 9 * up); r = rad - .45 * up + .1 * math.sin(t * 6 + n); dv = V((math.cos(a), math.sin(a), 0)); z = .25 + h * (top - .25)
        ok = n < n_ * (.2 + .8 * up) * lead + .01 and not (dv.dot(tc) > .1 and 2.8 < z < 5.3); sc = (.09 + .11 * up) * math.sin(pi * h) ** .5 if ok else .001
        o.location = dv * r + V((0, 0, z)); o.rotation_euler = (0, 0, a + pi / 2); o.scale = (sc * 2.6, sc, sc)
    g = (.9 + 1.3 * up + .3 * pul) * lead; d["ring"].scale = (g, g, 1); d["ring"].rotation_euler = (0, 0, t * 3); d["lt"].data.energy = (120 + 500 * up + 500 * pul) * k * k * lead; d["lt"].data.color = cast.lin(col[0])[:3]; d["lt"].location = V(loc) - tc * 2.2 * k + V((0, 0, 4.9 * k))  # a rim of their colour from BEHIND (hair and shoulders light up with each gasp; the face is lit from the front as always)
    tint(d["ha"], col[0], 1.6 + 1.2 * pul); tint(d["hb"], col[1], 1.6 + 1.2 * pul); hp_ = V(loc) - tc * 2.6 * k + V((0, 0, 4.2 * k)); c3 = V(R["cam"].location) - hp_; q = c3.to_track_quat("Z", "Y")
    for n, o in enumerate(d["halo"]): o.location = hp_ - tc * .2 * n; o.rotation_euler = (q.to_matrix().to_4x4() @ mathutils.Matrix.Rotation(t * (1.5 if n else -2.2), 4, "Z")).to_euler(); o.scale = (max(.001, (.9 + .5 * n + (1.0 + .5 * n) * up + .35 * pul) * k * lead),) * 3
def arc(m, sg, grow=1.0, a1=4.5, r0=.075, n=44, k=6):
    """a ring that is a comet: an arc of radius 1 in the XY plane whose tube swells from nothing at the tail to its head and closes to a point (sg: which way it runs)"""
    vs = []; fs = []
    for j in range(n + 1):
        u = j / n; rr = r0 * grow * 2.1 * u ** .9 * (1 - u) ** .3 + .0005; an = sg * u * a1; e1 = V((math.cos(an), math.sin(an), 0))
        vs += [tuple(e1 + (e1 * math.cos(q * 2 * pi / k) + V((0, 0, 1)) * math.sin(q * 2 * pi / k)) * rr) for q in range(k)]
    for j in range(n): fs += [(j * k + q, j * k + (q + 1) % k, (j + 1) * k + (q + 1) % k, (j + 1) * k + q) for q in range(k)]
    return mesh(vs, fs, m, True)
def build_fx():
    for i in range(4):  # the coloured parts of the four teleport bursts (the clouds and stars themselves are made in build_props)
        F.CUR[0] = f"puff{i}"; e, parts, sparks, lt, ring = X[f"puff{i}"]; mk = lambda c, em: M(c, emit=em, fogon=False, var=.001 * (i + 1)); d = dict(a=mk("#2f9bff", 2.2), b=mk("#a04dff", 2.2), core=mk("#d9ccff", .55), core2=mk("#e6ccff", .55), wh=mk("#ffffff", 3.0), fl=mk("#cfe6ff", 2.2)); r = random.Random(40 + i)
        for n, (o, dv, rr) in enumerate(parts): o.data.materials[0] = d["core2" if n % 3 == 0 else "core"]
        for n, (o, dv) in enumerate(sparks): o.data.materials[0] = (d["a"], d["wh"], d["b"])[n % 3]
        ring.data.materials[0] = d["wh"]; d["rings"] = []
        d.update(ca=mk("#cfe6ff", 3.2), cb=mk("#e6ccff", 3.2), ga=glowmat("#2f9bff", .34, 2.2), gb=glowmat("#a04dff", .34, 2.2))
        for n in range(2):  # each ring is a comet that chases its own tail: thin ends, a bright core, a soft glow round it, small sparks trailing off the tail
            sg = 1 if n == 0 else -1; o = arc(d["ca" if n == 0 else "cb"], sg, 1.0); g = arc(d["ga" if n == 0 else "gb"], sg, 2.6); g.parent = o; g.visible_shadow = False; o.visible_shadow = False; o.parent = e; d["rings"].append(o)
            for q in range(6): b = box((math.cos(-sg * (.16 + .2 * q)) * (1 + .05 * (q % 3 - 1)), math.sin(-sg * (.16 + .2 * q)) * (1 + .05 * (q % 3 - 1)), .05 * (q % 2 - .5)), (.085 - .011 * q,) * 3, d["wh" if q % 2 else ("a" if n == 0 else "b")], parent=o, bevel=.01); b.rotation_euler = (q, q * 2, q * 3)
        burst = lambda m, rr, z, tw: mesh([(0, 0, z)] + [(math.cos(k * pi / 9 + tw) * rr * (1 if k % 2 == 0 else .42), math.sin(k * pi / 9 + tw) * rr * (1 if k % 2 == 0 else .42), z) for k in range(18)], [(0, 1 + k, 1 + (k + 1) % 18) for k in range(18)], m)
        d["flash"] = burst(d["fl"], 1, 0, 0); d["flash"].visible_shadow = False; o = burst(d["wh"], .62, .03, pi / 9); o.parent = d["flash"]; o.visible_shadow = False; d["heart"] = o  # a starburst in their colour with a white heart, seen face on
        d["bits"] = [(box((0, 0, 0), (1, 1, 1), d["ab"[n % 2]], parent=e, bevel=.12), V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.5, 1))).normalized()) for n in range(10)]; X[f"pfx{i}"] = d
    X["aura"] = []
    for j in range(2):  # the wind-up trail (two people can be about to sneeze at once)
        F.CUR[0] = f"aura{j}"; e = E(f"aura{j}", (0, 0, -70)); mk = lambda c: M(c, emit=1.5, fogon=False, var=.01 * (j + 1)); d = dict(e=e, a=mk("#2f9bff"), b=mk("#a04dff")); d["motes"] = [box((0, 0, 0), (1, 1, 1), d["ab"[n % 2]], parent=e, bevel=.2) for n in range(24)]
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=.05, major_segments=32, minor_segments=5, location=(0, 0, .07)); o = bpy.context.object; link(o); o.data.materials.append(d["a"]); o.parent = e; d["ring"] = o
        d["lt"] = light("POINT", (0, -.9, .9), 0, "#ffffff", .8, shadow=False); d["ha"] = glowmat("#2f9bff", .27, 1.6); d["hb"] = glowmat("#a04dff", .13, 1.6); d["halo"] = []
        for n in range(2): o = mesh([(0, 0, 0)] + [(math.cos(q * pi / 12) * (1 if q % 2 == 0 else .78), math.sin(q * pi / 12) * (1 if q % 2 == 0 else .78), 0) for q in range(24)], [(0, 1 + q, 1 + (q + 1) % 24) for q in range(24)], d["ha" if n == 0 else "hb"]); o.visible_shadow = False; d["halo"].append(o)  # the halo: two soft, slowly turning scalloped discs of light
        X["aura"].append(d)
    wh = M("#ffffff", emit=.9, fogon=False, var=0); rd = M("#e0402e", emit=.5, fogon=False, var=0)
    for s in ("!", "?", "..."):
        F.CUR[0] = "em" + s; e = E("em" + s, (0, 0, -70)); X["em" + s] = e; w = 1.7 if len(s) > 1 else 1.05; box((0, 0, 0), (w, 1.2, .08), wh, parent=e, bevel=.2); mesh([(-.42, -.5, 0), (-.05, -.5, 0), (-.5, -.95, 0)], [(0, 1, 2), (2, 1, 0)], wh, parent=e)
        box((0, 0, -.03), (w + .14, 1.34, .04), M("#2a2d38", fogon=False, var=0), parent=e, bevel=.2); text(s, (0, -.04 if s != "..." else .12, .05), .9, rd, (0, 0, 0), .03).parent = e
    F.CUR[0] = "birds"; bm = M("#3a4152", emit=.25, fogon=False, var=0); X["birds"] = []
    for i in range(5): e = E("bird", (0, 0, -80)); mesh([(0, .09, 0), (0, -.09, 0), (1, .36, 0), (1, .56, 0), (-1, .36, 0), (-1, .56, 0), (0, -.02, .16)], [(0, 1, 2, 3), (1, 0, 5, 4), (3, 2, 1, 0), (4, 5, 0, 1)], bm, parent=e); X["birds"].append(e)
    F.CUR[0] = "field"; e = E("bfly", (7.5, 1.0, 1.4)); X["bfly"] = (e, [mesh([(0, -.16, 0), (sx * .34, -.2, 0), (sx * .3, .2, 0), (0, .1, 0)], [(0, 1, 2, 3), (3, 2, 1, 0)], M("#ffb02e", emit=.5, var=0), parent=e) for sx in (-1, 1)])  # a butterfly over the flowers on Gary's side of the field (low and far right: never near a face)
    X["flw"] = []; rf = random.Random(21)  # flowers and tall grass that sway, all over the field (not on the two marks, not on the road)
    for i in range(70):
        x, y = rf.uniform(-15, 15), rf.uniform(-.5, 6.6)
        if abs(x + 2.6) < 2.2 and abs(y - 2) < 2.6 or abs(x - 2.6) < 2.2 and abs(y - 2) < 2.0 or abs(x + 7) < 2.6: continue
        e = E(f"flw{i}", (x, y, 0)); h = rf.uniform(.5, .95)
        if i % 3: box((0, 0, h / 2), (.07, .07, h), M("#2f9a3a"), parent=e, bevel=0); box((0, 0, h), (.46, .46, .24), M(("#ff5a4a", "#ffd23f", "#ff8a3c", "#b06cff", "#3fb8ff", "#ffffff")[i % 6], emit=.75, var=.03, fogon=False), parent=e, bevel=.3); box((0, 0, h + .06), (.14, .14, .14), M("#ffb02e", emit=.3), parent=e, bevel=.3)
        else: [box((dx, 0, h * .45), (.06, .06, h * .9), M("#3fb04a", var=.1), parent=e, bevel=0, rot=0) for dx in (-.1, 0, .12)]
        X["flw"].append((e, rf.uniform(0, 6)))
    F.CUR[0] = "pcar"; X["pcar"] = car(0, 0, 0, "#f6c23a"); X["pcar"].location = (0, 0, -60)  # the one car that drives (a prop: use("pcar"))
    F.CUR[0] = None; X["flit"] = light("POINT", (0, 0, -50), 0, "#fff3e2", 1.4, shadow=False)  # a soft light for one face in a wide shot: facelit()
# ---------------------------------------------------------------- the town's background life: bunting, balloons, parked cars (far layer only; close shots keep a clean soft background)
FLAGC = ("#e8483a", "#f6c23a", "#2f8fe8", "#58c44a", "#f07ab0")
def bunting(x0, x1, y, z, n=14, sag=.5, lst="bunt"):
    """a string of little flags along x; the whole string swings a touch in life()"""
    e = E("bunt", ((x0 + x1) / 2, y, z)); L = x1 - x0; pts = [(-L / 2 + L * (k + .5) / n, -sag * 4 * ((k + .5) / n) * (1 - (k + .5) / n)) for k in range(n)]
    for c in range(len(FLAGC)):
        vs = []; fs = []
        for k, (x, dz) in enumerate(pts):
            if k % len(FLAGC) == c: b = len(vs); vs += [(x - .3, 0, dz), (x + .3, 0, dz), (x, 0, dz - .66)]; fs += [(b, b + 1, b + 2), (b + 2, b + 1, b)]
        mesh(vs, fs, M(FLAGC[c], emit=.25, var=.04), parent=e)
    boxes([((x, 0, dz + .02), (L / n + .04, .03, .04)) for x, dz in pts], M("#f4f0e6"), e); X.setdefault(lst, []).append(e); return e
def balloons(x, y, z, top=2.6, n=3, seed=0, lst="ball"):
    """a bunch of balloons tied at (x, y, z); it leans and bobs in life()"""
    e = E("ball", (x, y, z)); r = random.Random(seed)
    for k in range(n): a = k * 2.1 + seed; p = (.42 * math.cos(a), .42 * math.sin(a), top + .35 * (k % 2) + r.uniform(-.1, .1)); blob(p, (.44, .44, .54), M(FLAGC[(k + seed) % 5], emit=.3, rough=.3, var=.03), k + seed, e, .04, 2); cyl((0, 0, 0), (p[0], p[1], p[2] - .5), .018, .018, M("#f4f0e6"), 4, e)
    X.setdefault(lst, []).append(e); return e
def car(x, y, rot, col):
    """a blocky parked car, nose along +x at rot 0"""
    e = E("car", (x, y, 0)); e.rotation_euler = (0, 0, math.radians(rot)); m = M(col, rough=.35, var=.04); dk = M("#22262e", rough=.4)
    boxes([((0, 0, .78), (4.2, 1.9, .8)), ((-.25, 0, 1.45), (2.3, 1.7, .62))], m, e); boxes([((-.25, 0, 1.47), (2.34, 1.5, .44)), ((-.25, 0, 1.47), (1.9, 1.74, .44))], M("#bfe4ff", rough=.1, var=0), e)
    boxes([((2.08, sy * .6, .86), (.08, .4, .22)) for sy in (-1, 1)], M("#fff6c8", emit=1.2), e); boxes([((-2.08, sy * .6, .86), (.08, .4, .22)) for sy in (-1, 1)], M("#e8382a", emit=.6), e); boxes([((2.12, 0, .5), (.1, 1.9, .2)), ((-2.12, 0, .5), (.1, 1.9, .2))], M("#c8ccd4", metal=.5, rough=.3), e)
    [disc((sx * 1.3, sy * .93, .42), .42, dk, (90, 0, 0), .26, e, 14) for sx in (-1, 1) for sy in (-1, 1)]; return e
def build_town():
    F.CUR[0] = "street"
    bunting(-6.4, -.1, 2.72, 9.25, 9); bunting(.1, 6.4, 2.72, 9.25, 9)  # under the eaves of number 40: above every head, clear of the house number
    for x in (-14, 36, -38): bunting(x - 5.4, x + 5.4, -19.78, 7.75, 15, .28)  # the shop fronts: between the awning and the sign
    cyl((5.75, 3.0, 5.6), (5.75, 2.0, 5.75), .05, .05, M("#e9e4d8"), 6); balloons(5.75, 2.0, 5.75, 1.9, 3, 1); balloons(-9.92, -18.1, 4.6, 2.2, 3, 3); balloons(40.08, -18.1, 4.6, 2.2, 3, 4); balloons(-42.08, -18.1, 4.6, 2.2, 3, 5)
    car(11.5, -6.35, 0, "#e8483a"); car(-12.5, -13.7, 180, "#2fb5a8"); car(33, -13.7, 180, "#f6c23a"); car(-30, -6.35, 0, "#6a5ae0"); F.CUR[0] = None
def glowmat(c, a=.14, e=2.0):
    """see-through light (for beams): colour c added over what is behind it"""
    m = bpy.data.materials.new("glow"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = cast.lin(c); b.inputs["Emission Strength"].default_value = e; b.inputs["Alpha"].default_value = a; b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Roughness"].default_value = 1
    try: m.surface_render_method = "BLENDED"
    except Exception: m.blend_method = "BLEND"
    return m
SHOWL = (("#ff4fd0", -9.0, 1.3, 0.0), ("#3fe0ff", 0.0, 1.0, 2.1), ("#ffd84a", 9.0, 1.2, 4.0))  # the three moving stage lights: colour, home x on the back curtain, speed, phase
def build_gymdeco():
    F.CUR[0] = "show"  # show night only
    X["showl"] = []
    for c, x, sp, ph in SHOWL:  # coloured lights sweep the back curtain ABOVE the performers' heads (pools at z 10..14; nobody on the stage is in their cones), each with a faint beam you can see
        l = light("SPOT", (x * .5, 7.0, 19.4), 5200, c, .6, (x, 15.4, 12), False, 34); cn = mesh([(0, 0, 0)] + [(math.cos(k * pi / 8), math.sin(k * pi / 8), -1) for k in range(16)], [(0, 1 + k, 1 + (k + 1) % 16) for k in range(16)], glowmat(c)); cn.visible_shadow = False; X["showl"].append((l, cn))
    X["fans"] = []; r = random.Random(5)
    F.CUR[0] = "fans"  # the backs of a few heads in the audience, for the bottom edge of the stage shots (placed in front of the lens each frame by fans())
    for i, (hc, sc_, sk) in enumerate((("#3a2a1c", "#e5533c", "#e8b48c"), ("#16a0a6", "#2f9bff", "#f0c8a0"), ("#1f1a18", "#f2c14e", "#8d5a3c"), ("#c8621e", "#5ad08c", "#e8b48c"), ("#7a45d8", "#f1ede2", "#c98d62"))):
        e = E(f"fan{i}", (0, 0, -60)); box((0, 0, -.75), (2.1, 1.0, 1.0), M(sc_, var=.06), parent=e, bevel=.1); box((0, 0, .32), (1.16, 1.16, 1.08), M(sk, var=.03), parent=e, bevel=.22); box((0, .1, .5), (1.3, 1.2, .95), M(hc, var=.1), parent=e, bevel=.26)
        hs = [box((sx * 1.0, -.35, .1), (.5, .5, .5), M(sk, var=.03), parent=e, bevel=.1) for sx in (-1, 1)]; X["fans"].append((e, hs, r.uniform(0, 6)))
    F.CUR[0] = "show"
    for i, (x, y) in enumerate(((-13.6, .9), (13.6, .9))): balloons(x, y, 2.6, 4.4, 4, 6 + i, "ball")
    for i, (x, y) in enumerate(((-23.6, -6), (23.6, -6), (-23.6, -20), (23.6, -20), (-23.6, -33), (23.6, -33))): balloons(x, y, 0, 6.2, 3, 9 + i, "ball")
    F.CUR[0] = None
def fans(t, mode="quiet"):
    """the audience in the foreground of a stage shot: five heads seen from behind along the bottom edge, out of focus, bobbing (cheer: bouncing and clapping). They stay in the
    lowest ~14 % of the frame: under the caption band, far under any face. Only when the lens looks at the stage from the house."""
    cm = R["cam"]; bpy.context.view_layer.update(); mw = cm.matrix_world; fw = mw.to_3x3() @ V((0, 0, -1))
    if fw.y < .5 or mw.translation.y > -.5 or fw.z > .25: return
    F.COL["fans"].hide_render = False; hh = 18 / cm.data.lens; yaw = math.atan2(fw.x, fw.y); ch = mode == "cheer"
    for i, (e, hs, ph) in enumerate(X["fans"]):
        d = 3.6 + .5 * (i % 2); b = (.05 * abs(math.sin(t * 9 + ph)) if ch else .012 * math.sin(t * 2.2 + ph)); x = (-.52 + .26 * i + .02 * math.sin(t * 1.3 + ph)) * hh * d * 1.25; y = (-1.03 + (.03 if i % 2 else 0) + b) * hh * d
        e.location = mw @ V((x, y, -d)); e.rotation_euler = (0, math.radians((7 if ch else 3) * math.sin(t * (6 if ch else 1.7) + ph)), -yaw); e.scale = (.62,) * 3
        c = abs(math.sin(t * 10 + ph)) if ch else 0
        for sx, o in zip((-1, 1), hs): o.location = (sx * (.34 + .5 * c), -.35, .55) if ch else (sx * 1.0, -.35, -1.2)
def life(now, st):
    """background life on the film clock, every frame: clouds drift, flags swing, balloons bob, the show lights sweep"""
    for i, (l, cn) in enumerate(X.get("showl", ())):
        c, x0, sp, ph = SHOWL[i]; tg = V((x0 + 6.5 * math.sin(now * sp + ph), 15.3, 11.6 + 1.6 * math.sin(now * sp * 1.7 + ph))); src = V(l.location); q = (tg - src).to_track_quat("-Z", "Y"); l.rotation_euler = q.to_euler(); L = (tg - src).length; cn.location = src; cn.rotation_euler = q.to_euler(); cn.scale = (L * .3, L * .3, L)
    if "clouds" in X: X["clouds"].location = ((7 if st == "field" else 2.5) * now - (300 if st == "field" else 140), 0, 0)
    for e, ph in X.get("flw", ()): e.rotation_euler = (math.radians(9 * math.sin(now * 2.6 + ph) + 5 * math.sin(now * 5.3 + ph * 2)), math.radians(7 * math.sin(now * 2.1 + ph * 1.3)), 0)
    if "flit" in X: X["flit"].data.energy = 0; X["flit"].data.color = cast.lin("#fff3e2")[:3]
    if "catS" in R: R["catS"].location = (-3.1, -2.6, 1.8); R["catS"].rotation_euler = (0, 0, 0); R["catS"].scale = (1, 1, 1)
    if "bfly" in X: e, w = X["bfly"]; e.location = (7.6 + 1.5 * math.sin(now * .9), .6 + 1.2 * math.sin(now * .6 + 1), 1.3 + .35 * math.sin(now * 2.3)); e.rotation_euler = (0, 0, now * .9); [setattr(o, "rotation_euler", (0, (1 if i else -1) * (.2 + 1.0 * abs(math.sin(now * 16))), 0)) for i, o in enumerate(w)]
    for i, e in enumerate(X.get("bunt", ())): e.rotation_euler = (math.radians(8 * math.sin(now * 2.3 + i * 1.7)), 0, 0)
    for i, e in enumerate(X.get("ball", ())): e.rotation_euler = (math.radians(5 * math.sin(now * 1.7 + i)), math.radians(7 * math.sin(now * 1.3 + i * 2.1)), 0)
