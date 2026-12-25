# The shots of Sneeze, on the clock of the approved voice (S/long/sn2.words.json). Each: t = seconds into the shot, T = its length. Loaded by sneeze.py.
# Sets (all at the origin): street (Max's house at y 8, road at y -10, STORE and BARBER across it), store (freezers at y 5.6..8), sea (the raft), field (Max's spot at x -2.3, Gary at x 2.5, fence at y 7.2),
# home / bday / magic (the dining room, table along x), gym / gymprep / gymday (stage y 0..17 at z 2.6, seats face +y), box (inside the magic box), lid (looking up out of it).
sin, cos, rad = math.sin, math.cos, math.radians
SIT = dict(lL=(88, 0, 0), lR=(88, 0, 0)); MSIT = dict(lL=(60, 0, 0), lR=(60, 0, 0)); MZ = 1.6 - 1.5 * .88; SZ = 2.6  # a seated body; Max's root height on a gym chair; the stage floor
GATE = (.6, -4.0); YARD = (-4.6, 2.4); SPOT = (-2.3, 2.0); GAR = (2.5, 2.0); P1 = (2.2, 5.2)  # Max's pavement; behind the garden table; the exact same spot; Gary; Pip beside the magic box
def push(t, T, a, b, tg, l0, l1=None, tg2=None, **k): cam(t, [(0, a, tg, l0), (T, b, tg2 or tg, l1 or l0)], **k)
def cu(t, T, x, y, z=0, s=.88, d=4.8, lens=42, a=0, push_=.4, h=4.45, dz=0, tx=0, tz=0, **k):
    """chest-up: the camera sits d in front of a head at (x, y), on the side given by angle a (0 = the -y side, 180 = the +y side), and pushes in"""
    q = rad(a); u = V((sin(q), -cos(q), 0)); hd = V((x, y, z + h * s)); o = V((u.y, -u.x, 0)) * tx + V((0, 0, tz)); cam(t, [(0, hd + u * d + V((0, 0, dz)), hd + o, lens), (T, hd + u * (d - push_) + V((0, 0, dz)), hd + o, lens)], **k)
def mx(t, x, y, rot, pose=None, face="neutral", **k): return act("max", x, y, rot, t, pose, face, **k)
def pp(t, x, y, rot, pose=None, face="neutral", wand=None, **k):
    r = act("pip", x, y, rot, t, pose, face, **k); capefx(r, t)
    if wand: hold("wand", r, wand, 1.6, (180, 0, 0))
    return r
NOWHITE = ("a22", "a23", "a24")  # sneezes that come in a fast run: their burst keeps its colours but not the white flash (never two white flashes close together)
def sn(who, x, y, rot, t, ts, pose=None, face="neutral", pi=0, z=0, ps=1.0, f2="achoo", f1="tickle", scale=None, ex=False, g=None, arms=1.0, back_=34):
    """somebody sneezes at ts and is gone in a puff; returns the rig while they are still there"""
    k = SCALE.get(who, 1) if scale is None else scale; puff(pi, t, ts, (x, y, z + 3.3 * k), ps * k, col=power(who), hold=VAN, white=X["name"][:3] not in NOWHITE); aura(pi % 2, t, ts, (x, y, z), k, power(who))  # the trail builds with each gasp, then the burst in their own colours
    if gone(t, ts): return None
    p, f = sneeze(t, ts, gmix(keyed(pose, t) if isinstance(pose, list) else (pose or {}), g) if g else pose, face, f2, f1, arms=arms, back_=back_); return (ext if ex else act)(who, x, y, rot, t, p, f, z=z, scale=scale, live=False)
NOSTAR = ("a03", "a08", "a17", "a66")  # arrivals that follow a sneeze burst by less than 0.4 s: landing ring and sparkles only, no starburst (never two flashes close together)
def arrive(who, x, y, rot, t, t0, pose=None, face="scared", pi=1, z=0, scale=None, ex=False, ps=1.0, g=None, land=1.0, legs=True, drop=.8):
    """somebody pops out of a puff at t0, drops in from `drop` above (arms already windmilling) and lands off balance (land = how much; legs=False for somebody who lands sitting)"""
    k = SCALE.get(who, 1) if scale is None else scale; puff(pi, t, t0, (x, y, z + 3.2 * k), ps * k, .6, drift=(0, 0, .3), col=power(who), flat=True, white=X["name"][:3] not in NOSTAR); q = pop(t, t0); u = max(0, min(1, (t - t0 - .04) / .14)) if drop else 1
    return (ext if ex else act)(who, x, y, rot, t, pose, face, z=z + drop * k * (1 - u * u), scale=k * q, g=[g, {"sq": 1 + .1 * (1 - u)}, stumble(t, t0 + (.18 if drop else .1), land, legs, .14 if drop else 0)]) if q > 0 else None
def gary(t, rot=-78, neck=10, head=(0, 0, 0), **k): n = X["now"]; return G.set(GAR[0], GAR[1], rot, t, neck=neck + 2.2 * sin(n * 2.3), head=(head[0] + 2.2 * sin(n * 11), head[1] + 2.5 * sin(n * 1.7), head[2] + 3 * sin(n * 5.5)), **k)  # he never stands still: the neck sways and he chews
def gspit(t, ts, r, n=1):
    """Gary's spit launched at ts lands on r's head as splat number n (earlier ones stay)"""
    hit = spit(t, ts, G.mouth(), hp(r, SPL[n - 1][0])); splat(r, n if hit else n - 1, t, ts + .17); return hit
def mo(t, ts): return ez((t - (ts - .16)) / .1) * (1 - ez((t - (ts + .06)) / .16))  # Gary's mouth round a spit at ts
def flinch(t, th): k = max(0, t - th); return -16 * math.exp(-k * 7) * (1 if t >= th else 0)
def caped(r): stick("bcape", r, (0, 0, 0), part="body"); [setattr(o, "hide_render", True) for o in r.objs if o.parent in (r.aL, r.aR)]  # the barber's cape on: arms under it
def board(n, day, t=9, s=1): use("board"); at(use("g" + n), (-2.0, 6.74, 8.15), (0, 0, 0), s); at(use("d" + day), (-2.0, 6.72, 10.3), (0, 9 * spring(t, .1, 18, 5), 0), .95)  # the scoreboard behind them: the day card and Gary's wins
BROW = (0, -1.42, .09)
# ---------------- the gym crowd: extras on every seat but the reserved ones
SEATING = []
NEAR = {(-2.3, -11.6): "junie", (2.3, -11.6): "finn", (-6.9, -11.6): "lena", (6.9, -11.6): "curly", (-11.5, -11.6): "ava", (11.5, -11.6): "sam", (6.9, -7.0): "zoe", (-11.5, -7.0): "ruby",
        (-2.3, -16.2): "milo", (2.3, -16.2): "june", (-6.9, -16.2): "ruby", (6.9, -16.2): "ava"}  # the seats round Max's chair, the ones the close shots see: classmates, every one with a different look
def _seating():
    """who sits where. The seats near Max are set by hand (NEAR); the rest are dealt out so that copies of one person sit far apart and kids and grown-ups mix"""
    kids = [w for w in KIDS if w != "kid2"]; names = [w for q in range(max(len(kids), len(GROWN))) for w in kids[q:q + 1] + list(GROWN[q:q + 1])]; n = {w: 0 for w in names}; k = 0
    for x, y, z in SEATS:
        if any(abs(x - q[0]) < .1 and abs(y - q[1]) < .1 for q in (MAXSEAT, MOMSEAT, DADSEAT, LAUGH)): continue  # (compare with a tolerance: 2.3 + 4.6 is not exactly 6.9)
        w = next((v for q, v in NEAR.items() if abs(x - q[0]) < .1 and abs(y - q[1]) < .1), None)
        if w is None:
            near = {s[0] for s in SEATING if abs(s[2] - x) < 4.7 and abs(s[3] - y) < 4.7} | {v for q, v in NEAR.items() if abs(q[0] - x) < 4.7 and abs(q[1] - y) < 4.7}  # never next to, in front of or behind a copy of oneself
            for q in range(len(names)):
                w = names[(k * 7 + q) % len(names)]
                if n[w] < 8 and w not in near: break
            k += 1
        SEATING.append((w, n[w], x, y, z)); n[w] += 1
_seating()
def crowd(t, mode="sit", laugh=False, rows=6, on=0):
    """fill the gym seats. mode: sit (chatting) | quiet | gasp (from time on; quiet before it) | cheer. Nobody sits frozen, cheaply: each NAME has its own bit of acting
    (13 names, so neighbours differ), and each SEAT its own lean, turn and bounce on top (the copies are instances, so that is three numbers a seat)"""
    for k, w in enumerate(EXTRAS):
        ph = k * 1.7; q = k % 4; s1 = sin(t * 2.1 + ph)
        if mode == "cheer":
            f = ("happy", "grin", "happy", "awe")[q]; c = abs(sin(t * 11 + ph))
            if q == 0: p = dict(MSIT, aL=(158, -4 - 16 * c, 0), aR=(158, -4 - 16 * c, 0), head=(-10, 0, 0))  # claps over the head
            elif q == 1: p = dict(MSIT, aL=(150 + 22 * sin(t * 10 + ph), 14, 0), aR=(150 - 22 * sin(t * 10 + ph), 14, 0), head=(-8, 8 * s1, 0))  # pumps the fists in turn
            elif q == 2: p = dict(MSIT, aL=(66, -18 - 18 * c, 0), aR=(66, -18 - 18 * c, 0), head=(-4, 10 * s1, 0), lean=(4, 0, 0))  # claps in front
            else: p = dict(MSIT, aL=(160, 20 + 14 * sin(t * 8 + ph), 0), aR=(30, 10, 0), head=(-8, 0, 5 * sin(t * 8 + ph)), lean=(0, 0, 5 * sin(t * 8 + ph)))  # waves one arm
        elif mode == "gasp": o = ov((t - on - .03 * (k % 5)) / .12) if t > on + .03 * (k % 5) else 0; p = dict(MSIT, aL=(42 + 40 * o, 8 - 18 * o * (q % 2), 0), aR=(42 + 40 * o, 8 - 18 * o * (q % 2), 0), head=(3 - 11 * o, 12 * sin(t * 1.5 + ph) * (1 - c01(o)), 0), lean=(-7 * o, 0, 0), sq=1 + .05 * o); f = ("awe", "scared", "awe")[k % 3] if o > .3 else ("neutral", "worried")[k % 2]
        elif mode == "quiet": p = dict(MSIT, aL=(42, 6, 0), aR=(42 + (26 * bump((t + .3 * k) % 1.9, .3, .12, .3) if q == 1 else 0), 6, 0), head=(3 + 3 * s1 * (q == 2), 16 * sin(t * 1.5 + ph), 0), lean=(2 * (q == 3), 0, 1.5 * sin(t * 1.1 + ph))); f = ("neutral", "worried", "neutral", "sad")[q]
        else:
            f = ("smile", "neutral", "happy", "smile")[q]; c = abs(sin(t * 10 + ph))
            if q == 0: p = dict(MSIT, aL=(42, 6, 0), aR=(70 + 16 * sin(t * 6 + ph), 16, 0), head=(4 * abs(sin(t * 7 + ph)), 26, 0))  # talks to a neighbour, one hand going
            elif q == 1: p = dict(MSIT, aL=(42, 6, 0), aR=(42, 6, 0), head=(-4 + 3 * sin(t * 15 + ph), -24, 3 * sin(t * 15 + ph)), lean=(-3, 0, 0))  # laughs at it
            elif q == 2: p = dict(MSIT, aL=(64, -18 - 14 * c, 0), aR=(64, -18 - 14 * c, 0), head=(-4, 12 * s1, 0))  # claps already
            else: p = dict(MSIT, aL=(42, 6, 0), aR=(156, 18 + 12 * sin(t * 9 + ph), 0), head=(-8, 6 * s1, 0))  # waves at the stage
        if w == "kid2" and laugh: p = dict(MSIT, aL=(60, 10, 0), aR=(104 + 14 * abs(sin(t * 9)), 20, 0), head=(-10 + 4 * sin(t * 17), 0, 6 * sin(t * 17)), lean=(-6 + 3 * sin(t * 17), 0, 0)); f = "grin"
        _pose(SRC[w], w, t, p, f, True, k); SRC[w].place(0, 0, 0, 0, 1)
    for w, i, x, y, z in SEATING + [("kid2", 0, LAUGH[0], LAUGH[1], 0)]:
        if y < -7 - 4.6 * (rows - 1) - .1: continue
        e = INST[w][i]; e.instance_collection = FULL[w] if (w == "kid2" and laugh) else LITE[w]; s = SCALE.get(w, 1); ph = x * .7 + y * 1.3; b = ln = rl = yw = 0
        if w == "kid2" and laugh: b = .12 * abs(sin(t * 16))
        elif mode == "cheer": b = .34 * abs(sin(t * 7 + ph)) if int(abs(x * 3 + y)) % 3 else .08 * abs(sin(t * 9 + ph)); yw = .16 * sin(t * 3.1 + ph); rl = .07 * sin(t * 4.3 + ph); ln = -.03
        elif mode == "gasp": dl = on + .008 * math.hypot(x - MAXSEAT[0], y - MAXSEAT[1]); o = ov((t - dl) / .14) if t > dl else 0; ln = -.07 * o; b = .1 * bump(t, dl, .05, .2); yw = .05 * sin(t * 1.3 + ph) * (1 - c01(o))  # the gasp ripples out from Max's chair
        elif mode == "quiet": yw = .09 * sin(t * 1.3 + ph); rl = .025 * sin(t * 1.7 + ph * 2); ln = .02 * sin(t * .9 + ph)
        else: yw = .2 * sin(t * 1.9 + ph); rl = .04 * sin(t * 2.3 + ph); ln = .04 * sin(t * 1.4 + ph * .7); b = .05 * max(0, sin(t * 5 + ph)) ** 4
        e.location = (x, y, z + 1.6 - 1.5 * s + b); e.rotation_euler = (ln, rl, math.pi + .1 * sin(x * 3 + y) + yw); e.scale = (s,) * 3
def folks(t, mode="sit", dad=True, on=0, lk=0):
    """Mom and Dad in the front row either side of Max's chair (she is on his left, so she turns her head + to look at it; he turns -). lk: how far they have turned to the chair"""
    B = dict(MSIT, aL=(42, 6, 0), aR=(42, 6, 0)); fm = fd = dict(sit="smile", quiet="worried", gasp="awe", cheer="happy")[mode]
    if mode == "cheer": gm = [clap(t, 0, None, 22, 156), seatbounce(t, 9, .14)]; gd = [({"aL": (150 + 20 * sin(t * 10), 14, 0), "aR": (150 - 20 * sin(t * 10), 14, 0)}, 1), seatbounce(t + .2, 8, .12)]
    elif mode == "gasp": o = c01(go(t, on + .04, .12)); u = c01(go(t, on + .09, .12)); gm = [({"aL": (84, -14, 0), "aR": (84, -14, 0)}, o), {"lean": (-8 * o, 0, 0), "head": (-6 * o, 30 * o, 0), "sq": 1 + .05 * o}]; gd = [({"aL": (60, 30, 0), "aR": (60, 30, 0)}, u), {"lean": (-8 * u, 0, 0), "head": (-6 * u, -30 * u, 0), "sq": 1 + .05 * u}]; fm = "awe" if o > .3 else "worried"; fd = "awe" if u > .3 else "worried"
    elif mode == "quiet": gm = [({"aR": (72, -26, 0)}, .8), {"head": (2, 30 * lk + 8 * sin(t * 1.4) * (1 - lk), 0)}, slump(t, 0, .01, .5 * lk)]; gd = [{"head": (3, -30 * lk + 12 * sin(t * 1.1 + 2) * (1 - lk), 0)}, slump(t, 0, .01, .6 * lk)]
    else: gm = [wave(t, .15, "L", None, 11, 150), seatbounce(t, 7, .05)]; gd = [{"head": (0, -22 * ez((t - .3) / .3) * (1 - ez((t - 1.0) / .3)), 0)}, nod(t, .7, 2, 6, .22)]
    act("maxmom", *MOMSEAT, 180, t, B, fm, z=.1, g=gm)
    if dad: act("maxdad", *DADSEAT, 180, t, B, fd, z=.1, g=gd)
def seated(t, pose=None, face="neutral", **k): return mx(t, *MAXSEAT, 180, dict(dict(MSIT, aL=(46, 8, 0), aR=(46, 8, 0)), **(pose or {})), face, z=MZ, **k)  # MSIT: Max is always seen from the front, so his feet point down, not soles-first at the lens
# ================================================================= HOOK: frame 1 is the climax face, bright and flat-lit. The same shot comes back at the climax and closes the loop.
def hook(t, T):
    """face first. The first second has three beats (only the opening: when the shot comes back at the climax his eyes must stay wide open, that is the whole trick):
    0.0 grit teeth and wide eyes (frame 1), 0.35 a gasp, the eyes squeezing, 0.65 a shaking held breath; the camera punches in on each beat and the glow behind him grows"""
    first = X["now"] < 2; k = .6 + .8 * t; crowd(t, "quiet", rows=3); p, f = sneeze(t, T + .2, dict(MSIT, head=(-5, 0, 0), lean=(-3, 0, 0), aL=(52, 12, 0), aR=(52, 12, 0)), "wide", "achoo2", "wide", back_=7 if X["now"] > 2 else 2)
    if first: f = [(0, "wide"), (.35, "achoo"), (.65, "worried+blink")] if t < T + .08 else f; k = .5 + (.6 if t > .35 else 0) + (1.2 if t > .65 else 0)
    g2 = [{"chest": 1.0 * bump(t, .35, .06, .26) + .7 * ez((t - .65) / .1), "head": (-5 * bump(t, .35, .06, .24) + 4 * ez((t - .65) / .1), 0, 0), "sq": 1 + .05 * bump(t, .35, .06, .2), "aL": (16 * bump(t, .35, .06, .3), 6, 0), "aR": (16 * bump(t, .35, .06, .3), 6, 0)}] if first else []
    r = seated(t, p, f, live=False, g=[tremble(t, k), breathe(t, 1.2, 13), {"aL": (6 * k, 4 * k, 0), "aR": (6 * k, 4 * k, 0)}] + g2); aura(0, t, T + .2, (MAXSEAT[0], MAXSEAT[1], MZ), SCALE.get("max", 1), rad=3.0, gs=(.04, .35, .65, .93) if first else None); X["key"] = .85 - (.12 * ez((t - .3) / .15) + .2 * ez((t - .6) / .2) if first else 0); X["rimk"] = .8  # (key low, and lower still as the camera closes in: with his face tipped up to the ceiling lights a full key burns the skin pale)
    if first: cu(t, T, *MAXSEAT, MZ, d=4.0, lens=40, a=186, push_=.55, h=4.5, dz=.2, tz=.3, shake=.01 + .03 * t, crash=[(.35, .07, .09), (.65, .08, .09)], hit=[(.35, .03), (.65, .05)])
    else: cu(t, T, *MAXSEAT, MZ, d=3.5, lens=40, a=186, push_=.3, h=4.5, shake=.01 + .02 * t, crash=[(.62, .06)])  # eye level, the head ~38 % of the frame, eyes wide open, holding in the sneeze
shot("a00_hook", 0.0, "gym", "gym")(hook)
@shot("a01_achoo", 0.98, "gym", "gym")
def _(t, T):
    crowd(t, "gasp", rows=3, on=.24); folks(t, "gasp", on=.24); sn("max", *MAXSEAT, 180, t, .2, dict(MSIT, head=(-5, 0, 0), lean=(-3, 0, 0), aL=(52, 12, 0), aR=(52, 12, 0)), "wide", 0, MZ, 1.25, "achoo2", "wide", back_=10); X["key"] = .9
    cu(t, T, *MAXSEAT, MZ, d=5.6, lens=36, a=174, push_=-.5, shake=.02, hit=[(.2, .12)], crash=[(.2, -.08)])
@shot("a02_chair", 1.54, "gym", "gym")
def _(t, T):
    crowd(t, "gasp", rows=4, on=-1); folks(t, "gasp", on=-1); puff(0, t + .33, 0, (MAXSEAT[0], MAXSEAT[1], MZ + 2.9), 1.1); X["key"] = 1.6; X["namecard"].location.z = .2 * abs(sin(t * 13)) * math.exp(-t * 3.2); sparkle(t, .22, (MAXSEAT[0], MAXSEAT[1], MZ + 3.4), .7)
    push(t, T, (-1.2, -1.2, 4.2), (-1.6, -2.9, 3.8), (-2.3, -7.4, 2.9), 36, whip=2.2, crash=[(.36, .07)])  # the empty chair with his name on it
# ================================================================= THE RULE: most people twice a year; Max forty times a day
@shot("a03_most", 2.26)
def _(t, T):
    ts = .5; r = sn("jdad", 2.2, -4.1, 10, t, ts, dict(aL=(30, 10, 0)), "smile", 0, ex=True); R["cam"].data.dof.aperture_fstop = 5.6
    drive(t, -.1, -4.0, 9.0, -10.2, .7); catjump(t, ts - .08, (4.9, -3.4, 3.73), -40, 1.1, 55)  # a car passes low in the foreground; the cat on the mailbox goes straight up at the ACHOO
    q = arrive("jdad", 0, 4.3, 0, t, .72, dict(lL=(0, 52, 0), lR=(0, 52, 0), aL=(40, 60, 0), aR=(40, 60, 0), head=(14, 0, 0)), [(0, "scared"), (1.0, "shout"), (1.26, "worried")], 1, 13.5, ex=True, legs=False, land=1.2, drop=1.0, g=teeter(t, .96, 1.0, 1, .5)) if t >= .7 else None  # ...and he drops onto the roof, tips, windmills, nearly goes over
    cam(t, [(0, (3.3, -13.2, 2.6), (2.5, -3.2, 4.5), 28), (.58, (3.1, -12.6, 2.7), (2.5, -3.2, 4.7), 28), (.76, (3.0, -12.4, 2.8), (.2, 4.0, 15.2), 44), (T, (2.9, -12.0, 2.9), (.2, 4.0, 15.5), 46)], hit=[(.5, .12), (.9, .08)])  # beat 1: on him and the street; then a whip tilt up to the roof
    facelit((2.2, -4.4, 4.6) if t < .64 else (0, 4.0, 18.0), 95 if t < .64 else 160, 3.4 if t < .64 else 4.2); birds(t, T, (-1.3, .86), (-.35, .92), 80)  # a flock high in the left corner, well clear of the roof
@shot("a04_forty", 3.62)
def _(t, T): sn("max", *GATE, 0, t, .46, dict(aL=(20, 10, 0)), "neutral"); cu(t, T, *GATE, d=6.2, push_=.7, a=-8, tz=-.35, hit=[(.46, .12)], whip=-1.6, crash=[(.34, .08, .1)])  # wide enough for the arms going up; the whole wind-up plays before the ACHOO
@shot("a05_again", 4.34)
def _(t, T):
    x = 3.9 - 2.3 * t; k = ez((t - .42) / .1); r = mx(t, x, -4.1, -68, walk(t, 1.8, 26, 10, 6, .12, head=(12, 16, 0)), [(0, "sad"), (.46, "tickle")], live=False, g=[slump(t, -1, .1, .7 * (1 - k)), {"head": (-16 * k, 0, 0), "lean": (-5 * k, 0, 0)}])  # ...and he trudges back, and already feels the next one coming (no spit here: he has not met Gary yet)
    push(t, T, (x - 4.6, -8.2, 3.8), (x - 4.4, -8.0, 3.8), (x - .2, -4.1, 3.7), 40, linear=True, sway=1.2); facelit((x, -4.1, 4.1), 150)
@shot("a06_max", 5.04)
def _(t, T):
    r = mx(t, *YARD, 0, dict(aR=(30, 10, 0)), [(0, "smile"), (.3, "happy")], g=[wave(t, .14, "R", None, 13, 160), {"aR": (0, -14 * c01(go(t, .14, .16)), 0)}, talk(t, BEAT["a06"], 5), jump(t, .44, .22, .22, arms=0)]); at(use("sandwich"), (YARD[0], .3, 2.68))  # a big wave, a nod on each word, a little hop on "Max"
    cu(t, T, *YARD, d=6.4, lens=40, push_=.5, a=6, crash=[(.38, .07)]); facelit((YARD[0], YARD[1], 4.1), 135); warmface()  # (a face light: under the porch roof his face went grey) a touch wider than before: the whole waving arm stays in frame
@shot("a07_sandwich", 5.88)
def _(t, T):
    ts = 1.0; P = lambda q: dict(aL=(20 + 62 * ov(q / .3), -30 * ov(q / .3), 0), aR=(20 + 62 * ov(q / .3), -30 * ov(q / .3), 0), head=(8 * ez(q / .3), 0, 0)); B = lambda q: [seatbounce(q, 12, .06, 1 - ez((q - .3) / .1))]  # he snatches it up (overshoot), bouncing with joy
    r = sn("max", *YARD, 0, t, ts, P(t), [(0, "smile"), (.3, "grin")], arms=0, g=B(t), back_=26); e = use("sandwich")
    if r: h = (r.hand("L") + r.hand("R")) / 2; at(e, (h.x, h.y - .1, h.z + .05), (-14, 0, 0))
    else:  # the sandwich hangs a moment exactly where his hands last were, then drops on the plate and bounces
        q = ts + VAN - .001; r0 = act("max", *YARD, 0, q, sneeze(q, ts, P(q), "smile", arms=0, back_=26)[0], "smile", live=False); h = (r0.hand("L") + r0.hand("R")) / 2; r0.show(False); z0 = h.z + .05
        f = min(1, max(0, (t - ts - .16) / .3)); z = z0 + (2.68 - z0) * f * f + (.16 * abs(sin((t - ts - .46) * 14)) * math.exp(-(t - ts - .46) * 6) if f >= 1 else 0); at(e, (h.x + (YARD[0] - h.x) * f, h.y - .1 + (.3 - h.y + .1) * f, z), (-14 * (1 - f), 0, 20 * f))
    cam(t, [(0, (-3.9, -4.6, 3.9), (-4.6, 2.2, 3.7), 34), (1.0, (-4.0, -4.2, 3.9), (-4.6, 2.0, 3.6), 34), (T, (-4.2, -3.4, 3.7), (-4.6, .6, 2.9), 38)], hit=[(1.0, .08), (1.46, .05)]); facelit((YARD[0], YARD[1], 4.1), 135 if t < 1.0 + VAN else 0); warmface()
@shot("a08_problem", 7.92)
def _(t, T):
    sn("june", -1.7, -4.1, 10, t, .28, dict(aR=(40, 10, 0)), "smile", 0, ex=True); R["cam"].data.dof.aperture_fstop = 4
    if t >= .5: z = max(0, 2.6 - 16 * max(0, t - .62) ** 2); arrive("milo", 1.7, -4.1, -12, t, .52, dict(aL=(150, 30, 0), aR=(150, 30, 0), lL=(20, 10, 0), lR=(-10, 10, 0)) if z > 0 else dict(aL=(40, 40, 0), aR=(40, 40, 0)), "scared", 1, z, ex=True, land=0, g=[stumble(t, 1.02, 1.3)] if z <= 0 else [{"aL": (0, 14 * sin(t * 30), 0), "aR": (0, -14 * sin(t * 30), 0), "lL": (14 * sin(t * 26), 0, 0), "lR": (-14 * sin(t * 26), 0, 0)}], drop=0); dust(t, 1.02, (1.7, -4.3, .3), .7)  # one goes, one drops in: he pedals the air, lands in a squash and a scuff of dust
    push(t, T, (.1, -15.0, 3.3), (.1, -14.2, 3.4), (.1, -4.1, 3.3), 26, hit=[(.28, .08), (1.02, .12)])
# ---------------- Mom in the freezer, Dad on the barber's roof, the mailman at sea
@shot("a09_mom", 9.20, "store", "store")
def _(t, T):
    ts = .6; r = sn("maxmom", -1.0, 1.0, -6, t, ts, dict(aR=(30, 8, 0), head=(0, 4, 0)), "smile", arms=0, g=[({"aR": (72, 30, 0)}, wind(t, ts))])  # the basket arm stays down; the free hand flies up
    if r: hold("basket", r, "L", 3.22)
    else: f = min(1, (t - ts) / .28); q = t - ts - .28; at(use("basket"), (.70, .58, max(0, .58 * (1 - f * f)) + (.13 * abs(sin(q * 16)) * math.exp(-q * 7) if q > 0 else 0)), (6 * spring(t, ts + .28, 20, 7), 0, -6))  # it drops, bounces, rocks
    cu(t, T, -1.0, 1.0, s=1, d=6.4, lens=40, push_=.5, a=-12, hit=[(ts, .08), (.88, .05)])  # the whole FROZEN sign sits over her head, above the freezer door she is about to land behind
@shot("a10_freezer", 10.32, "store", "store")
def _(t, T):
    arrive("maxmom", .03 * sin(t * 46), 7.0, 0, t, 0, dict(aL=(46, -24, 0), aR=(46, -24, 0), head=(4, 0, 2 * sin(t * 40)), lean=(4, 0, 0)), [(0, "scared"), (.6, "worried")], 1, .3, .92, legs=False, land=.5, g=[{"aL": (0, 9 * sin(t * 21), 0), "aR": (0, -9 * sin(t * 21), 0)}, look(t, [(.3, 0), (.46, 24), (.62, -20), (.8, 0)])], drop=0); at(use("basket"), (-4.2, 1.6, 0), (0, 0, 30))  # she shivers, rubs her arms, looks left and right at the frozen peas
    push(t, T, (.5, -5.0, 4.3), (.4, -3.6, 4.2), (0, 6.9, 4.0), 50, hit=[(.06, .06)]); X["key"] = 1.1
@shot("a11_barber", 11.40)
def _(t, T):
    ts = .62; r = sn("maxdad", BX + 3.1, -23.1, 180, t, ts, dict(lL=(56, 0, 0), lR=(56, 0, 0), head=(4, 0, 0)), "smile", 0, 0, arms=0); b = ext("grandpa", BX + 4.95, -25.3, 190, t, dict(aL=(134 + (7 * sin(t * 18) if t < ts else 0), -8, 0), head=(4, 6, 0)), [(0, "smile"), (ts + .05, "awe")], g=[recoil(t, ts + .06, 1, 0), ({"aR": (70, 30, 0)}, bump(t, ts + .06, .06, .4)), dtake(t, ts + .3, -22)]); h = ehand("grandpa", "L"); R["scis"].at((h.x, h.y, h.z + .25), (0, 0, 20), 10 + (14 * abs(sin(t * 18)) if t < ts else 22), .24); F.COL["scissors"].hide_render = False  # the barber jumps, then looks round for his customer
    if r: caped(r)
    else: f = min(1, (t - ts) / .3); at(use("bcape"), (BX + 3.1, -23.1, 2.0 - .55 * f * f), (0, 0, 180), (1, 1, 1 - .78 * f))  # the cape sinks onto the empty chair
    push(t, T, (14.7, -14.6, 4.2), (14.6, -15.5, 4.2), (14.45, -23.2, 3.7), 40, hit=[(ts, .08)]); X["key"] = 1.5; facelit((BX + 3.1, -23.1, 4.3), 110)
@shot("a12_roof", 12.60)
def _(t, T):
    r = arrive("maxdad", BX, -21.3, 180, t, .04, dict(lL=(0, 54, 0), lR=(0, 54, 0), head=(10, 0, 0)), [(0, "scared"), (.7, "worried")], 1, 10.17, 1.0, legs=False, land=1.2, g=look(t, [(.45, 0), (.6, 26), (.8, -22), (.98, 0)]))  # he rocks on the ridge, then looks about: where am I
    if r: caped(r)
    push(t, T, (14.2, -8.5, 3.6), (13.8, -9.5, 3.9), (BX, -21.2, 12.0), 45, tg2=(BX, -21.2, 12.6), hit=[(.08, .08)]); birds(t, T, (-1.3, .52), (-.45, .64), 90)
@shot("a13_half", 13.68)
def _(t, T):
    r = act("maxdad", BX, -21.3, 180, t, dict(lL=(0, 54, 0), lR=(0, 54, 0), head=(0, 0, 0)), [(0, "worried"), (.35, "neutral+u"), (.7, "sad")], z=10.17, g=[{"head": (-10 * bump(t, .3, .1, .3), 0, 5 * bump(t, .3, .1, .3))}, slump(t, .68, .2)]); caped(r)  # he rolls his eyes up at what is left of his hair, then sags
    cu(t, T, BX, -21.3, 10.17, 1, d=5.6, lens=42, a=206, push_=.5, crash=[(.14, .08)])
@shot("a14_mailman", 14.60)
def _(t, T):
    ts = .72; r = sn("mailman", 3.0, -4.9, 10, t, ts, dict(aL=(74, 16, 0), head=(0, 6, 0)), "smile", arms=0, g=[{"aL": (8 * sin(t * 9), 0, 0)}, ({"aR": (72, 30, 0)}, wind(t, ts))])
    if r: stick("bag", r, (-.4, -.84, -.4), part="body"); h = r.hand("L"); at(use("letter0"), (h.x + .1, h.y - .12, h.z + .1), (0, 0, 10))
    else: [at(use(f"letter{i}"), (3.0 + (.7, .1, -.5)[i] + .3 * sin(t * 6 + i * 2), -4.9 - .4 + .2 * i, max(.08, (3.0, 3.6, 2.6)[i] - (3.2 + i * .5) * (t - ts) ** 1.3)), (60 * sin(t * 7 + i), 0, 40 * i + 200 * (t - ts))) for i in range(3)]  # his letters flutter down
    push(t, T, (2.2, -11.4, 4.2), (2.6, -10.6, 4.2), (3.7, -4.6, 3.9), 40, hit=[(ts, .08)])
@shot("a15_sea", 15.92, "sea", "sea")
def _(t, T):
    b = .14 * sin(t * 2.2); X["raft"].location = (0, 0, b); X["raft"].rotation_euler = (rad(1.6 * sin(t * 2.2 + 1)), rad(2.2 * sin(t * 1.7)), 0); r = act("mailman", -.3, -.4, -12, t, dict(aL=(10, 10, 0), aR=(64, 8, 0), head=(4, 0, 0)), [(0, "neutral"), (.3, "neutral+l")], z=.56 + b, g=[({"aR": (96, 4, 0)}, go(t, .1, .14, .3, .2)), look(t, [(.25, 0), (.5, 30)]), slump(t, .55, .2, .6)])  # he holds the letter out to nobody, looks along the horizon, sags
    stick("beard", r, (0, -.62, 3.93)); stick("bag", r, (-.4, -.84, -.4), part="body"); h = r.hand("R"); at(use("letter0"), (h.x, h.y - .12, h.z + .2), (10, 0, -16)); X["fin"].location = (5.2 * cos(t * .9 + 4.2), 5.2 * sin(t * .9 + 4.2), -.25); X["fin"].rotation_euler = (0, 0, t * .9 + 4.2 + math.pi)
    push(t, T, (3.4, -15.0, 4.0), (3.0, -13.6, 3.9), (.3, 0, 3.7), 36, sway=1.6); R["cam"].data.dof.aperture_fstop = 4; birds(t, T, (-1.25, .86), (.2, .8), 60)  # the camera rolls with the swell; gulls
# ---------------- But me? The exact same spot: a field two miles from town, next to a llama named Gary
@shot("a16_butme", 16.70)
def _(t, T): sn("max", *GATE, 0, t, .74, dict(aL=(8, 8, 0), aR=(8, 8, 0)), "smile", g=shrug(t, .0, .1)); cu(t, T, *GATE, d=5.3, lens=44, push_=.4, a=10, hit=[(.74, .1)])
@shot("a17_spot", 17.66, "field")
def _(t, T):
    sw = keyed([(.3, 0), (.64, 1), (.88, -1), (1.08, 0), (1.3, .25)], t)  # the arms swing against each head turn and one foot shifts, so he never stands like a doll
    r = arrive("max", *SPOT, 16, t, .06, dict(aL=(-10 + 30 * sw, 1, 0), aR=(-10 - 30 * sw, 1, 0), lL=(9 * sw, 0, 0), lR=(-9 * sw, 0, 0)), [(0, "scared"), (.6, "neutral"), (1.0, "sad")], land=1.4, g=[look(t, [(.46, 0), (.64, 42), (.88, -38), (1.08, 0)]), {"lean": (0, 0, keyed([(.46, 0), (.64, 4), (.88, -4), (1.08, 0)], t))}, slump(t, 1.1, .25)]); dust(t, .12, (SPOT[0], SPOT[1] - .3, .3), .7); R["cam"].data.dof.aperture_fstop = 4  # he lands off balance in a scuff of dust, looks left, looks right, sags: here again
    push(t, T, (-.6, -6.4, 1.5), (-.9, -5.6, 1.7), (-2.3, 2, 2.5), 28, hit=[(.1, .1)]); birds(t, T, (.25, .92), (1.3, .82), 80)
@shot("a18_field", 19.08, "field")
def _(t, T):
    r = mx(t, *SPOT, 62, dict(head=(-14, 8, 0)), "worried", g=[dtake(t, .2, 14), shrug(t, .62, .3), slump(t, 1.05, .25)]); gary(t, -74, 8, (0, 14 - 30 * ez((t - .2) / 1.0), 0), flick=.9); emote("...", r, t, .7, .7, 1.1); R["cam"].data.dof.aperture_fstop = 5.6  # Max throws his arms out and sags; Gary slowly turns his head
    push(t, T, (3.5, -21, 8.0), (3.0, -19, 7.4), (0, 3, 3.6), 35)
@shot("a19_gary", 20.52, "field")
def _(t, T): k = ez((t - .1) / .85); gary(t, -34, 6, (0, -20 + 52 * k, 4 * k), flick=1.02); h = G.eyes(); push(t, T, (h.x - 1.2, h.y - 7.4, h.z - .2), (h.x - 1.0, h.y - 6.6, h.z - .2), (h.x, h.y + .4, h.z - .9), 44, crash=[(.88, .09)])  # the slow head turn, chewing all the way; both ears snap on his name
@shot("a20_noblink", 21.86, "field")
def _(t, T): gary(t, -8, 6, (0, 8, 5 * bump(t, .46, .12, .6)), chew=0, live=False, flick=.5); h = G.eyes(); push(t, T, (h.x - .1, h.y - 3.4, h.z + .05), (h.x - .1, h.y - 2.5, h.z + .05), (h.x, h.y, h.z), 50, shake=.004)
def two(t, face="neutral", pose=None, neck=40, ghead=(0, 0, 0), ts=None, n=1, rot=68, g=None, fl=.9, **k):
    """the staring contest: Max on his spot, Gary's long neck down at eye level; ts = when Gary spits (splat n)"""
    m = mo(t, ts) if ts is not None else 0; gary(t, -78, neck - 10 * m, (ghead[0] - 14 * m + (9 * spring(t, ts + .06, 20, 7) if ts is not None else 0), ghead[1], ghead[2]), mouth=m, **k); p = dict(pose or {}); p.setdefault("head", (-6, 0, 0)); r = mx(t, *SPOT, rot, p, face, g=[g, recoil(t, ts + .17, fl) if ts is not None else None])  # Gary rears back, spits, his head kicks; Max takes it with his whole body (fl = how much)
    if ts is not None: gspit(t, ts, r, n)
    elif n > 1: splat(r, n - 1)
    return r
def twocam(t, T, z=4.3, lens=32, d=13.0, **k): push(t, T, (.3, -d, z + .1), (.3, -d + .8, z + .1), (.1, 2, z), lens, **k)  # both of them, whole: Max left, Gary right
@shot("a21_spits", 22.80, "field")
def _(t, T): two(t, [(0, "worried"), (.57, "strain")], dict(head=(-10, 0, 0)), 34, ts=.4, g=[{"lean": (5 * (1 - ez((t - .5) / .1)), 0, 0)}]); twocam(t, T, hit=[(.57, .09)])
@shot("a22_m1", 23.76, "field")
def _(t, T):
    m = mo(t, .34); gary(t, -78, 34 - 10 * m, (-14 * m, 0, 0), mouth=m); r = arrive("max", *SPOT, 60, t, 0, dict(head=(-8, 0, 0)), [(0, "worried"), (.51, "strain")], land=.8, g=recoil(t, .51, .9))
    if r: gspit(t, .34, r, 1)
    push(t, T, (4.8, -5.7, 4.4), (4.5, -5.3, 4.4), (-1.9, 2, 3.9), 30, hit=[(.51, .08)], whip=1.5)  # over Gary's shoulder
@shot("a23_m2", 24.44, "field", "dusk")
def _(t, T): r = two(t, [(0, "sad"), (.3, "strain")], dict(head=(-6, 0, 0)), 36, ts=.1, n=2, rot=50, g=slump(t, -1, .1, .7), fl=.6); cu(t, T, *SPOT, d=5.6, lens=42, a=28, push_=.3, tx=.5, hit=[(.27, .06)])
@shot("a24_m3", 24.96, "field", "grey")
def _(t, T): r = two(t, "neutral", dict(head=(0, 0, 0)), 36, ts=.04, n=3, rot=40, g=slump(t, .24, .15, .8), fl=.12); cu(t, T, *SPOT, d=4.8, lens=44, a=18, push_=.25, tx=.3, crash=[(.21, .06)])  # the third time he does not even flinch: he just sags
@shot("a25_walk", 25.38, "field")
def _(t, T):
    y = 3.4 + 2.4 * t; r = mx(t, -7, y, 180, walk(t, 1.8, 26, 8, 7, .12, head=(14, 0, 0)), "sad", live=False, g=[{"head": (0, 0, 3 * sin(t * 1.8 * pi)), "sq": .97}]); splat(r, 3); gary(t, 150, 6, (0, -30 + 14 * sin(t * 2), 0), flick=.4); R["cam"].data.dof.aperture_fstop = 8; R["catF"].location = (-11.2, 5.6, 5.2); R["catF"].rotation_euler = (0, 0, rad(170))  # the cat has hopped onto the sign to watch him go
    push(t, T, (-9.4, y + 11, 3.0), (-9.4, y + 11, 3.0), (-9.4, y, 3.6), 26, linear=True, sway=1.0)  # the long walk home, past the back of the TOWN 2 MI sign
@shot("a26_missed", 26.24, "field")
def _(t, T):
    y = 9.0 + 2.4 * t; r = mx(t, -7, y, 180, walk(t + .86, 1.8, 26, 8, 7, .12, head=(14, 0, 0)), [(0, "sad"), (.5, "sad+d")], live=False, g=[noway(t, .38, 2, 10, .26), breathe(t, 1.5, 6)]); splat(r, 3); R["catF"].location = (-11.2, 5.6, 5.2); R["catF"].rotation_euler = (0, 0, rad(170))
    cu(t, T, -7, y, d=4.7, lens=42, a=206, push_=0, linear=True)
# ---------------- every class photo, every pizza day, every single thing Pip has ever done
@shot("a27_photo", 27.22, "gymday", "gymday")
def _(t, T):
    for i, (w, x, y, z, f, hd) in enumerate((("finn", -2.5, -2.4, 0, "smile", 0), ("sam", 2.5, -2.4, 0, "awe", -34), ("june", -1.85, 1.4, SZ, "happy", 0), ("junie", 1.85, 1.4, SZ, "smile", -18))): ext(w, x, y, 0, t, dict(head=(0, hd * ov((t - .1 - .06 * i) / .18), 0), aL=(6, 6, 0)), f, z=z, seed=i, g=[jump(t, .34, .25, .24) if i == 0 else None, wave(t, .3, "R", None, 12) if i == 2 else None])  # heads snap round to the gap one after the other; one kid hops, one waves at the camera
    fl = bump(t, .72, .02, .1); sc.view_settings.exposure = .5 * fl; puff(0, t + .16, 0, (0, -2.4, 2.9), .9); R["cam"].data.dof.aperture_fstop = 4  # the flash goes off anyway  # the gap in the front row is Max
    push(t, T, (1.0, -12.8, 2.9), (.8, -12.0, 2.9), (0, -1.5, 3.9), 24)
@shot("a28_pizza", 28.22, "gymday", "gymday")
def _(t, T):
    use("lunch"); [ext(w, x, -9.1, 0, t, dict(SIT, aL=(58, -8, 0), aR=(58 + 5 * sin(t * 9 + i), -8, 0), head=(4 + 4 * abs(sin(t * 8 + i * 2)), hd, 0)), f, z=1.59 - 1.5 * SCALE[w], seed=i, g=[point(t, .45, "R", 80, 30, .3) if i == 0 else laugh(t, .55)]) for i, (w, x, f, hd) in enumerate((("milo", 1.8, "grin", -22), ("curly", 4.6, "happy", -30)))]
    k = ez((t - .2) / .5); R["catG"].location = (-.6, -8.75, 2.0 + .06 * abs(sin(t * 10)) * ez((t - .5) / .2)); R["catG"].rotation_euler = (0, 0, rad(-24)); at(use("pizza"), (-.6, -11.3 + .8 * k, 2.9), (0, 0, 0), 1.0)  # Max's empty place: his slice slides off toward two gray ears
    push(t, T, (-3.6, -17.2, 4.3), (-3.3, -16.6, 4.2), (1.5, -9.6, 3.5), 28); R["cam"].data.dof.aperture_fstop = 4
@shot("a29_every", 29.12, "home", "home")
def _(t, T): pp(t, 2.0, -3.0, -6, dict(head=(-12, 0, 0), aL=(8, 8, 0)), [(0, "neutral+l"), (.34, "neutral+r"), (.7, "neutral"), (.95, "smile")], g=[look(t, [(0, 22), (.26, 22), (.4, -22), (.62, -22), (.8, 0)]), wave(t, 1.0, "L", None, 13, 120)]); cu(t, T, 2.0, -3.0, s=.72, d=4.6, lens=42, a=-8, push_=.5, dz=.5)
@shot("a30_pip", 30.50, "home", "home")
def _(t, T):
    pp(t, 2.0, -3.0, 4, dict(head=(-10, 0, 0)), "happy", live=False, g=[jump(t, .05, .6, .3), jump(t, .49, .7, .3)]); dust(t, .36, (2.0, -3.2, .2), .4); dust(t, .8, (2.0, -3.2, .2), .4, 3)  # two real jumps: crouch, stretch, squash on landing
    push(t, T, (1.0, -10.4, 2.4), (1.2, -9.6, 2.5), (2.0, -3.0, 2.6), 30, hit=[(.35, .05), (.79, .06)])
CHAIR = (-4.2, -19.6, 0)
def court(t, face="happy", pose=None, yaw=0, rot=90, g=None):  # Pip on the gym floor with a ball; a folding chair stands empty on the sideline
    r = pp(t, -6, -24, rot, pose or dict(aL=(150, 20, 0), aR=(150, 20, 0), head=(-8, yaw, 0)), face, g=g); at(use("fchair"), CHAIR, (0, 0, 70)); return r
@shot("a31_games", 31.36, "gymday", "gymday")
def _(t, T): court(t, g=[{"dz": .5 * 4 * min(1, t / .4) * (1 - min(1, t / .4)), "sq": 1 + .08 * sin(pi * min(1, t / .4))}, crouch(math.exp(-(t - .4) * 11) * max(0, cos((t - .4) * 12)) if t > .4 else 0)]); at(use("ballp"), (-6.6, -24.2, 6.8 + 3.2 * t - 5 * t * t), (0, 200 * t, 0)); push(t, T, (4.6, -18.6, 3.2), (3.8, -18.9, 3.2), (-5.6, -22.2, 3.4), 30, whip=-1.5)  # the jump shot: he is in the air as the ball leaves, lands in a squash
@shot("a32_bday", 32.08, "bday", "home")
def _(t, T):
    pp(t, 0, 3.4, 8, dict(SIT, aL=(30, 10, 0), aR=(30, 10, 0), head=(6, 14, 0)), "grin", z=.86, g=[seatbounce(t, 11, .07), clap(t, .08, None, 20, 56)]); [setattr(o, "scale", (1, 1, 1 + .25 * sin(t * 21 + i))) for i, o in enumerate(X["flames"])]
    push(t, T, (3.4, -4.6, 4.8), (3.2, -3.9, 4.7), (1.7, 1.4, 4.0), 44, crash=[(.18, .06)])
def family(t, T, ts, tt):
    """the birthday table: Pip blows at the cake, Max next to him winds up a sneeze at ts (on the shot clock tt)"""
    b = ez((tt - .45) / .25); inh = bump(tt, .2, .2, .12); pp(t, 0, 3.4, 6, dict(SIT, aL=(30, 10, 0), aR=(30, 10, 0), head=(2 - 8 * inh, 10, 0), lean=(3 - 6 * inh + 9 * b * (1 - ez((tt - 1.0) / .3)), 0, -4), chest=inh), ("smile" if tt < .45 else "awe" if tt < .75 else "happy") if tt < 1.6 else "awe", z=.86, g=[dtake(tt, 1.56, -44), seatbounce(tt, 10, .05, ez((tt - .75) / .1) * (1 - ez((tt - 1.4) / .1)))])  # a big breath in, the blow, a happy bounce, then the double take at the empty chair
    for i, o in enumerate(X["flames"]): o.hide_render = tt > .62 + i * .06; o.scale = (1 + .5 * b, 1, 1 - .4 * b)
    X["cakelight"].data.energy = 260 * max(0, 1 - max(0, tt - .62) / .4); act("maxmom", -1.7, 6.2, 6, t, dict(head=(6, 0, 0)), "awe" if tt > 1.52 else "happy", g=[clap(tt, 0, 1.35, 22, 70), recoil(tt, 1.52, 1)])  # Mom claps, and jumps when Max goes
    return sn("max", -3.4, 3.3, 0, tt, ts, dict(SIT, aL=(30, 10, 0), aR=(30, 10, 0), head=(0, 12, 0)), "smile", 0, .43)
@shot("a33_candles", 32.82, "bday", "home")
def _(t, T): family(t, T, 1.45, t); push(t, T, (1.5, -5.8, 5.3), (1.4, -5.2, 5.2), (.8, 3.3, 4.0), 30); R["cam"].data.dof.aperture_fstop = 2.8
@shot("a34_out", 33.92, "bday", "home")
def _(t, T):
    tt = t + 1.1; family(t, T, 1.45, tt); X["puff0"][3].data.energy *= .4; X["hchair"][0].rotation_euler = (0, 0, rad(14 * sin((tt - 1.5) * 16) * math.exp(-(tt - 1.5) * 4)) if tt > 1.5 else 0)  # sneezed right out of the room: the chair rocks, empty
    push(t, T, (-1.6, -7.0, 4.4), (-1.65, -6.2, 4.3), (-1.7, 3.3, 3.7), 30, hit=[(.35, .1)]); R["cam"].data.dof.aperture_fstop = 2.8
def table(t, face, head=(0, 0, 0), pose=None, rot=0, g=None): [setattr(o, "hide_render", True) for o in X["flames"]]; X["cakelight"].data.energy = 0; return pp(t, 0, 3.4, rot, dict(dict(SIT, aL=(30, 10, 0), aR=(30, 10, 0), head=head), **(pose or {})), face, z=.86, g=g)
@shot("a35_nevermad", 35.34, "bday", "home")
def _(t, T): k = ez((t - .55) / .3); table(t, [(0, "neutral"), (.6, "smile")], (2, -30 * k, 0), g=[noway(t, .18, 1, 9, .26), {"head": (0, 0, 5 * bump(t, .62, .1, .4))}]); cu(t, T, 0, 3.4, .86, .72, d=4.3, lens=42, a=-4, push_=.3, dz=.35)
@shot("a36_looks", 36.38, "bday", "home")
def _(t, T): k = ez(t / .5); table(t, "smile", (2, -30 * k, 0), rot=-50 * k, g=[slump(t, .7, .3, .5), wave(t, 1.12, "R", None, 10, 96)]); push(t, T, (-6.9, -2.0, 4.5), (-6.5, -1.5, 4.5), (-2.3, 3.2, 3.8), 28); R["cam"].data.dof.aperture_fstop = 5.6  # over the empty chair
@shot("a37_bless", 37.94, "bday", "home")
def _(t, T): table(t, [(0, "smile"), (.4, "happy")], (0, -30, -6), rot=-50, g=[wave(t, .02, "R", None, 12, 84), talk(t, BEAT["a37"], 8)]); cu(t, T, 0, 3.4, .86, .72, d=3.9, lens=44, a=-52, push_=.3, dz=.3)
@shot("a38_everytime", 38.66, "gymday", "gymday")
def _(t, T): court(t, "smile", dict(aL=(8, 8, 0), aR=(8, 8, 0), head=(0, 44, 0)), rot=110, g=[wave(t, .04, "L", None, 11, 124), {"dz": .06 * abs(sin(t * 11))}]); at(use("ballp"), (-5.6 - .5 * t, -26.0 - .3 * t, .62), (0, -90 * t, 0)); push(t, T, (4.4, -17.2, 3.2), (3.6, -17.5, 3.2), (-4.7, -21.3, 3.0), 36)
@shot("a39_tochair", 39.40, "gymday", "gymday")
def _(t, T):
    x = CHAIR[0] + 1.45 + (9 * (.38 - t) if t < .38 else 1.0 * (1 - math.exp(-(t - .38) * 4))); at(use("ballp"), (x, CHAIR[1] + .1, .62 + .22 * abs(spring(t, .38, 14, 5))), (0, math.degrees(-x / .62), 0))  # the ball rolls in past the lens, bumps the chair...
    at(use("fchair"), CHAIR, (9 * spring(t, .38, 22, 5), 0, 70 + 5 * spring(t, .38, 18, 5))); push(t, T, (3.4, -17.0, 2.6), (2.4, -17.3, 2.5), (-4.2, -19.6, 2.0), 44, hit=[(.38, .04)])  # ...and the chair rocks: nobody in it
# ================================================================= THE PROMISE
@shot("a40_show", 40.10, "magic", "home")
def _(t, T):
    r = pp(t, -.4, -3.2, 6, dict(aR=(20, 14, 0), aL=(30, 40, 0), head=(-10, 0, -4)), [(0, "smile"), (.3, "grin")], "R", g=[({"aR": (165, 14, 0)}, go(t, .1, .22)), {"lean": (9 * bump(t, .0, .08, .1), 0, 0), "aR": (5 * sin(t * 10) * ez((t - .5) / .2), 0, 0)}, jump(t, 1.0, .4, .28, arms=0)]); capefx(r, t, 14 * bump(t, 1.02, .1, .4))  # a little bow, the wand sweeps up past the mark, he pumps it, hops on "show"; the cape swings after him
    push(t, T, (1.0, -9.8, 3.6), (.7, -9.0, 3.6), (-.9, -1.5, 3.5), 36, crash=[(.76, .07)]); R["cam"].data.dof.aperture_fstop = 4
@shot("a41_poster", 41.50, "gymprep", "gymday")
def _(t, T): pp(t, -22.6, -2.2, -14, dict(aL=(20, 20, 0), head=(-8, -10, -4)), "grin", "R", g=[({"aR": (0, 100, 0)}, go(t, .08, .16)), {"dz": .14 * abs(sin(t * 12)) * ez((t - .35) / .1), "aR": (6 * sin(t * 12), 0, 0)}, dtake(t, .62, 24)]); push(t, T, (-24.7, -13.4, 4.8), (-24.8, -12.2, 5.0), (-25.4, -.4, 5.6), 26, whip=-2.0); R["cam"].data.dof.aperture_fstop = 4
@shot("a42_seat", 42.66, "gymprep", "gymday")
def _(t, T): pp(t, -4.5, -5.3, 160, dict(aR=(20, 10, 0), head=(-4, -20, 0)), [(0, "smile"), (.5, "happy")], g=[({"aL": (74, 30, 0)}, go(t, .1, .18)), {"aL": (9 * (bump(t, .76, .05, .1) + bump(t, .96, .05, .1)), 0, 0)}, nod(t, .76, 2, 6, .2)]); push(t, T, (-2.2, 1.6, 4.6), (-2.5, .6, 4.3), (-3.5, -6.4, 2.9), 28); R["cam"].data.dof.aperture_fstop = 4
@shot("a43_name", 43.94, "gymprep", "gymday")
def _(t, T): X["namecard"].location.z = .9 * max(0, 1 - t / .16) ** 2 + .08 * abs(spring(t, .16, 18, 5)); push(t, T, (-1.5, -2.6, 3.6), (-1.9, -4.2, 3.3), (-2.3, -7.5, 2.9), 46, hit=[(.16, .04)], crash=[(.52, .07)])  # the card drops onto the chair back and rattles
def promise(t, fm="neutral", fp="worried", pm=None, ppose=None, gm=None, gp=None):  # Max and Pip face to face in front of the chair
    return mx(t, -1.5, -4.4, 236, pm or dict(head=(10, 0, 0)), fm, g=gm), pp(t, -5.0, -4.6, 124, ppose or dict(head=(-16, 0, 0)), fp, g=gp)
@shot("a44_promise", 44.94, "gymprep", "gymday")
def _(t, T): b = sum(bump(t, q, .05, .14) for q in BEAT["a44"]); promise(t, gp=[talk(t, BEAT["a44"], 8), ({"aL": (38, -16, 0), "aR": (38, -16, 0)}, go(t, .04, .14)), {"aL": (9 * b, 0, 0), "aR": (9 * b, 0, 0)}], gm=nod(t, .6, 1, 4, .3)); cu(t, T, -5.0, -4.6, 0, .72, d=4.0, lens=44, a=142, push_=.4, dz=.5); X["key"] = .6; sc.view_settings.exposure = -.3  # Pip looks up into the ceiling lights here: less key keeps his skin peach
@shot("a45_hesaid", 45.88, "gymprep", "gymday")
def _(t, T): promise(t, "worried", gm=[look(t, [(0, 0), (.14, -20), (.3, -20), (.42, 0)]), {"head": (5 * bump(t, .2, .06, .14), 0, 0)}]); cu(t, T, -1.5, -4.4, 0, .88, d=5.4, lens=42, a=212, push_=.3)
@shot("a46_once", 46.32, "gymprep", "gymday")
def _(t, T): promise(t, fp=[(0, "worried"), (.3, "sad")], ppose=dict(head=(-16, 0, 0)), gp=[({"aL": (128, 6, 0)}, go(t, .03, .14)), talk(t, BEAT["a46"], 7, "aL")]); cu(t, T, -5.0, -4.6, 0, .72, d=4.7, lens=44, a=136, push_=.3, dz=.4, tx=-.45); X["key"] = .6; sc.view_settings.exposure = -.3
@shot("a47_promised", 47.00, "gymprep", "gymday")
def _(t, T): promise(t, [(0, "determined"), (.34, "smile")], gm=[nod(t, .1, 1, 12, .26), ({"aR": (62, -26, 0)}, go(t, .08, .14, .3, .2))]); cu(t, T, -1.5, -4.4, 0, .88, d=4.5, lens=44, a=222, push_=.4, crash=[(.1, .06)])
# ================================================================= THE ONE TRICK: eyes open, and you land where you look
@shot("a48_trick", 47.64)
def _(t, T): mx(t, *GATE, 0, dict(aR=(20, 4, 0), head=(-4, 0, 4)), [(0, "smile"), (.3, "sly")], g=[({"aR": (152, 4, 0)}, go(t, .1, .2)), talk(t, BEAT["a48"], 5), {"lean": (6 * ez((t - .5) / .2), 0, 0)}]); cu(t, T, *GATE, d=6.2, lens=42, a=-10, push_=.4, tx=.5); facelit((GATE[0], GATE[1], 4.1), 150)
@shot("a49_knows", 48.60)
def _(t, T):
    ext("grandpal", -4.1, -3.4, 8, t, dict(aR=(150, 8, 0)), "smile", g=nod(t, .05, 3, 9, .24)); ext("dent", 2.4, -3.4, -8, t, dict(aL=(150, 8, 0)), "smile", g=nod(t, .17, 3, 9, .24)); ext("junie", -.9, -5.6, 0, t, dict(), "grin", g=dance(t, 0, 11) + [{"aL": (0, -20, 0), "aR": (0, -20, 0)}])  # they nod one after the other; the kid does the dance
    push(t, T, (-2.6, -16.6, 4.3), (-2.5, -15.8, 4.2), (-.9, -4, 3.7), 26, whip=1.8); R["cam"].data.dof.aperture_fstop = 4
@shot("a50_eyes", 49.38)
def _(t, T): r = mx(t, *GATE, 0, dict(head=(-12, 14, 0), aL=(60, 30, 0), aR=(60, 30, 0)), [(0, "neutral"), (.3, "awe"), (.85, "wide")], g=[{"head": (-6 * ez((t - .3) / .6), 0, 0), "lean": (-4 * ez((t - .3) / .6), 0, 0)}, tremble(t, ez((t - .7) / .3))]); sight(t, hp(r, (0, -.8, 5.2)), (0, 3.4, 15.4), ez((t - .3) / .8) * .42); cu(t, T, *GATE, d=4.2, lens=40, a=-14, push_=.3, tz=.25); facelit((GATE[0], GATE[1], 4.1), 150)
@shot("a51_land", 50.60)
def _(t, T):
    r = mx(t, *GATE, 0, dict(head=(-16, 14, 0), aL=(60, 30, 0), aR=(60, 30, 0)), [(0, "awe"), (.66, "happy")], g=[({"aR": (150, 10, 0)}, go(t, .66, .14)), jump(t, .7, .25, .24, arms=0)]); sight(t, hp(r, (0, -.8, 5.2)), (0, 3.4, 15.4), .42 + .7 * ez(t / .45)); puff(1, t, .6, (0, 3.6, 16.2), .8)
    push(t, T, (-4.4, -14.6, 2.6), (-4.0, -13.8, 2.8), (.2, 1.2, 8.8), 26, crash=[(.6, .05)]); R["cam"].data.dof.aperture_fstop = 5.6
KX, KY, LMP = 23.6, -15.4, (26, -15.8, 9.5)  # where a kid tries it on the far pavement; the lamp top he is looking at
@shot("a52_nobody", 51.76)
def _(t, T):
    ext("kid2", KX, KY, 196, t, dict(aL=(50, 30, 0), aR=(50, 30, 0), head=(-16, -28, 0), lean=(-4, 0, 0)), "wide", live=False, g=tremble(t, .5 + t)); ext("grandpal", 27.9 - .8 * t, -16.6, -90, t, walk(t, 1.6, 20, 16, 3), "smile", live=False); sight(t, INST["kid2"][0].matrix_basis @ (chain(SRC["kid2"].head) @ V((0, -.75, 4.75))), LMP, 1)
    push(t, T, (24.4, -5.6, 3.2), (24.5, -6.3, 3.3), (24.7, -15.6, 5.9), 28); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a53_slam", 52.64)
def _(t, T): sn("kid2", KX, KY, 196, t, .5, dict(aL=(50, 30, 0), aR=(50, 30, 0), head=(-10, -20, 0)), "wide", 0, f1="wide", ex=True); cu(t, T, KX, KY, 0, .85, d=4.6, lens=42, a=186, push_=.4, crash=[(.36, .08)], hit=[(.5, .1)])
@shot("a54_try", 53.78)
def _(t, T): mx(t, *GATE, 0, dict(head=(-2, 0, -5), lean=(4, 0, 0)), "sly", g=[point(t, .03, "R", 88, -8), talk(t, BEAT["a54"], 5, "aR")]); cu(t, T, *GATE, d=6.3, lens=40, a=10, push_=.3, dz=.4, tx=.5, crash=[(0, .08)]); facelit((GATE[0], GATE[1], 4.1), 150)
@shot("a55_cant", 54.20)
def _(t, T):
    ext("kid2", TRX + .2, TRY - .6, 190, t, dict(SIT, aL=(60, 40, 0), aR=(60, 40, 0), head=(10, 0, 0)), "worried", z=8.7, g=[{"lL": (16 * sin(t * 13), 0, 0), "lR": (-16 * sin(t * 13), 0, 0)}, noway(t, .1, 2, 12, .2)]); sight(t, (TRX, TRY, 30), LMP, 1); puff(1, t + .4, 0, (TRX, TRY - .4, 12.2), .9, col=power("kid2"))  # he lands in the tree next to the lamp
    push(t, T, (22.1, -4.6, 3.6), (22.3, -5.4, 3.8), (23.6, -16.2, 9.7), 36, hit=[(0, .1)]); R["cam"].data.dof.aperture_fstop = 4
@shot("a56_teacher", 54.78)
def _(t, T): mx(t, *GATE, 0, dict(head=(-6, 0, 7)), [(0, "neutral+u"), (.5, "sly")], g=[hips(t, .0), ({"aR": (150, 6, 0)}, go(t, .5, .14)), {"head": (0, 0, -7 * ez((t - .5) / .1))}]); cu(t, T, *GATE, d=4.7, lens=44, a=-12, push_=.4); facelit((GATE[0], GATE[1], 4.1), 150)
@shot("a57_never", 55.70)
def _(t, T): sn("max", *GATE, 0, t, .5, dict(aL=(10, 8, 0)), "determined"); cu(t, T, *GATE, d=5.6, lens=38, a=8, push_=.5, hit=[(.5, .1)]); facelit((GATE[0], GATE[1], 4.1), 150)
@shot("a58_ever", 56.62, "field")
def _(t, T):
    k = ez((t - .2) / .5); gary(t, -78, 6 + 34 * k, (0, 0, 0), flick=.6); arrive("max", *SPOT, 52, t, 0, dict(head=(-8, 10 * k, 0)), [(0, "determined"), (.5, "smile")], land=.8, g=point(t, .5, "R", 80, 10, .25)); twocam(t, T, 4.2, 34, 12.0)
@shot("a59_gary", 57.54, "field")
def _(t, T): gary(t, -16, 8, (0, 22 - 10 * ez(t / .4), 0), flick=.22); h = G.eyes(); push(t, T, (h.x - .5, h.y - 4.8, h.z - .1), (h.x - .5, h.y - 4.4, h.z - .1), (h.x, h.y + .3, h.z - .35), 44, crash=[(0, .1)])
# ---------------- Monday to Thursday: staring contests. Close-ups of Max sit south of him (a ~ 30) so Gary's head never crosses his face.
@shot("a60_mon", 57.98, "field")
def _(t, T): two(t, "wide", dict(head=(-6, 0, 0), aL=(30, 20, 0), aR=(30, 20, 0)), 40, live=True, g=[tremble(t, .6), {"lean": (6 * ez(t / .5), 0, 0)}], flick=.8); board("1", "MON", t); push(t, T, (-.8, -13.4, 7.6), (-.8, -12.6, 7.5), (-.7, 3, 5.7), 32); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a61_two", 59.42, "field")
def _(t, T): two(t, [(0, "wide"), (.56, "neutral+blink"), (.87, "worried")], dict(head=(-6, 0, 0)), 40, rot=54, g=[tremble(t, 1 - ez((t - .5) / .1)), recoil(t, .62, .8)]); cu(t, T, *SPOT, d=4.1, lens=42, a=32, push_=.3, crash=[(.56, .07)])  # he blinks, and jumps: oh no
@shot("a62_spat1", 60.46, "field")
def _(t, T): two(t, [(0, "worried"), (.42, "strain"), (.73, "sad")], dict(head=(-6, 0, 0)), 38, ts=.25, g=slump(t, .7, .14)); twocam(t, T, 4.2, 32, 13.0, hit=[(.42, .09)])
@shot("a63_tue", 61.30, "field")
def _(t, T):
    r = two(t, [(0, "wide"), (1.15, "strain")], dict(head=(-6, 0, 0), aL=(30, 22, 0), aR=(30, 22, 0)), 12, rot=54, g=[tremble(t, .5 + .9 * t), {"lean": (7 * t / T, 0, 0), "aL": (16 * t, 0, 0), "aR": (16 * t, 0, 0)}, breathe(t, 1, 9)]); stick("sweat", r, (0, 0, -.5 * (t % .6)))  # five whole seconds: the shake builds, the fists creep up, the sweat runs
    cu(t, T, *SPOT, d=4.6, lens=42, a=34, push_=.5, shake=.008 + .02 * t)
@shot("a64_spit2", 62.62, "field")
def _(t, T): two(t, [(0, "strain"), (.3, "sad")], dict(head=(-6, 0, 0)), 40, ts=.02, rot=54); cu(t, T, *SPOT, d=3.9, lens=44, a=30, push_=.2, shake=.015, hit=[(.19, .08)])
@shot("a65_wed", 63.04, "field")
def _(t, T):
    r = two(t, "tape", dict(head=(-8, 0, 3)), 12, (0, 0, 7 * ez((t - .8) / .2)), rot=54, g=[({"aL": (160, 6, 0)}, go(t, .1, .18)), {"aL": (0, 9 * sin(t * 14) * ez((t - .3) / .1) * (1 - ez((t - .9) / .1)), 0)}, ({"aR": (-8, 30, 0)}, go(t, .9, .14)), nod(t, 1.0, 2, 7, .26)]); hold("tape", r, "L", 1.75)  # he whips the roll up, waggles it, plants a fist on his hip and nods; Gary tips his head
    cu(t, T, *SPOT, d=5.2, lens=42, a=32, push_=.5, tx=-.35, tz=.15, crash=[(.6, .08)])
@shot("a66_blew", 64.66, "field")
def _(t, T):
    ts = .3; gary(t, -78, 12, (-10 * bump(t, ts, .05, .3), 0, 0), ears=bump(t, ts, .05, .4)); k = max(0, t - ts); r = sn("max", *SPOT, 54, t, ts, dict(head=(-8, 0, 0)), "tape", 0, f1="tape") or (arrive("max", *SPOT, 54, t, ts + .28, dict(head=(-4, 0, 0), aL=(30, 30, 0), aR=(30, 30, 0)), "awe+nb", 1, g=shrug(t, ts + .62, .3)) if t > ts + .28 else None)
    if k > 0:  # the tape and both eyebrows fly off
        o = V((SPOT[0] + .35, SPOT[1] - .25, 4.25)); [at(use(f"strip{i}"), o + V(((i * 2 - 1) * (.3 + 2.6 * k), -1.8 * k, .5 + 3.2 * k - 4.4 * k * k)), (300 * k, 200 * k * (i * 2 - 1), 90 * k)) for i in range(2)]
        [at(use(f"brow{i}"), o + V(((i * 2 - 1) * (.25 + .9 * min(k, .5)) + .9 * k + .16 * sin(k * 9 + i), -.5 * k, max(.12, .1 + 2.6 * min(k, .3) - 1.7 * max(0, k - .3)))), (0, 30 * sin(k * 8 + i * 2), 0)) for i in range(2)]
    cu(t, T, *SPOT, d=5.6, lens=40, a=30, push_=.4, hit=[(ts, .1)])
@shot("a67_brows", 65.90, "field")
def _(t, T):
    gary(t, -30, 8, (0, 30 - 8 * ez(t / .7), 0), chew=0, flick=.5); bpy.context.view_layer.update(); e = use("brow0"); e.matrix_world = G.head.matrix_world @ Matrix.Translation(BROW) @ Euler((0, rad(9 + 8 * sin(t * 13) * ez((t - .25) / .1)), 0)).to_matrix().to_4x4() @ Matrix.Scale(1.45, 4)  # one eyebrow lands under Gary's nose: a moustache
    h = G.eyes(); push(t, T, (h.x - .8, h.y - 4.6, h.z - .2), (h.x - .7, h.y - 4.0, h.z - .2), (h.x, h.y + .2, h.z - .35), 44, crash=[(.3, .1)])
@shot("a68_thu", 66.82, "field")
def _(t, T):
    gary(t, -24, 4, (-6 + 5 * bump(t, .5, .1, .2), 10, 4), smile=1, ears=go(t, .1, .2)); board("37" if t < .14 else "112" if t < .3 else "200", "THU", t, 1 + .3 * max(bump(t, .14, .03, .1), bump(t, .3, .03, .14))); R["cam"].data.dof.aperture_fstop = 5.6  # the score ticks up to 200 with a pop; Gary's ears go up
    push(t, T, (1.2, -10.4, 5.0), (1.0, -9.6, 5.2), (-.4, 5, 6.9), 30)
@shot("a69_200", 67.82, "field")
def _(t, T): board("200", "THU"); r = mx(t, -3.0, 3.0, 20, dict(head=(-10, 26, 0)), "sad+nb", g=slump(t, .6, .25)); splat(r, 2); push(t, T, (-2.2, -6.4, 5.2), (-2.1, -5.2, 5.3), (-2.0, 6.8, 7.3), 30, crash=[(.22, .06)]); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a70_zero", 69.02, "field")
def _(t, T): two(t, "sad+nb", dict(head=(4, -30, 0)), 12, n=4, rot=40, g=[noway(t, .1, 1.5, 8, .3), slump(t, .46, .2, .8)]); cu(t, T, *SPOT, d=4.6, lens=42, a=26, push_=.3)
@shot("a71_hold", 69.92, "field")
def _(t, T): r = two(t, "wide+nb", dict(head=(-6, 0, 0), aL=(34, 24, 0), aR=(34, 24, 0)), 40, n=4, rot=54, g=[tremble(t, .7), breathe(t, 1.2, 8), {"aL": (14 * ez(t / .6), 0, 0), "aR": (14 * ez(t / .6), 0, 0)}]); stick("sweat", r, (0, 0, -.5 * (t % .6))); cu(t, T, *SPOT, d=3.7, lens=42, a=32, push_=.4, shake=.008 + .014 * t)
@shot("a72_minute", 70.98, "field")
def _(t, T):
    q = t / .085; k = min(1, (int(q) + ov((q % 1) / .5)) / 6); r = two(t, [(0, "wide+nb"), (.55, "awe+nb")], dict(head=(-6, 0, 0), aL=(128, 34, 0), aR=(20, 12, 0)), 12, n=4, rot=54, g=[jump(t, .6, .3, .26, arms=0), ({"aR": (150, 14, 0)}, go(t, .58, .14))]); h = r.hand("L"); at(use("watch"), (h.x + .1, h.y - .3, h.z + .5), (0, 0, 30), .62); X["whand"].rotation_euler = (0, rad(46 * (1 - k)), 0)  # the hand ticks round to the minute. A fist goes up and he hops
    cu(t, T, *SPOT, d=6.6, lens=40, a=30, push_=.4, tx=-1.1, tz=.5, crash=[(.52, .06)])
@shot("a73_proud", 71.90, "field")
def _(t, T): k = ez(t / .5); gary(t, -20, 6, (-4 * k + 6 * (bump(t, .5, .1, .14) + bump(t, .78, .1, .14)), 20 - 8 * ez(t / .9), 7 * k), smile=1, ears=go(t, .15, .2), chew=.3); h = G.eyes(); push(t, T, (h.x - .6, h.y - 5.4, h.z - .3), (h.x - .5, h.y - 4.7, h.z - .2), (h.x, h.y + .3, h.z - .5), 44)
@shot("a74_spat3", 73.00, "field")
def _(t, T): two(t, [(0, "awe+nb"), (.37, "strain+nb"), (.68, "neutral+nb")], dict(head=(-6, 0, 0)), 38, ts=.2, n=3, rot=58, g=hips(t, .66)); cu(t, T, *SPOT, d=5.0, lens=40, a=28, push_=.3, tx=.3, hit=[(.37, .08)])
# ================================================================= FRIDAY NIGHT
@shot("a75_friday", 73.88, "gym", "gym")
def _(t, T): crowd(t); folks(t); seated(t, dict(head=(-4, 20 * sin(t * 2.4), 0)), "happy", g=[seatbounce(t, 8, .08), wave(t, .9, "R", None, 12, 150)]); push(t, T, (-13, 5.5, 11.5), (-10, 4.0, 9.0), (1.5, -16, 2.6), 24, tg2=(0, -14, 2.8)); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a76_seat", 75.38, "gym", "gym")
def _(t, T):
    crowd(t, rows=4); r = seated(t, dict(aL=(30, 8, 0), head=(-4, 0, 4)), "happy", g=[({"aR": (128, 12, 0)}, go(t, .08, .18)), seatbounce(t, 9, .05)]); h = r.hand("R"); at(use("card"), (h.x - .1, h.y + .12, h.z + .5), (0, 0, 180 + 8 * sin(t * 6)), .9)
    cu(t, T, *MAXSEAT, MZ, d=6.3, lens=38, a=186, push_=-.4, tx=1.05, h=4.5)
@shot("a77_first", 76.36, "gym", "gym")
def _(t, T): crowd(t, rows=3); seated(t, dict(head=(-4, 0, 5), aL=(70, 30, 0), aR=(70, 30, 0)), "grin", g=[{"aL": (12 * sin(t * 15), 0, 0), "aR": (12 * sin(t * 15 + 1), 0, 0)}, seatbounce(t, 10, .07)]); cu(t, T, *MAXSEAT, MZ, d=3.9, lens=42, a=168, push_=.3, crash=[(.48, .07)])
STAGE_EXP = -.5  # whoever stands on the stage faces the house lights: half a stop down (and softer front spots) keeps skin peach instead of burning to pale yellow
FANS = dict(b0="cheer", a89="cheer")  # how the heads in the foreground move, by shot name (default: quiet)
NOFANS = ("a82", "a83", "a84", "a86", "a96", "b00", "b04", "b09")  # shots whose caption sits low (see Y in assemble_sneeze.py): no heads under it
def fg(t):
    n = X["name"]; m = FANS.get(n[:3], FANS.get(n[:2], "quiet"))
    if n[:3] not in NOFANS: X["post"].append(lambda: fans(t, m))
def stage(t, face="neutral", pose=None, x=P1[0], y=P1[1], rot=0, wand="L", lid=0, **k): X["lid"].rotation_euler = (rad(-lid), 0, 0); sc.view_settings.exposure = STAGE_EXP; fg(t); return pp(t, x, y, rot, pose, face, wand, z=SZ, **k)
@shot("a78_saw", 77.12, "gym", "gym")
def _(t, T): stage(t, [(0, "neutral+l"), (.22, "neutral"), (.4, "awe")], dict(head=(10, 0, 0), aL=(30, 10, 0)), -1.5, 4.5, g=[look(t, [(0, 24), (.16, 24), (.3, -16)]), dtake(t, .36, -6), jump(t, .56, .2, .2, arms=0)]); push(t, T, (-2.2, -6.6, 4.5), (-2.1, -5.6, 4.6), (-1.5, 4.5, 5.6), 50)
@shot("a79_smiled", 78.08, "gym", "gym")
def _(t, T): stage(t, "happy", dict(head=(8, -8, 4), aL=(40, 20, 0), aR=(40, 20, 0)), -1.5, 4.5, g=[wave(t, .16, "R", None, 12, 130), {"dz": .08 * abs(sin(t * 10)), "head": (0, 0, 5 * bump(t, .64, .08, .3))}]); cu(t, T, -1.5, 4.5, SZ, .72, d=3.9, lens=42, a=-6, push_=.4, dz=-.3, crash=[(.64, .08)])
@shot("a80_wand", 79.12, "gym", "gym")
def _(t, T):
    k = max(0, t - .12); r = stage(t, [(0, "happy"), (.45, "awe"), (.78, "worried")], [(0, dict(aL=(40, 20, 0), aR=(40, 20, 0), head=(8, -8, 0))), (.5, dict(aL=(30, 30, 0), aR=(20, 10, 0), head=(8, -8, 0))), (.8, dict(aL=(50, 20, 0), aR=(20, 10, 0), head=(16, 18, 0), lean=(8, 0, 0)))], -1.5, 4.5, wand=None if k > 0 else "L", g=[{"aL": (0, 22 * sin(t * 30) * bump(t, .16, .06, .3), 0), "aR": (40 * bump(t, .18, .06, .3), 0, 0)}]); emote("!", r, t, .22, .5, .7)  # he grabs at the air after it
    if k > 0: z = max(0, 2.3 - 9 * k * k) if k < .5 else .5 * abs(sin((k - .5) * 9)) * math.exp(-(k - .5) * 5); at(use("wand"), (-.2 + .9 * min(k, .9), 4.0 - .4 * k, SZ + .07 + z), (0, 90, 30 + 500 * min(k, .8)))  # it slips, bounces, rolls
    push(t, T, (-.2, -5.6, 3.9), (-.4, -4.8, 4.0), (-1.0, 4.4, 4.4), 34, hit=[(.62, .05)]); R["cam"].data.dof.aperture_fstop = 2.8
@shot("a81_big", 80.14, "gym", "gym")
def _(t, T):
    k = ov((t - .2) / .35); crowd(t, rows=1); folks(t); seated(t, None, "happy", g=clap(t, .3, None, 22, 60)); stage(t, [(0, "smile"), (.3, "grin")], dict(aL=(30 + 60 * k, 60 * k, 0), aR=(30 + 110 * k, 30, 0), head=(-4, 10, 0)), wand="R", g=[{"lean": (9 * bump(t, .08, .08, .12), 0, 0)}])
    push(t, T, (1.2, -14.5, 6.6), (1.6, -13.0, 6.4), (3.0, 5, 7.0), 30); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a82_box", 81.32, "gym", "gym")
def _(t, T): k = ov(t / .4, 1.2); stage(t, "grin", dict(aL=(96, 30, 0), head=(4, 26, 0)), 1.5, 5.6, 24, None, lid=104 * k, g=[({"aR": (70, 40, 0)}, go(t, .2, .16)), dtake(t, .5, -30)]); push(t, T, (5.6, -3.6, 9.0), (5.3, -2.8, 8.7), (3.1, 5.4, 4.7), 30, crash=[(.38, .08)]); R["cam"].data.dof.aperture_fstop = 4
def taps(t, times): return max([0] + [max(0, 1 - abs(t - q) / .09) for q in times])
@shot("a83_taps", 82.20, "gym", "gym")
def _(t, T): k = taps(t, (.2, .5, .8)); u = taps(t + .1, (.2, .5, .8)); stage(t, "determined", dict(aL=(98 + 12 * u - 16 * k, 26, 0), head=(8 + 5 * k, 12, 0), lean=(4, 0, 0)), rot=30); X["lid"].location.z = 2.32 - .03 * k; [sparkle(t, q, (PBX - 1.2, PBY - .7, SZ + 2.6), .3) for q in (.2, .5, .8)]; push(t, T, (3.0, -4.4, 5.3), (3.1, -3.6, 5.3), (3.3, 5.3, 4.9), 36, hit=[(.2, .03), (.5, .03), (.8, .03)])  # the wand lifts before each tap; stars on each one
@shot("a84_opened", 83.32, "gym", "gym")
def _(t, T): k = ez(t / .3); stage(t, [(0, "smile"), (.45, "neutral+d")], dict(aL=(60 + 30 * k, 30, 0), head=(8 + 8 * k, 16, 0), lean=(4 + 6 * k, 0, 0)), rot=40, wand="R", lid=100 * ov(t / .3, 1.4), g=[{"head": (8 * bump(t, .45, .06, .3), 0, 0), "lean": (5 * ez((t - .45) / .1), 0, 0)}]); push(t, T, (5.6, -3.6, 4.4), (5.4, -3.0, 4.5), (3.6, 5.4, 5.1), 36)
def peek(t, face, lid=100, **k): return stage(t, face, dict(aL=(100, 30, 0), aR=(92, 20, 0), head=(14, 0, 0), lean=(14, 0, 0)), 1.9, 5.4, 90, "R", lid, **k)
@shot("a85_nothing", 83.96, "gym", "gym")
def _(t, T): peek(t, "worried+d", g=[{"lean": (6 * bump(t, .1, .08, .2), 0, 0), "head": (0, 0, 4 * spring(t, .12, 20, 8))}]); push(t, T, (9.4, 4.4, 6.0), (9.1, 4.4, 5.95), (3.4, 5.4, 5.45), 40); R["cam"].data.dof.aperture_fstop = 4
@shot("a86_again", 84.36, "gym", "gym")
def _(t, T):
    k = taps(t, (.22, .36, .5)); o = ez((t - .64) / .16); r = stage(t, "worried", dict(aL=(98 - 14 * k, 26, 0), head=(8 + 5 * k, 12, 0), lean=(4, 0, 0)), rot=30, lid=100 * (1 - ez(t / .12)) + 100 * o, g=tremble(t, .8, 30)); stick("sweat", r, (0, 0, -.4 * (t % .4)))
    push(t, T, (3.3, -2.6, 5.5), (3.3, -2.0, 5.5), (3.3, 5.3, 5.0), 40, hit=[(.22, .03), (.36, .03), (.5, .03)])
@shot("a87_nothing2", 85.20, "gym", "gym")
def _(t, T): peek(t, "sad+d", g=slump(t, .08, .2)); push(t, T, (8.2, 4.5, 5.9), (7.8, 4.5, 5.9), (3.0, 5.4, 5.75), 46); R["cam"].data.dof.aperture_fstop = 2.8
@shot("a88_quiet", 85.64, "gym", "gym")
def _(t, T): crowd(t, "quiet"); folks(t, "quiet"); seated(t, dict(head=(-4, 0, 0)), "worried", g=look(t, [(.2, 0), (.5, 24), (.8, 24), (1.05, -20)])); push(t, T, (3.4, 3.4, 8.2), (2.9, 2.2, 7.6), (-1.2, -15, 2.6), 28); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a89_laughed", 86.88, "gym", "gym")
def _(t, T): crowd(t, "quiet", laugh=True, rows=4); folks(t, "quiet"); cu(t, T, *LAUGH, 1.6 - 1.5 * .85, .85, d=5.0, lens=42, a=188, push_=.6, crash=[(0, .06)])
@shot("a90_looked", 87.64, "gym", "gym")
def _(t, T): stage(t, [(0, "sad"), (.3, "sad+tear")], dict(aL=(10, 8, 0)), g=[{"head": (10, -22 * ez(t / .35), 1.5 * sin(t * 26)), "sq": 1 - .04 * ez(t / .3)}]); cu(t, T, *P1, SZ, .72, d=4.0, lens=44, a=-14, push_=.3, dz=-.4)
@shot("a91_feltit", 88.32, "gym", "gym")
def _(t, T): crowd(t, "quiet", rows=3); seated(t, dict(head=(-6, 0, 0)), [(0, "worried"), (.78, "tickle")], g=[{"lean": (6 * (1 - ez((t - .7) / .1)), 0, 0)}, recoil(t, .78, .7, .6), tremble(t, ez((t - .85) / .1))]); cu(t, T, *MAXSEAT, MZ, d=4.5, lens=42, a=174, push_=.5, crash=[(.78, .1)], hit=[(.78, .04)])  # leaning in for Pip; then the tickle jolts him upright
@shot("a92_tickle", 89.62, "gym", "gym")
def _(t, T): crowd(t, "quiet", rows=2); seated(t, dict(head=(-8 - 14 * ez(t / .5), 0, 0), lean=(-4, 0, 0)), "tickle", live=False, g=[tremble(t, 1.1), {"chest": .5 * (bump(t, .08, .08, .1) + bump(t, .3, .08, .1)) + .5 * ez(t / .5), "aL": (20 * ez(t / .5), 14 * ez(t / .5), 0), "aR": (20 * ez(t / .5), 14 * ez(t / .5), 0)}]); cu(t, T, *MAXSEAT, MZ, d=2.9, lens=44, a=188, push_=.3, h=4.6, shake=.02)
@shot("a93_ifclosed", 90.16, "gym", "gymif")
def _(t, T):
    crowd(t, "quiet", rows=3); folks(t, "quiet", lk=ez((t - .9) / .25)); sn("max", *MAXSEAT, 180, t, .78, dict(MSIT, aL=(46, 8, 0), aR=(46, 8, 0)), "tickle", 0, MZ, 1.1)  # (what would happen:) he goes; Mom and Dad turn to the chair and sag
    push(t, T, (-.9, -1.2, 4.7), (-1.2, -1.9, 4.5), (-2.3, -7, 3.7), 34, hit=[(.78, .1)])
@shot("a94_onemore", 91.72, "gym", "gymif")
def _(t, T):
    a = rad(-72 * ez((t - .45) / .2) + 9 * spring(t, .65, 18, 6)); P = V((0, 0, 2.3)); X["namecard"].rotation_euler = (a, 0, 0); X["namecard"].location = V((MAXSEAT[0], MAXSEAT[1] - .51, 0)) + P - Euler((a, 0, 0)).to_matrix() @ P  # (what would happen:) his name card tips over onto the empty seat
    crowd(t, "quiet", rows=4); folks(t, "quiet", lk=1); push(t, T, (-3.4, -1.6, 4.0), (-3.0, -3.2, 3.6), (-2.3, -7.5, 2.9), 40, roll=-2.5, hit=[(.65, .03)])
@shot("a95_looked", 92.86, "gym", "gym")
def _(t, T):
    crowd(t, "quiet", rows=4); folks(t, "quiet"); r = seated(t, dict(head=(-6, -20 * ez(t / .4), 0), lean=(-3, 0, 0)), [(0, "tickle"), (.35, "determined")], live=False, g=[tremble(t, .6), {"lean": (8 * ez((t - .3) / .4), 0, 0), "aL": (18 * ez((t - .3) / .3), 8, 0), "aR": (18 * ez((t - .3) / .3), 8, 0)}, nod(t, .84, 1, 7, .3)]); X["lid"].rotation_euler = (0, 0, 0)
    push(t, T, (7.6, 9.6, 6.6), (7.2, 9.0, 6.4), (-.6, -3.6, 3.6), 50, crash=[(.86, .08)]); R["cam"].data.dof.aperture_fstop = 5.6  # over the box at Max: no sight line here, it would run straight at the lens and across his face
shot("a00_hook", 94.22, "gym", "gym")(hook)
@shot("a96_burning", 95.30, "gym", "gym")
def _(t, T): crowd(t, "quiet", rows=2); seated(t, dict(head=(-5, 0, 0), lean=(-3, 0, 0), aL=(58, 16, 0), aR=(58, 16, 0)), "wide+tear", live=False, g=[tremble(t, 1.4, 40), breathe(t, 1.5, 16)]); X["key"] = 1.6; cu(t, T, *MAXSEAT, MZ, d=2.5, lens=46, a=180, push_=.25, h=4.66, shake=.025)
@shot("a97_achoo", 95.82, "gym", "gym")
def _(t, T):
    crowd(t, "gasp", rows=3, on=.24); folks(t, "gasp", on=.24); sn("max", *MAXSEAT, 180, t, .2, dict(MSIT, aL=(52, 12, 0), aR=(52, 12, 0), head=(-5, 0, 0)), "wide", 0, MZ, 1.5, "achoo2", "wide"); X["key"] = 1.6
    cu(t, T, *MAXSEAT, MZ, d=5.2, lens=36, a=188, push_=-.6, shake=.015, hit=[(.2, .16)], crash=[(.2, -.1)])
# ================================================================= INSIDE THE BOX
def inbox(t, face, lit=0, g=None):
    r = mx(t, -.6, .3, 6, dict(lL=(-88, 4, 0), lR=(-88, 4, 0), aL=(26, -26, 0), aR=(26, -26, 0), head=(4, 0, -8), lean=(4, 0, 4)), face, z=-1.72, g=g)  # kneeling: the legs are folded away behind him; X["slit"].hide_render = not lit; X["slitlight"].data.energy = 260 * lit; return r
@shot("a98_dark", 96.48, "box", "box")
def _(t, T): inbox(t, [(0, "wide"), (.3, "neutral+l"), (.5, "neutral+r"), (.68, "awe")], g=[recoil(t, .04, .8, .5), look(t, [(.25, 0), (.36, 20), (.5, 20), (.6, -20), (.72, -20), (.84, 0)])]); X["key"] = 1.5; X["rimk"] = .7; cu(t, T, -.6, .3, -1.72, .88, d=4.3, lens=36, a=4, push_=.4, h=4.3, hit=[(.04, .06)])  # he lands with a bump, looks left, looks right
@shot("a99_rabbit", 97.36, "box", "box")
def _(t, T):
    k = ez(t / .3); inbox(t, [(0, "awe"), (.3, "neutral+r"), (.7, "worried")], k, g=[nod(t, .12, 2, 6, .2), dtake(t, .52, -18)]); e = at(use("rabbit"), (.85, 1.3, 1.75 + .09 * abs(sin(t * 9)) * ez((t - .4) / .1)), (0, 0, -24 - 20 * ez((t - .6) / .2)), 1.0); [setattr(q, "rotation_euler", (rad(-8 + 10 * sin(t * 13 + sx)), rad(sx * 8), 0)) for q, sx in X["rear"]]; at(use("carrots"), (1.75, 1.2, 1.77), (0, 0, 30))  # sniff, sniff, and the head snaps round. The rabbit hops and turns to him
    X["key"] = 1.0 + 1.6 * k; X["rimk"] = 1.6; push(t, T, (.2, -4.5, 2.2), (.12, -4.1, 2.15), (.05, .5, 2.0), 32)
@shot("b00_lid", 98.32, "lid", "lid")
def _(t, T):
    k = ez((t - .12) / .42); X["lid2"].rotation_euler = (rad(-112 * k), 0, 0); act("pip", 0, -2.3, 180, t, dict(lean=(52, 0, 0), head=(32, 0, 0), aL=(84, 14, 0), aR=(84, 14, 0)), [(0, "awe"), (.75, "happy")], z=1.6, g=[look(t, [(.3, 0), (.45, 14), (.6, -12), (.75, 0)]), {"head": (0, 0, 3 * sin(t * 5)), "dz": .1 * abs(sin((t - .78) * 11)) * ez((t - .78) / .08)}])
    cam(t, [(0, (0, .2, .5), (0, -.42, 4.1), 24), (T, (0, .1, 1.0), (0, -.5, 4.1), 24)], shake=.01); X["key"] = 1.3 * k; R["cam"].data.dof.aperture_fstop = 5.6; sc.view_settings.exposure = -2.2 * (1 - k)
# ================================================================= THE BEST TRICK ANYBODY HAD EVER SEEN
@shot("b01_crazy", 99.70, "gym", "gym")
def _(t, T): crowd(t, "cheer"); folks(t, "cheer"); confetti(t, 0, -14, 15, 22, 14); push(t, T, (-3, 3.6, 8.6), (-2, 2.2, 7.8), (0, -15, 3.4), 26, shake=.02, whip=2.0, crash=[(0, -.06)]); R["cam"].data.dof.aperture_fstop = 5.6
def duo(t, fm="happy", fp="happy", pm=None, ppose=None, mrot=-12, prot=12, gm=None, gp=None):  # Max and Pip side by side at the front of the stage, the open box behind them
    X["lid"].rotation_euler = (rad(-104), 0, 0); sc.view_settings.exposure = STAGE_EXP; fg(t); at(use("rabbit"), (PBX - .5, PBY - .9, SZ + 2.32), (0, 0, -20)); return mx(t, 3.3, 3.0, mrot, pm, fm, z=SZ, g=gm), pp(t, -.2, 3.0, prot, ppose, fp, z=SZ, g=gp)
@shot("b02_best", 101.00, "gym", "gym")
def _(t, T):
    k = ov(t / .3); j = ez((t - .8) / .45); X["lid"].rotation_euler = (rad(-104), 0, 0); sc.view_settings.exposure = STAGE_EXP; confetti(t, 2, 7.0, 14, 9, 3); x, y = PBX + (3.3 - PBX) * j, PBY + (3.0 - PBY) * j; z = SZ + .42 * (1 - j) - 1.6 * (1 - k) + 2.6 * sin(math.pi * j)  # he pops up out of the box, then jumps down beside Pip
    mx(t, x, y, -12, dict(aL=(160, 18, 0), aR=(160, 18, 0), head=(-8, 0, 0), lL=(20 * sin(math.pi * j), 8, 0), lR=(-16 * sin(math.pi * j), 8, 0)), "happy", z=z, live=False, g=[{"sq": 1 + .09 * sin(math.pi * j)}, crouch(math.exp(-(t - 1.25) * 11) * max(0, cos((t - 1.25) * 12)) if t > 1.25 else 0)]); pp(t, -.2, 3.0, 20, dict(head=(-8, 20, 0)), "happy", z=SZ, live=False, g=dance(t, 0, 12)); dust(t, 1.25, (3.3, 2.8, SZ + .2), .5)  # he stretches in the air and lands in a squash; Pip does the dance
    at(use("rabbit"), (PBX - .5, PBY - .9, SZ + 2.32), (0, 0, -20)); push(t, T, (1.8, -8.6, 5.4), (1.9, -7.6, 5.5), (1.9, 4.4, 6.0), 32, hit=[(1.25, .07)]); R["cam"].data.dof.aperture_fstop = 4
def hug(t, fm="smile", fp="happy+tear", k=1.0, gm=None, gp=None):
    """Pip grabs Max (a marked hug: they touch). Max still faces the house; Pip tucks in sideways against his chest with his face turned out to us, near arm across Max's tummy; Max's arms fold round him"""
    X["lid"].rotation_euler = (rad(-104), 0, 0); sc.view_settings.exposure = STAGE_EXP; at(use("rabbit"), (PBX - .5, PBY - .9, SZ + 2.32), (0, 0, -20))
    m = mx(t, 3.3, 3.0, -8 * k, dict(lean=(5 * k, 0, 0), head=(12 * k, -22 * k, 6 * k), aR=(8 + 44 * k, 8 + 8 * k, 0), aL=(8 + 52 * k, 8 - 46 * k, 0)), fm, z=SZ, live=False, g=gm)
    p = pp(t, -.2 + 2.05 * k, 3.0 - .9 * k, 75 * k, dict(lean=(9 * k, 0, 0), head=(-2, -58 * k, 5 * k), aL=(74 * k, 6, 0), aR=(76 * k, 4, 0)), fp, z=SZ, live=False, g=gp); return m, p
@shot("b03_grab", 102.52, "gym", "gym")
def _(t, T): k = ez(t / .34); hug(t, [(0, "happy"), (.3, "smile")], [(0, "happy"), (.3, "happy+tear")], k, gm=[{"lean": (-6 * bump(t, .3, .05, .22), 0, 0), "head": (-4 * bump(t, .3, .05, .22), 0, 0)}]); push(t, T, (2.2, -6.2, 5.3), (2.3, -5.5, 5.4), (2.35, 3.0, 5.7), 34, hit=[(.3, .05)], crash=[(.3, .05)])  # Pip thumps into him: Max rocks back
@shot("b04_bless", 103.14, "gym", "gym")
def _(t, T): b = sum(bump(t, q, .05, .14) for q in BEAT["b04"]); hug(t, gp=[{"head": (5 * b, 0, 0), "aL": (4 * b, 0, 0), "aR": (4 * b, 0, 0)}], gm=breathe(t, .8, 4)); push(t, T, (2.5, -4.6, 6.2), (2.6, -3.9, 6.25), (2.7, 2.6, 6.1), 44)  # Pip's head dips on "Bless" and "you", his arms squeeze
@shot("b05_here", 104.38, "gym", "gym")
def _(t, T): b = sum(bump(t, q, .05, .14) for q in BEAT["b05"]); hug(t, [(0, "smile"), (.4, "smile+tear")], gm=[{"head": (5 * b, 0, 0), "aR": (5 * b, 0, 0)}]); cu(t, T, 3.3, 3.0, SZ, .88, d=4.8, lens=44, a=-6, push_=.35, tx=.3, crash=[(.9, .05)])  # he nods on "I'm", "still", "here", patting Pip's back
@shot("b06_else", 105.68, "gym", "gym")
def _(t, T):
    crowd(t, "cheer", rows=4); act("maxmom", *MOMSEAT, 180, t, dict(MSIT, aL=(42, 6, 0), aR=(42, 6, 0)), [(0, "happy"), (.95, "neutral+r")], z=.1, g=[clap(t, 0, .8, 22, 150), dtake(t, .93, 34), shrug(t, 1.25, .3)])
    c = abs(sin(t * 12)); sn("maxdad", DADSEAT[0], DADSEAT[1] + 1.5, 180, t, .85, dict(aL=(150, 16, 0), aR=(150, 16, 0)), "happy", 0, 0, 1.1, g=[{"aL": (0, -14 * c, 0), "aR": (0, -14 * c, 0), "dz": .1 * c}]); push(t, T, (-6.7, 2.6, 4.9), (-6.5, 1.8, 4.7), (-6.8, -7, 3.9), 28, hit=[(.85, .1)])  # ...and Dad is gone again
@shot("b07_showup", 107.42, "gym", "gym")
def _(t, T):
    b = ez((t - .3) / .3) * (1 - ov((t - .8) / .16) if t > .8 else 1); u = bump(t, .22, .08, .1); duo(t, "happy", "happy", dict(aL=(20 + 130 * (1 - b), 20, 0), aR=(160 - 150 * b, 20, 0), lean=(26 * b - 4 * u, 0, 0), head=(10 * b, 0, 0)), dict(aL=(160 - 150 * b, 20, 0), aR=(20 + 130 * (1 - b), 20, 0), lean=(26 * b - 4 * u, 0, 0), head=(10 * b, 0, 0)), 0, 0)  # a breath up, the bow, and back up with the arms flung high on "up"
    confetti(t, 2, 7.0, 14, 9, 3); push(t, T, (1.4, -7.6, 4.4), (1.5, -6.8, 4.5), (1.55, 3.0, 5.5), 34, crash=[(.82, .06)]);  # the confetti falls behind them: none of it crosses a face R["cam"].data.dof.aperture_fstop = 4
@shot("b08_next", 108.52, "gym", "gym")
def _(t, T): duo(t, [(0, "smile"), (.4, "sly")], "smile", dict(head=(-2, 0, -5), lean=(4, 0, 0)), dict(head=(-10, 24, 0)), gm=[point(t, .12, "R", 88, -8), talk(t, BEAT["b08"], 4, "aR")], gp=nod(t, .5, 2, 6, .22)); cu(t, T, 3.3, 3.0, SZ, .88, d=5.2, lens=40, a=6, push_=.4, dz=.3, crash=[(.48, .07)])
@shot("b09_keep", 109.60, "gym", "gym")
def _(t, T): duo(t, "wide", "smile", dict(head=(-4, 0, 0), aL=(70, 34, 0), aR=(70, 34, 0)), gm=[({"aL": (150, 34, 0), "aR": (150, 34, 0)}, go(t, .02, .16)), talk(t, BEAT["b09"], 4)], gp=nod(t, .3, 1, 5, .3)); cu(t, T, 3.3, 3.0, SZ, .88, d=3.5, lens=42, a=-4, push_=.3)
shot("a00_hook", 110.34, "gym", "gym")(hook)
