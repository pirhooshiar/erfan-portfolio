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
    r = act("pip", x, y, rot, t, pose, face, **k)
    if wand: hold("wand", r, wand, 1.6, (180, 0, 0))
    return r
def sn(who, x, y, rot, t, ts, pose=None, face="neutral", pi=0, z=0, ps=1.0, f2="achoo", f1="tickle", scale=None, ex=False):
    """somebody sneezes at ts and is gone in a puff; returns the rig while they are still there"""
    k = SCALE.get(who, 1) if scale is None else scale; puff(pi, t, ts + .03, (x, y, z + 3.3 * k), ps * k)
    if gone(t, ts): return None
    p, f = sneeze(t, ts, pose, face, f2, f1); return (ext if ex else act)(who, x, y, rot, t, p, f, z=z, scale=scale, live=False)
def arrive(who, x, y, rot, t, t0, pose=None, face="scared", pi=1, z=0, scale=None, ex=False, ps=1.0):
    """somebody pops out of a puff at t0"""
    k = SCALE.get(who, 1) if scale is None else scale; puff(pi, t, t0, (x, y, z + 3.2 * k), ps * k); q = pop(t, t0)
    return (ext if ex else act)(who, x, y, rot, t, pose, face, z=z, scale=k * q) if q > 0 else None
def gary(t, rot=-78, neck=10, head=(0, 0, 0), **k): return G.set(GAR[0], GAR[1], rot, t, neck=neck, head=head, **k)
def gspit(t, ts, r, n=1):
    """Gary's spit launched at ts lands on r's head as splat number n (earlier ones stay)"""
    hit = spit(t, ts, G.mouth(), hp(r, SPL[n - 1][0])); splat(r, n if hit else n - 1, t, ts + .17); return hit
def mo(t, ts): return ez((t - (ts - .16)) / .1) * (1 - ez((t - (ts + .06)) / .16))  # Gary's mouth round a spit at ts
def flinch(t, th): k = max(0, t - th); return -16 * math.exp(-k * 7) * (1 if t >= th else 0)
def caped(r): stick("bcape", r, (0, 0, 0), part="body"); [setattr(o, "hide_render", True) for o in r.objs if o.parent in (r.aL, r.aR)]  # the barber's cape on: arms under it
def board(n, day): use("board"); at(use("g" + n), (-2.0, 6.74, 8.15)); at(use("d" + day), (-2.0, 6.72, 10.3), (0, 0, 0), .95)  # the scoreboard behind them: the day card and Gary's wins
BROW = (0, -1.42, .09)
# ---------------- the gym crowd: extras on every seat but the reserved ones
SEATING = []
def _seating():
    names = [w for w in EXTRAS if w != "kid2"]; n = {w: 0 for w in names}; k = 0
    for x, y, z in SEATS:
        if any(abs(x - q[0]) < .1 and abs(y - q[1]) < .1 for q in (MAXSEAT, MOMSEAT, DADSEAT, LAUGH)): continue  # (compare with a tolerance: 2.3 + 4.6 is not exactly 6.9)
        for q in range(len(names)):
            w = names[(k * 5 + q) % len(names)]
            if n[w] < 8: break
        SEATING.append((w, n[w], x, y, z)); n[w] += 1; k += 1
_seating()
def crowd(t, mode="sit", laugh=False, rows=6):
    """fill the gym seats. mode: sit (chatting) | quiet | gasp | cheer"""
    for k, w in enumerate(EXTRAS):
        ph = k * 1.7
        if mode == "cheer": p = dict(MSIT, aL=(152 + 18 * sin(t * 9 + ph), 16, 0), aR=(152 + 18 * sin(t * 9 + ph + 2), 16, 0), head=(-8, 0, 0)); f = ("happy", "grin", "happy", "awe")[k % 4]
        elif mode == "gasp": p = dict(MSIT, aL=(46, 10, 0), aR=(46, 10, 0), head=(-6, 0, 0), lean=(-5, 0, 0)); f = ("awe", "scared", "awe")[k % 3]
        elif mode == "quiet": p = dict(MSIT, aL=(42, 6, 0), aR=(42, 6, 0), head=(3, 10 * sin(k * 2.3), 0)); f = ("neutral", "worried", "neutral", "sad")[k % 4]
        else: p = dict(MSIT, aL=(42, 6, 0), aR=(42, 6, 0), head=(0, 14 * sin(t * .8 + ph), 0)); f = ("smile", "neutral", "happy", "smile")[k % 4]
        if w == "kid2" and laugh: p = dict(MSIT, aL=(60, 10, 0), aR=(120, 20, 0), head=(-10, 0, 6 * sin(t * 16)), lean=(-6, 0, 0)); f = "grin"
        _pose(SRC[w], w, t, p, f, True, k); SRC[w].place(0, 0, 0, 0, 1)
    for w, i, x, y, z in SEATING + [("kid2", 0, LAUGH[0], LAUGH[1], 0)]:
        if y < -7 - 4.6 * (rows - 1) - .1: continue
        e = INST[w][i]; e.instance_collection = FULL[w] if (w == "kid2" and laugh) else LITE[w]; s = SCALE.get(w, 1); b = .3 * abs(sin(t * 7 + x * .7 + y)) if mode == "cheer" else .12 * abs(sin(t * 16)) if (w == "kid2" and laugh) else 0; e.location = (x, y, z + 1.6 - 1.5 * s + b); e.rotation_euler = (0, 0, math.pi + .1 * sin(x * 3 + y)); e.scale = (s,) * 3
def folks(t, mode="sit", dad=True):  # Mom and Dad in the front row either side of Max's chair
    f = dict(sit="smile", quiet="worried", gasp="awe", cheer="happy")[mode]; p = dict(MSIT, aL=(150 + 18 * sin(t * 9), 16, 0), aR=(150 + 18 * sin(t * 9 + 2), 16, 0)) if mode == "cheer" else dict(MSIT, aL=(42, 6, 0), aR=(42, 6, 0))
    act("maxmom", *MOMSEAT, 180, t, p, f, z=.1)
    if dad: act("maxdad", *DADSEAT, 180, t, p, f, z=.1)
def seated(t, pose=None, face="neutral", **k): return mx(t, *MAXSEAT, 180, dict(dict(MSIT, aL=(46, 8, 0), aR=(46, 8, 0)), **(pose or {})), face, z=MZ, **k)  # MSIT: Max is always seen from the front, so his feet point down, not soles-first at the lens
# ================================================================= HOOK: frame 1 is the climax face, bright and flat-lit. The same shot comes back at the climax and closes the loop.
def hook(t, T):
    crowd(t, "quiet", rows=3); seated(t, dict(head=(-5, 0, 1.6 * sin(t * 34)), lean=(-3, 0, 0), aL=(52, 12, 0), aR=(52, 12, 0)), "wide", live=False); X["key"] = 1.5; X["rimk"] = .8
    cu(t, T, *MAXSEAT, MZ, d=3.5, lens=40, a=186, push_=.3, h=4.5)  # face first: eye level, the head ~38 % of the frame, eyes wide open, holding in the sneeze
shot("a00_hook", 0.0, "gym", "gym")(hook)
@shot("a01_achoo", 0.98, "gym", "gym")
def _(t, T):
    crowd(t, "gasp", rows=3); folks(t, "gasp"); sn("max", *MAXSEAT, 180, t, .2, dict(MSIT, aL=(52, 12, 0), aR=(52, 12, 0)), "wide", 0, MZ, 1.25, "achoo2", "wide"); X["key"] = 1.6
    cu(t, T, *MAXSEAT, MZ, d=5.6, lens=36, a=174, push_=-.5, shake=.03)
@shot("a02_chair", 1.54, "gym", "gym")
def _(t, T):
    crowd(t, "gasp", rows=4); folks(t, "gasp"); puff(0, t + .33, 0, (MAXSEAT[0], MAXSEAT[1], MZ + 2.9), 1.1); X["key"] = 1.6
    push(t, T, (-1.2, -1.2, 4.2), (-1.5, -2.2, 3.9), (-2.3, -7.4, 2.9), 36)  # the empty chair with his name on it
# ================================================================= THE RULE: most people twice a year; Max forty times a day
@shot("a03_most", 2.26)
def _(t, T):
    sn("jdad", 2.2, -4.1, 14, t, .5, dict(aL=(30, 10, 0)), "smile", 0, ex=True); R["cam"].data.dof.aperture_fstop = 4
    arrive("jdad", 0, 4.3, 0, t, .72, dict(lL=(0, 52, 0), lR=(0, 52, 0), aL=(40, 60, 0), aR=(40, 60, 0), head=(14, 0, 0)), "scared", 1, 13.5, ex=True) if t >= .7 else None  # ...and he is on the roof
    push(t, T, (3.4, -15.5, 3.0), (3.0, -14.6, 3.2), (1.0, 1.5, 8.6), 26)
@shot("a04_forty", 3.62)
def _(t, T): sn("max", *GATE, 0, t, .3, dict(aL=(20, 10, 0)), "neutral"); cu(t, T, *GATE, d=5.0, push_=.5, a=-8)
@shot("a05_again", 4.34)
def _(t, T):
    x = 3.9 - 2.3 * t; r = mx(t, x, -4.1, -68, walk(t, 1.8, 24, 12, 4, head=(10, 16, 0)), [(0, "sad"), (.5, "tickle")], live=False); splat(r, 1)  # ...and he walks back, spat on
    push(t, T, (x - 4.6, -8.2, 3.8), (x - 4.4, -8.0, 3.8), (x - .2, -4.1, 3.7), 40, linear=True)
@shot("a06_max", 5.04)
def _(t, T):
    r = mx(t, *YARD, 0, [(0, dict(aR=(30, 10, 0))), (.25, dict(aR=(150, 16 + 10 * sin(t * 10), 0), head=(-4, 0, 5)))], [(0, "smile"), (.3, "happy")]); at(use("sandwich"), (YARD[0], .3, 2.68))
    cu(t, T, *YARD, d=5.6, lens=40, push_=.5, a=6)
@shot("a07_sandwich", 5.88)
def _(t, T):
    ts = 1.0; k = ez(t / .3); p = dict(aL=(20 + 62 * k, -30 * k, 0), aR=(20 + 62 * k, -30 * k, 0), head=(8 * k, 0, 0)); r = sn("max", *YARD, 0, t, ts, p, [(0, "smile"), (.3, "grin")]); e = use("sandwich")
    if r: h = (r.hand("L") + r.hand("R")) / 2; at(e, (h.x, h.y - .1, h.z + .05), (-14, 0, 0)); X["sw"] = (h.x, h.y - .1, h.z + .05)
    else: f = min(1, max(0, (t - ts - .16) / .3)); h = V((YARD[0], YARD[1] - 1.83, 3.6)); z = 3.6 + (2.68 - 3.6) * f * f + (.16 * abs(sin((t - ts - .46) * 14)) * math.exp(-(t - ts - .46) * 6) if f >= 1 else 0); at(e, (h.x, h.y - .3 * f, z), (-14 * (1 - f), 0, 20 * f))  # the sandwich hangs a moment, then drops on the plate
    cam(t, [(0, (-3.9, -4.6, 3.9), (-4.6, 2.2, 3.7), 34), (1.0, (-4.0, -4.2, 3.9), (-4.6, 2.0, 3.6), 34), (T, (-4.2, -3.4, 3.7), (-4.6, .6, 2.9), 38)])
@shot("a08_problem", 7.92)
def _(t, T):
    sn("june", -1.7, -4.1, 10, t, .28, dict(aR=(40, 10, 0)), "smile", 0, ex=True); R["cam"].data.dof.aperture_fstop = 4
    if t >= .5: z = max(0, 2.6 - 16 * max(0, t - .62) ** 2); arrive("milo", 1.7, -4.1, -12, t, .52, dict(aL=(150, 30, 0), aR=(150, 30, 0), lL=(20, 10, 0), lR=(-10, 10, 0)) if z > 0 else dict(aL=(40, 40, 0), aR=(40, 40, 0)), "scared", 1, z, ex=True)  # one goes, one drops in
    push(t, T, (.1, -15.0, 3.3), (.1, -14.2, 3.4), (.1, -4.1, 3.3), 26)
# ---------------- Mom in the freezer, Dad on the barber's roof, the mailman at sea
@shot("a09_mom", 9.20, "store", "store")
def _(t, T):
    ts = .6; r = sn("maxmom", -1.0, 1.0, -6, t, ts, dict(aR=(30, 8, 0), head=(0, 4, 0)), "smile")
    if r: hold("basket", r, "L", 3.22)
    else: f = min(1, (t - ts) / .28); at(use("basket"), (.70, .58, max(0, .58 * (1 - f * f))), (0, 0, -6))
    cu(t, T, -1.0, 1.0, s=1, d=6.4, lens=40, push_=.5, a=-12)  # the whole FROZEN sign sits over her head, above the freezer door she is about to land behind
@shot("a10_freezer", 10.32, "store", "store")
def _(t, T):
    arrive("maxmom", .03 * sin(t * 46), 7.0, 0, t, 0, dict(aL=(46, -24, 0), aR=(46, -24, 0), head=(4, 0, 2 * sin(t * 40)), lean=(4, 0, 0)), [(0, "scared"), (.6, "worried")], 1, .3, .92); at(use("basket"), (-4.2, 1.6, 0), (0, 0, 30))
    push(t, T, (.5, -5.0, 4.3), (.4, -3.6, 4.2), (0, 6.9, 4.0), 50); X["key"] = 1.1
@shot("a11_barber", 11.40)
def _(t, T):
    ts = .62; r = sn("maxdad", BX + 3.1, -23.1, 180, t, ts, dict(lL=(56, 0, 0), lR=(56, 0, 0), head=(4, 0, 0)), "smile", 0, 0); b = ext("grandpa", BX + 4.95, -25.3, 190, t, dict(aL=(134 + (7 * sin(t * 18) if t < ts else 0), -8, 0), head=(4, 6, 0)), [(0, "smile"), (ts + .05, "awe")]); h = ehand("grandpa", "L"); R["scis"].at((h.x, h.y, h.z + .25), (0, 0, 20), 10 + (14 * abs(sin(t * 18)) if t < ts else 22), .24); F.COL["scissors"].hide_render = False
    if r: caped(r)
    else: f = min(1, (t - ts) / .3); at(use("bcape"), (BX + 3.1, -23.1, 2.0 - .55 * f * f), (0, 0, 180), (1, 1, 1 - .78 * f))  # the cape sinks onto the empty chair
    push(t, T, (14.7, -14.6, 4.2), (14.6, -15.5, 4.2), (14.45, -23.2, 3.7), 40); X["key"] = 1.5
@shot("a12_roof", 12.60)
def _(t, T):
    r = arrive("maxdad", BX, -21.3, 180, t, .04, dict(lL=(0, 54, 0), lR=(0, 54, 0), head=(10, 0, 0)), [(0, "scared"), (.7, "worried")], 1, 10.17, 1.0)
    if r: caped(r)
    push(t, T, (14.2, -8.5, 3.6), (13.8, -9.5, 3.9), (BX, -21.2, 12.0), 45, tg2=(BX, -21.2, 12.6))
@shot("a13_half", 13.68)
def _(t, T):
    r = act("maxdad", BX, -21.3, 180, t, dict(lL=(0, 54, 0), lR=(0, 54, 0), head=(0, 0, 0)), [(0, "worried"), (.35, "neutral+u"), (.7, "sad")], z=10.17); caped(r)
    cu(t, T, BX, -21.3, 10.17, 1, d=5.6, lens=42, a=206, push_=.5)
@shot("a14_mailman", 14.60)
def _(t, T):
    ts = .72; r = sn("mailman", 3.0, -4.9, 10, t, ts, dict(aL=(74, 16, 0), head=(0, 6, 0)), "smile")
    if r: stick("bag", r, (-.4, -.84, -.4), part="body"); h = r.hand("L"); at(use("letter0"), (h.x + .1, h.y - .12, h.z + .1), (0, 0, 10))
    else: [at(use(f"letter{i}"), (3.0 + (.7, .1, -.5)[i] + .3 * sin(t * 6 + i * 2), -4.9 - .4 + .2 * i, max(.08, (3.0, 3.6, 2.6)[i] - (3.2 + i * .5) * (t - ts) ** 1.3)), (60 * sin(t * 7 + i), 0, 40 * i + 200 * (t - ts))) for i in range(3)]  # his letters flutter down
    push(t, T, (2.2, -11.4, 4.2), (2.6, -10.6, 4.2), (3.7, -4.6, 3.9), 40)
@shot("a15_sea", 15.92, "sea", "sea")
def _(t, T):
    b = .14 * sin(t * 2.2); X["raft"].location = (0, 0, b); X["raft"].rotation_euler = (rad(1.6 * sin(t * 2.2 + 1)), rad(2.2 * sin(t * 1.7)), 0); r = act("mailman", -.3, -.4, -12, t, dict(aL=(10, 10, 0), aR=(64, 8, 0), head=(4, 0, 0)), [(0, "neutral"), (.3, "neutral+l")], z=.56 + b)
    stick("beard", r, (0, -.62, 3.93)); stick("bag", r, (-.4, -.84, -.4), part="body"); h = r.hand("R"); at(use("letter0"), (h.x, h.y - .12, h.z + .2), (10, 0, -16)); X["fin"].location = (5.2 * cos(t * .9 + 4.2), 5.2 * sin(t * .9 + 4.2), -.25); X["fin"].rotation_euler = (0, 0, t * .9 + 4.2 + math.pi)
    push(t, T, (3.4, -15.0, 4.0), (3.0, -13.6, 3.9), (.3, 0, 3.7), 36); R["cam"].data.dof.aperture_fstop = 4
# ---------------- But me? The exact same spot: a field two miles from town, next to a llama named Gary
@shot("a16_butme", 16.70)
def _(t, T): sn("max", *GATE, 0, t, .74, [(0, dict(aL=(24, 44, 0), aR=(24, 44, 0), head=(-4, 0, 6))), (.3, dict(aL=(8, 8, 0), aR=(8, 8, 0)))], "smile"); cu(t, T, *GATE, d=5.3, lens=44, push_=.4, a=10)
@shot("a17_spot", 17.66, "field")
def _(t, T):
    arrive("max", *SPOT, 16, t, .06, [(0, dict(aL=(60, 50, 0), aR=(60, 50, 0), lL=(0, 12, 0), lR=(0, 12, 0))), (.7, dict(aL=(4, 6, 0), aR=(4, 6, 0), head=(8, 0, 0)))], [(0, "scared"), (.6, "neutral"), (1.0, "sad")]); R["cam"].data.dof.aperture_fstop = 4
    push(t, T, (-.6, -6.4, 1.5), (-.9, -5.6, 1.7), (-2.3, 2, 2.5), 28)
@shot("a18_field", 19.08, "field")
def _(t, T):
    mx(t, *SPOT, 62, dict(head=(-14, 8, 0)), "worried"); gary(t, -74, 8, (0, 0, 0)); R["cam"].data.dof.aperture_fstop = 5.6
    push(t, T, (3.5, -21, 8.0), (3.0, -19, 7.4), (0, 3, 3.6), 35)
@shot("a19_gary", 20.52, "field")
def _(t, T): k = ez((t - .45) / .3); gary(t, -34, 6, (0, -20 + 52 * k, 4 * k)); h = G.eyes(); push(t, T, (h.x - 1.2, h.y - 7.4, h.z - .2), (h.x - 1.0, h.y - 6.6, h.z - .2), (h.x, h.y + .4, h.z - .9), 44)
@shot("a20_noblink", 21.86, "field")
def _(t, T): gary(t, -8, 6, (0, 8, 0), chew=0, live=False); h = G.eyes(); push(t, T, (h.x - .1, h.y - 3.4, h.z + .05), (h.x - .1, h.y - 2.5, h.z + .05), (h.x, h.y, h.z), 50, shake=.004)
def two(t, face="neutral", pose=None, neck=40, ghead=(0, 0, 0), ts=None, n=1, rot=68, **k):
    """the staring contest: Max on his spot, Gary's long neck down at eye level; ts = when Gary spits (splat n)"""
    m = mo(t, ts) if ts is not None else 0; gary(t, -78, neck - 10 * m, (ghead[0] - 14 * m, ghead[1], ghead[2]), mouth=m, **k); p = dict(pose or {}); h = p.get("head", (-6, 0, 0)); p["head"] = (h[0] + (flinch(t, ts + .17) if ts is not None else 0), h[1], h[2]); r = mx(t, *SPOT, rot, p, face)
    if ts is not None: gspit(t, ts, r, n)
    elif n > 1: splat(r, n - 1)
    return r
def twocam(t, T, z=4.3, lens=32, d=13.0): push(t, T, (.3, -d, z + .1), (.3, -d + .8, z + .1), (.1, 2, z), lens)  # both of them, whole: Max left, Gary right
@shot("a21_spits", 22.80, "field")
def _(t, T): two(t, [(0, "worried"), (.57, "strain")], dict(head=(-10, 0, 0)), 34, ts=.4); twocam(t, T)
@shot("a22_m1", 23.76, "field")
def _(t, T):
    m = mo(t, .34); gary(t, -78, 34 - 10 * m, (-14 * m, 0, 0), mouth=m); r = arrive("max", *SPOT, 60, t, 0, dict(head=(-8 + flinch(t, .51), 0, 0)), [(0, "worried"), (.51, "strain")])
    if r: gspit(t, .34, r, 1)
    push(t, T, (4.8, -5.7, 4.4), (4.5, -5.3, 4.4), (-1.9, 2, 3.9), 30)  # over Gary's shoulder
@shot("a23_m2", 24.44, "field", "dusk")
def _(t, T): r = two(t, [(0, "sad"), (.3, "strain")], dict(head=(-6, 0, 0)), 36, ts=.1, n=2, rot=50); cu(t, T, *SPOT, d=5.6, lens=42, a=28, push_=.3, tx=.5)
@shot("a24_m3", 24.96, "field", "grey")
def _(t, T): r = two(t, "neutral", dict(head=(0, 0, 0)), 36, ts=.04, n=3, rot=40); cu(t, T, *SPOT, d=4.8, lens=44, a=18, push_=.25, tx=.3)
@shot("a25_walk", 25.38, "field")
def _(t, T):
    y = 3.4 + 2.4 * t; r = mx(t, -7, y, 180, walk(t, 1.8, 24, 12, 5, head=(12, 0, 0)), "sad", live=False); splat(r, 3); gary(t, 150, 6, (0, -30, 0)); R["cam"].data.dof.aperture_fstop = 8; R["catF"].location = (-11.2, 5.6, 5.2); R["catF"].rotation_euler = (0, 0, rad(170))  # the cat has hopped onto the sign to watch him go
    push(t, T, (-9.4, y + 11, 3.0), (-9.4, y + 11, 3.0), (-9.4, y, 3.6), 26, linear=True)  # the long walk home, past the back of the TOWN 2 MI sign
@shot("a26_missed", 26.24, "field")
def _(t, T):
    y = 9.0 + 2.4 * t; r = mx(t, -7, y, 180, walk(t + .86, 1.8, 24, 12, 5, head=(14, 0, 0)), [(0, "sad"), (.5, "sad+d")], live=False); splat(r, 3); R["catF"].location = (-11.2, 5.6, 5.2); R["catF"].rotation_euler = (0, 0, rad(170))
    cu(t, T, -7, y, d=4.7, lens=42, a=206, push_=0, linear=True)
# ---------------- every class photo, every pizza day, every single thing Pip has ever done
@shot("a27_photo", 27.22, "gymday", "gymday")
def _(t, T):
    for i, (w, x, y, z, f, hd) in enumerate((("finn", -2.5, -2.4, 0, "smile", 0), ("sam", 2.5, -2.4, 0, "awe", -34), ("june", -1.85, 1.4, SZ, "happy", 0), ("junie", 1.85, 1.4, SZ, "smile", -18))): ext(w, x, y, 0, t, dict(head=(0, hd, 0), aL=(6, 6, 0)), f, z=z, seed=i)
    puff(0, t + .16, 0, (0, -2.4, 2.9), .9); R["cam"].data.dof.aperture_fstop = 4  # the gap in the front row is Max
    push(t, T, (1.0, -12.8, 2.9), (.8, -12.0, 2.9), (0, -1.5, 3.9), 24)
@shot("a28_pizza", 28.22, "gymday", "gymday")
def _(t, T):
    use("lunch"); [ext(w, x, -9.1, 0, t, dict(SIT, aL=(58, -8, 0), aR=(58 + 5 * sin(t * 9 + i), -8, 0), head=(4, hd, 0)), f, z=1.59 - 1.5 * SCALE[w], seed=i) for i, (w, x, f, hd) in enumerate((("milo", 1.8, "grin", -22), ("curly", 4.6, "happy", -30)))]
    k = ez((t - .2) / .5); R["catG"].location = (-.6, -8.75, 2.0); R["catG"].rotation_euler = (0, 0, rad(-24)); at(use("pizza"), (-.6, -11.3 + .8 * k, 2.9), (0, 0, 0), 1.0)  # Max's empty place: his slice slides off toward two gray ears
    push(t, T, (-3.6, -17.2, 4.3), (-3.3, -16.6, 4.2), (1.5, -9.6, 3.5), 28); R["cam"].data.dof.aperture_fstop = 4
@shot("a29_every", 29.12, "home", "home")
def _(t, T): pp(t, 2.0, -3.0, -6, dict(head=(-12, 0, 0), aL=(8, 8, 0)), [(0, "neutral"), (.5, "smile")]); cu(t, T, 2.0, -3.0, s=.72, d=4.6, lens=42, a=-8, push_=.5, dz=.5)
@shot("a30_pip", 30.50, "home", "home")
def _(t, T):
    j = abs(sin(t * 7.5)) * .55; pp(t, 2.0, -3.0, 4, dict(aL=(160, 20, 0), aR=(160, 20, 0), lL=(-12 * j, 8, 0), lR=(14 * j, 8, 0), head=(-10, 0, 0)), "happy", z=j, live=False)
    push(t, T, (1.0, -10.4, 2.4), (1.2, -9.6, 2.5), (2.0, -3.0, 2.6), 30)
CHAIR = (-4.2, -19.6, 0)
def court(t, face="happy", pose=None, yaw=0, rot=90):  # Pip on the gym floor with a ball; a folding chair stands empty on the sideline
    r = pp(t, -6, -24, rot, pose or dict(aL=(150, 20, 0), aR=(150, 20, 0), head=(-8, yaw, 0)), face); at(use("fchair"), CHAIR, (0, 0, 70)); return r
@shot("a31_games", 31.36, "gymday", "gymday")
def _(t, T): court(t); at(use("ballp"), (-6.6, -24.2, 6.8 + 3.2 * t - 5 * t * t), (0, 200 * t, 0)); push(t, T, (4.6, -18.6, 3.2), (3.8, -18.9, 3.2), (-5.6, -22.2, 3.4), 30)
@shot("a32_bday", 32.08, "bday", "home")
def _(t, T):
    pp(t, 0, 3.4, 8, dict(SIT, aL=(30, 10, 0), aR=(30, 10, 0), head=(6, 14, 0)), "grin", z=.86); [setattr(o, "scale", (1, 1, 1 + .25 * sin(t * 21 + i))) for i, o in enumerate(X["flames"])]
    push(t, T, (3.4, -4.6, 4.8), (3.2, -3.9, 4.7), (1.7, 1.4, 4.0), 44)
def family(t, T, ts, tt):
    """the birthday table: Pip blows at the cake, Max next to him winds up a sneeze at ts (on the shot clock tt)"""
    b = ez((tt - .45) / .25); pp(t, 0, 3.4, 6, dict(SIT, aL=(30, 10, 0), aR=(30, 10, 0), head=(2, 10 - 44 * ez((tt - 1.58) / .22), 0), lean=(3 + 7 * b * (1 - ez((tt - 1.0) / .3)), 0, -4)), [(0, "smile"), (.45, "awe"), (.75, "happy")] if tt < 1.6 else "awe", z=.86)
    for i, o in enumerate(X["flames"]): o.hide_render = tt > .62 + i * .06; o.scale = (1 + .5 * b, 1, 1 - .4 * b)
    X["cakelight"].data.energy = 260 * max(0, 1 - max(0, tt - .62) / .4); act("maxmom", -1.7, 6.2, 6, t, dict(aL=(70, -30 + 8 * sin(t * 11), 0), aR=(70, -30 + 8 * sin(t * 11), 0), head=(6, 0, 0)), "happy")
    return sn("max", -3.4, 3.3, 0, tt, ts, dict(SIT, aL=(30, 10, 0), aR=(30, 10, 0), head=(0, 12, 0)), "smile", 0, .43)
@shot("a33_candles", 32.82, "bday", "home")
def _(t, T): family(t, T, 1.45, t); push(t, T, (1.5, -5.8, 5.3), (1.4, -5.2, 5.2), (.8, 3.3, 4.0), 30); R["cam"].data.dof.aperture_fstop = 2.8
@shot("a34_out", 33.92, "bday", "home")
def _(t, T):
    tt = t + 1.1; family(t, T, 1.45, tt); X["puff0"][3].data.energy *= .4; X["hchair"][0].rotation_euler = (0, 0, rad(14 * sin((tt - 1.5) * 16) * math.exp(-(tt - 1.5) * 4)) if tt > 1.5 else 0)  # sneezed right out of the room: the chair rocks, empty
    push(t, T, (-1.6, -7.0, 4.4), (-1.65, -6.2, 4.3), (-1.7, 3.3, 3.7), 30); R["cam"].data.dof.aperture_fstop = 2.8
def table(t, face, head=(0, 0, 0), pose=None, rot=0): [setattr(o, "hide_render", True) for o in X["flames"]]; X["cakelight"].data.energy = 0; return pp(t, 0, 3.4, rot, dict(dict(SIT, aL=(30, 10, 0), aR=(30, 10, 0), head=head), **(pose or {})), face, z=.86)
@shot("a35_nevermad", 35.34, "bday", "home")
def _(t, T): k = ez((t - .55) / .3); table(t, [(0, "neutral"), (.6, "smile")], (2, -30 * k, 0)); cu(t, T, 0, 3.4, .86, .72, d=4.3, lens=42, a=-4, push_=.3, dz=.35)
@shot("a36_looks", 36.38, "bday", "home")
def _(t, T): k = ez(t / .5); table(t, "smile", (2, -30 * k, 0), rot=-50 * k); push(t, T, (-6.9, -2.0, 4.5), (-6.5, -1.5, 4.5), (-2.3, 3.2, 3.8), 28); R["cam"].data.dof.aperture_fstop = 5.6  # over the empty chair
@shot("a37_bless", 37.94, "bday", "home")
def _(t, T): table(t, [(0, "smile"), (.4, "happy")], (0, -30, -6), dict(aR=(70, 24 + 10 * sin(t * 12), 0)), rot=-50); cu(t, T, 0, 3.4, .86, .72, d=3.9, lens=44, a=-52, push_=.3, dz=.3)
@shot("a38_everytime", 38.66, "gymday", "gymday")
def _(t, T): court(t, "smile", dict(aL=(120, 30 + 12 * sin(t * 11), 0), aR=(8, 8, 0), head=(0, 44, 0)), rot=110); at(use("ballp"), (-5.6, -26.0, .62), (0, 0, 0)); push(t, T, (4.4, -17.2, 3.2), (3.6, -17.5, 3.2), (-4.7, -21.3, 3.0), 36)
@shot("a39_tochair", 39.40, "gymday", "gymday")
def _(t, T): at(use("fchair"), CHAIR, (0, 0, 70)); push(t, T, (3.4, -17.0, 2.6), (2.4, -17.3, 2.5), (-4.2, -19.6, 2.0), 44)
# ================================================================= THE PROMISE
@shot("a40_show", 40.10, "magic", "home")
def _(t, T):
    k = back(t / .35); pp(t, -.4, -3.2, 6, dict(aR=(20 + 145 * k, 14, 0), aL=(30, 40, 0), head=(-10, 0, -4)), [(0, "smile"), (.3, "grin")], "R")
    push(t, T, (1.0, -9.8, 3.6), (.7, -9.0, 3.6), (-.9, -1.5, 3.5), 36); R["cam"].data.dof.aperture_fstop = 4
@shot("a41_poster", 41.50, "gymprep", "gymday")
def _(t, T): pp(t, -22.6, -2.2, -14, dict(aR=(0, 100, 0), aL=(20, 20, 0), head=(-8, -10, -4)), "grin", "R"); push(t, T, (-24.7, -13.4, 4.8), (-24.8, -12.2, 5.0), (-25.4, -.4, 5.6), 26); R["cam"].data.dof.aperture_fstop = 4
@shot("a42_seat", 42.66, "gymprep", "gymday")
def _(t, T): pp(t, -4.5, -5.3, 160, dict(aL=(74, 30, 0), aR=(20, 10, 0), head=(-4, -20, 0)), [(0, "smile"), (.5, "happy")]); push(t, T, (-2.2, 1.6, 4.6), (-2.5, .6, 4.3), (-3.5, -6.4, 2.9), 28); R["cam"].data.dof.aperture_fstop = 4
@shot("a43_name", 43.94, "gymprep", "gymday")
def _(t, T): X["namecard"].location.z = .05 * abs(sin(t * 9)) * math.exp(-t * 3); push(t, T, (-1.5, -2.6, 3.6), (-1.9, -4.2, 3.3), (-2.3, -7.5, 2.9), 46)
def promise(t, fm="neutral", fp="worried", pm=None, ppose=None):  # Max and Pip face to face in front of the chair
    return mx(t, -1.5, -4.4, 236, pm or dict(head=(10, 0, 0)), fm), pp(t, -5.0, -4.6, 124, ppose or dict(head=(-16, 0, 0)), fp)
@shot("a44_promise", 44.94, "gymprep", "gymday")
def _(t, T): promise(t); cu(t, T, -5.0, -4.6, 0, .72, d=4.0, lens=44, a=142, push_=.4, dz=.5); X["key"] = .6; sc.view_settings.exposure = -.3  # Pip looks up into the ceiling lights here: less key keeps his skin peach
@shot("a45_hesaid", 45.88, "gymprep", "gymday")
def _(t, T): promise(t, "worried"); cu(t, T, -1.5, -4.4, 0, .88, d=5.4, lens=42, a=212, push_=.3)
@shot("a46_once", 46.32, "gymprep", "gymday")
def _(t, T): promise(t, fp=[(0, "worried"), (.3, "sad")], ppose=dict(head=(-16, 0, 0), aL=(128, 6, 0))); cu(t, T, -5.0, -4.6, 0, .72, d=4.7, lens=44, a=136, push_=.3, dz=.4, tx=-.45); X["key"] = .6; sc.view_settings.exposure = -.3
@shot("a47_promised", 47.00, "gymprep", "gymday")
def _(t, T): promise(t, [(0, "determined"), (.34, "smile")]); cu(t, T, -1.5, -4.4, 0, .88, d=4.5, lens=44, a=222, push_=.4)
# ================================================================= THE ONE TRICK: eyes open, and you land where you look
@shot("a48_trick", 47.64)
def _(t, T): k = back(t / .3); mx(t, *GATE, 0, dict(aR=(20 + 132 * k, 4, 0), head=(-4, 0, 4)), [(0, "smile"), (.3, "sly")]); cu(t, T, *GATE, d=6.2, lens=42, a=-10, push_=.4, tx=.5)
@shot("a49_knows", 48.60)
def _(t, T):
    n = 8 * sin(t * 9); ext("grandpal", -3.4, -3.4, 8, t, dict(aR=(150, 8, 0), head=(n, 0, 0)), "smile"); ext("dent", 1.6, -3.4, -8, t, dict(aL=(150, 8, 0), head=(n, 0, 0)), "smile"); ext("junie", -.9, -5.6, 0, t, dict(aL=(70, 30, 0), aR=(70, 30, 0), head=(-n, 0, 0)), "grin")
    push(t, T, (-2.6, -16.6, 4.3), (-2.5, -15.8, 4.2), (-.9, -4, 3.7), 26); R["cam"].data.dof.aperture_fstop = 4
@shot("a50_eyes", 49.38)
def _(t, T): r = mx(t, *GATE, 0, dict(head=(-12, 14, 0), aL=(60, 30, 0), aR=(60, 30, 0)), [(0, "neutral"), (.3, "awe")]); sight(t, hp(r, (0, -.8, 5.2)), (0, 3.4, 15.4), ez((t - .3) / .8) * .42); cu(t, T, *GATE, d=4.2, lens=40, a=-14, push_=.3, tz=.25)
@shot("a51_land", 50.60)
def _(t, T):
    r = mx(t, *GATE, 0, dict(head=(-16, 14, 0), aL=(60, 30, 0), aR=(60, 30, 0)), "awe"); sight(t, hp(r, (0, -.8, 5.2)), (0, 3.4, 15.4), .42 + .7 * ez(t / .45)); puff(1, t, .6, (0, 3.6, 16.2), .8)
    push(t, T, (-4.4, -14.6, 2.6), (-4.0, -13.8, 2.8), (.2, 1.2, 8.8), 26); R["cam"].data.dof.aperture_fstop = 5.6
KX, KY, LMP = 23.6, -15.4, (26, -15.8, 9.5)  # where a kid tries it on the far pavement; the lamp top he is looking at
@shot("a52_nobody", 51.76)
def _(t, T):
    ext("kid2", KX, KY, 196, t, dict(aL=(50, 30, 0), aR=(50, 30, 0), head=(-16, -28, 0), lean=(-4, 0, 0)), "wide", live=False); sight(t, INST["kid2"][0].matrix_basis @ (chain(SRC["kid2"].head) @ V((0, -.75, 4.75))), LMP, 1)
    push(t, T, (24.4, -5.6, 3.2), (24.5, -6.3, 3.3), (24.7, -15.6, 5.9), 28); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a53_slam", 52.64)
def _(t, T): sn("kid2", KX, KY, 196, t, .5, dict(aL=(50, 30, 0), aR=(50, 30, 0), head=(-10, -20, 0)), "wide", 0, f1="wide", ex=True); cu(t, T, KX, KY, 0, .85, d=4.6, lens=42, a=186, push_=.4)
@shot("a54_try", 53.78)
def _(t, T): mx(t, *GATE, 0, dict(aR=(88, -8, 0), head=(-2, 0, -5), lean=(4, 0, 0)), "sly"); cu(t, T, *GATE, d=6.3, lens=40, a=10, push_=.3, dz=.4, tx=.5)
@shot("a55_cant", 54.20)
def _(t, T):
    ext("kid2", TRX + .2, TRY - .6, 190, t, dict(SIT, aL=(60, 40, 0), aR=(60, 40, 0), head=(10, 0, 4 * sin(t * 9))), "worried", z=8.7); sight(t, (TRX, TRY, 30), LMP, 1); puff(1, t + .4, 0, (TRX, TRY - .4, 12.2), .9)  # he lands in the tree next to the lamp
    push(t, T, (22.1, -4.6, 3.6), (22.3, -5.4, 3.8), (23.6, -16.2, 9.7), 36); R["cam"].data.dof.aperture_fstop = 4
@shot("a56_teacher", 54.78)
def _(t, T): mx(t, *GATE, 0, dict(head=(-6, 0, 7)), [(0, "neutral+u"), (.5, "sly")]); cu(t, T, *GATE, d=4.7, lens=44, a=-12, push_=.4)
@shot("a57_never", 55.70)
def _(t, T): sn("max", *GATE, 0, t, .5, dict(aL=(10, 8, 0)), "determined"); cu(t, T, *GATE, d=5.6, lens=38, a=8, push_=.5)
@shot("a58_ever", 56.62, "field")
def _(t, T):
    k = ez((t - .2) / .5); gary(t, -78, 6 + 34 * k, (0, 0, 0)); arrive("max", *SPOT, 52, t, 0, dict(head=(-8, 10 * k, 0)), [(0, "determined"), (.5, "smile")]); twocam(t, T, 4.2, 34, 12.0)
@shot("a59_gary", 57.54, "field")
def _(t, T): gary(t, -16, 8, (0, 12, 0)); h = G.eyes(); push(t, T, (h.x - .5, h.y - 4.8, h.z - .1), (h.x - .5, h.y - 4.4, h.z - .1), (h.x, h.y + .3, h.z - .35), 44)
# ---------------- Monday to Thursday: staring contests. Close-ups of Max sit south of him (a ~ 30) so Gary's head never crosses his face.
@shot("a60_mon", 57.98, "field")
def _(t, T): two(t, "wide", dict(head=(-6, 0, 1.5 * sin(t * 30)), aL=(30, 20, 0), aR=(30, 20, 0)), 40, live=True); board("1", "MON"); push(t, T, (-.8, -13.4, 7.6), (-.8, -12.6, 7.5), (-.7, 3, 5.7), 32); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a61_two", 59.42, "field")
def _(t, T): two(t, [(0, "wide"), (.56, "neutral+blink"), (.87, "worried")], dict(head=(-6, 0, 1.5 * sin(t * 30) if t < .56 else 0)), 40, rot=54); cu(t, T, *SPOT, d=4.1, lens=42, a=32, push_=.3)
@shot("a62_spat1", 60.46, "field")
def _(t, T): two(t, [(0, "worried"), (.42, "strain"), (.73, "sad")], dict(head=(-6, 0, 0)), 38, ts=.25); twocam(t, T, 4.2, 32, 13.0)
@shot("a63_tue", 61.30, "field")
def _(t, T):
    r = two(t, [(0, "wide"), (1.15, "strain")], dict(head=(-6, 0, 2.2 * sin(t * 34)), aL=(30, 22, 0), aR=(30, 22, 0)), 12, rot=54); stick("sweat", r, (0, 0, 0))
    cu(t, T, *SPOT, d=4.6, lens=42, a=34, push_=.5)
@shot("a64_spit2", 62.62, "field")
def _(t, T): two(t, [(0, "strain"), (.3, "sad")], dict(head=(-6, 0, 0)), 40, ts=.02, rot=54); cu(t, T, *SPOT, d=3.9, lens=44, a=30, push_=.2, shake=.03)
@shot("a65_wed", 63.04, "field")
def _(t, T):
    r = two(t, "tape", dict(head=(-8, 0, 3), aL=(160, 6, 0)), 12, rot=54); hold("tape", r, "L", 1.75)
    cu(t, T, *SPOT, d=5.2, lens=42, a=32, push_=.5, tx=-.35, tz=.15)
@shot("a66_blew", 64.66, "field")
def _(t, T):
    ts = .3; gary(t, -78, 12, (0, 0, 0)); k = max(0, t - ts); r = sn("max", *SPOT, 54, t, ts, dict(head=(-8, 0, 0)), "tape", 0, f1="tape") or (arrive("max", *SPOT, 54, t, ts + .28, dict(head=(-4, 0, 0), aL=(30, 30, 0), aR=(30, 30, 0)), "awe+nb", 1) if t > ts + .28 else None)
    if k > 0:  # the tape and both eyebrows fly off
        o = V((SPOT[0] + .35, SPOT[1] - .25, 4.25)); [at(use(f"strip{i}"), o + V(((i * 2 - 1) * (.3 + 2.6 * k), -1.8 * k, .5 + 3.2 * k - 4.4 * k * k)), (300 * k, 200 * k * (i * 2 - 1), 90 * k)) for i in range(2)]
        [at(use(f"brow{i}"), o + V(((i * 2 - 1) * (.25 + .9 * min(k, .5)) + .9 * k + .16 * sin(k * 9 + i), -.5 * k, max(.12, .1 + 2.6 * min(k, .3) - 1.7 * max(0, k - .3)))), (0, 30 * sin(k * 8 + i * 2), 0)) for i in range(2)]
    cu(t, T, *SPOT, d=5.6, lens=40, a=30, push_=.4, shake=.03 if ts < t < ts + .2 else .012)
@shot("a67_brows", 65.90, "field")
def _(t, T):
    gary(t, -30, 8, (0, 22, 0), chew=0); bpy.context.view_layer.update(); e = use("brow0"); e.matrix_world = G.head.matrix_world @ Matrix.Translation(BROW) @ Euler((0, rad(9), 0)).to_matrix().to_4x4() @ Matrix.Scale(1.45, 4)  # one eyebrow lands under Gary's nose: a moustache
    h = G.eyes(); push(t, T, (h.x - .8, h.y - 4.6, h.z - .2), (h.x - .7, h.y - 4.0, h.z - .2), (h.x, h.y + .2, h.z - .35), 44)
@shot("a68_thu", 66.82, "field")
def _(t, T):
    gary(t, -24, 4, (-6, 10, 4), smile=1, ears=1); board("200", "THU"); R["cam"].data.dof.aperture_fstop = 5.6
    push(t, T, (1.2, -10.4, 5.0), (1.0, -9.6, 5.2), (-.4, 5, 6.9), 30)
@shot("a69_200", 67.82, "field")
def _(t, T): board("200", "THU"); r = mx(t, -3.0, 3.0, 20, dict(head=(-10, 26, 0)), "sad+nb"); splat(r, 2); push(t, T, (-2.2, -6.4, 5.2), (-2.1, -5.2, 5.3), (-2.0, 6.8, 7.3), 30); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a70_zero", 69.02, "field")
def _(t, T): two(t, "sad+nb", dict(head=(4, -30, 0)), 12, n=4, rot=40); cu(t, T, *SPOT, d=4.6, lens=42, a=26, push_=.3)
@shot("a71_hold", 69.92, "field")
def _(t, T): r = two(t, "wide+nb", dict(head=(-6, 0, 2 * sin(t * 36)), aL=(34, 24, 0), aR=(34, 24, 0)), 40, n=4, rot=54); stick("sweat", r, (0, 0, 0)); cu(t, T, *SPOT, d=3.7, lens=42, a=32, push_=.4)
@shot("a72_minute", 70.98, "field")
def _(t, T):
    k = ez(t / .5); r = two(t, [(0, "wide+nb"), (.55, "awe+nb")], dict(head=(-6, 0, 0), aL=(128, 34, 0), aR=(20, 12, 0)), 12, n=4, rot=54); h = r.hand("L"); at(use("watch"), (h.x + .1, h.y - .3, h.z + .5), (0, 0, 30), .62); X["whand"].rotation_euler = (0, rad(46 * (1 - k)), 0)
    cu(t, T, *SPOT, d=6.6, lens=40, a=30, push_=.4, tx=-1.1, tz=.5)
@shot("a73_proud", 71.90, "field")
def _(t, T): k = ez(t / .5); gary(t, -20, 6, (-4 * k, 14, 7 * k), smile=1, ears=k, chew=.3); h = G.eyes(); push(t, T, (h.x - .6, h.y - 5.4, h.z - .3), (h.x - .5, h.y - 4.7, h.z - .2), (h.x, h.y + .3, h.z - .5), 44)
@shot("a74_spat3", 73.00, "field")
def _(t, T): two(t, [(0, "awe+nb"), (.37, "strain+nb"), (.68, "neutral+nb")], dict(head=(-6, 0, 0)), 38, ts=.2, n=3, rot=58); cu(t, T, *SPOT, d=5.0, lens=40, a=28, push_=.3, tx=.3)
# ================================================================= FRIDAY NIGHT
@shot("a75_friday", 73.88, "gym", "gym")
def _(t, T): crowd(t); folks(t); seated(t, dict(head=(-4, 20 * sin(t * 2.4), 0)), "happy"); push(t, T, (-13, 5.5, 11.5), (-10, 4.0, 9.0), (1.5, -16, 2.6), 24, tg2=(0, -14, 2.8)); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a76_seat", 75.38, "gym", "gym")
def _(t, T):
    crowd(t, rows=4); r = seated(t, dict(aR=(128, 12, 0), aL=(30, 8, 0), head=(-4, 0, 4)), "happy"); h = r.hand("R"); at(use("card"), (h.x - .1, h.y + .12, h.z + .5), (0, 0, 180 + 8 * sin(t * 6)), .9)
    cu(t, T, *MAXSEAT, MZ, d=6.3, lens=38, a=186, push_=-.4, tx=1.05, h=4.5)
@shot("a77_first", 76.36, "gym", "gym")
def _(t, T): crowd(t, rows=3); seated(t, dict(head=(-4, 0, 5), aL=(70, 30, 0), aR=(70, 30, 0)), "grin"); cu(t, T, *MAXSEAT, MZ, d=3.9, lens=42, a=168, push_=.3)
STAGE_EXP = -1.0  # whoever stands on the stage faces the house lights: one stop down keeps skin peach instead of burning to pale yellow
def stage(t, face="neutral", pose=None, x=P1[0], y=P1[1], rot=0, wand="L", lid=0, **k): X["lid"].rotation_euler = (rad(-lid), 0, 0); sc.view_settings.exposure = STAGE_EXP; return pp(t, x, y, rot, pose, face, wand, z=SZ, **k)
@shot("a78_saw", 77.12, "gym", "gym")
def _(t, T): stage(t, [(0, "neutral"), (.4, "awe")], dict(head=(10, -16, 0), aL=(30, 10, 0)), -1.5, 4.5); push(t, T, (-2.2, -6.6, 4.5), (-2.1, -5.6, 4.6), (-1.5, 4.5, 5.6), 50)
@shot("a79_smiled", 78.08, "gym", "gym")
def _(t, T): stage(t, "happy", dict(head=(8, -8, 4), aL=(40, 20, 0), aR=(40, 20, 0)), -1.5, 4.5); cu(t, T, -1.5, 4.5, SZ, .72, d=3.9, lens=42, a=-6, push_=.4, dz=-.3)
@shot("a80_wand", 79.12, "gym", "gym")
def _(t, T):
    k = max(0, t - .12); r = stage(t, [(0, "happy"), (.45, "awe"), (.78, "worried")], [(0, dict(aL=(40, 20, 0), aR=(40, 20, 0), head=(8, -8, 0))), (.5, dict(aL=(30, 30, 0), aR=(20, 10, 0), head=(8, -8, 0))), (.8, dict(aL=(50, 20, 0), aR=(20, 10, 0), head=(16, 18, 0), lean=(8, 0, 0)))], -1.5, 4.5, wand=None if k > 0 else "L")
    if k > 0: z = max(0, 2.3 - 9 * k * k) if k < .5 else .5 * abs(sin((k - .5) * 9)) * math.exp(-(k - .5) * 5); at(use("wand"), (-.2 + .9 * min(k, .9), 4.0 - .4 * k, SZ + .07 + z), (0, 90, 30 + 500 * min(k, .8)))  # it slips, bounces, rolls
    push(t, T, (-.2, -5.6, 3.9), (-.4, -4.8, 4.0), (-1.0, 4.4, 4.4), 34); R["cam"].data.dof.aperture_fstop = 2.8
@shot("a81_big", 80.14, "gym", "gym")
def _(t, T):
    k = back((t - .2) / .35); crowd(t, rows=1); folks(t); seated(t, None, "happy"); stage(t, [(0, "smile"), (.3, "grin")], dict(aL=(30 + 60 * k, 60 * k, 0), aR=(30 + 110 * k, 30, 0), head=(-4, 10, 0)), wand="R")
    push(t, T, (1.2, -14.5, 6.6), (1.6, -13.0, 6.4), (3.0, 5, 7.0), 30); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a82_box", 81.32, "gym", "gym")
def _(t, T): k = ez(t / .4); stage(t, "grin", dict(aL=(96, 30, 0), head=(4, 26, 0)), 1.5, 5.6, 24, None, lid=104 * k); push(t, T, (5.6, -3.6, 9.0), (5.3, -2.8, 8.7), (3.1, 5.4, 4.7), 30); R["cam"].data.dof.aperture_fstop = 4
def taps(t, times): return max([0] + [max(0, 1 - abs(t - q) / .09) for q in times])
@shot("a83_taps", 82.20, "gym", "gym")
def _(t, T): k = taps(t, (.2, .5, .8)); stage(t, "determined", dict(aL=(98 - 14 * k, 26, 0), head=(8, 12, 0), lean=(4, 0, 0)), rot=30); X["lid"].location.z = 2.32 - .03 * k; push(t, T, (3.0, -4.4, 5.3), (3.1, -3.6, 5.3), (3.3, 5.3, 4.9), 36)
@shot("a84_opened", 83.32, "gym", "gym")
def _(t, T): k = ez(t / .3); stage(t, [(0, "smile"), (.45, "neutral+d")], dict(aL=(60 + 30 * k, 30, 0), head=(8 + 8 * k, 16, 0), lean=(4 + 6 * k, 0, 0)), rot=40, wand="R", lid=100 * k); push(t, T, (5.6, -3.6, 4.4), (5.4, -3.0, 4.5), (3.6, 5.4, 5.1), 36)
def peek(t, face, lid=100): return stage(t, face, dict(aL=(100, 30, 0), aR=(92, 20, 0), head=(14, 0, 0), lean=(14, 0, 0)), 1.9, 5.4, 90, "R", lid)
@shot("a85_nothing", 83.96, "gym", "gym")
def _(t, T): peek(t, "worried+d"); push(t, T, (9.4, 4.4, 6.0), (9.1, 4.4, 5.95), (3.4, 5.4, 5.45), 40); R["cam"].data.dof.aperture_fstop = 4
@shot("a86_again", 84.36, "gym", "gym")
def _(t, T):
    k = taps(t, (.22, .36, .5)); o = ez((t - .64) / .16); r = stage(t, "worried", dict(aL=(98 - 14 * k, 26, 0), head=(8, 12, 0), lean=(4, 0, 0)), rot=30, lid=100 * (1 - ez(t / .12)) + 100 * o); stick("sweat", r, (0, 0, 0))
    push(t, T, (3.3, -2.6, 5.5), (3.3, -2.0, 5.5), (3.3, 5.3, 5.0), 40)
@shot("a87_nothing2", 85.20, "gym", "gym")
def _(t, T): peek(t, "sad+d"); push(t, T, (8.2, 4.5, 5.9), (7.8, 4.5, 5.9), (3.0, 5.4, 5.75), 46); R["cam"].data.dof.aperture_fstop = 2.8
@shot("a88_quiet", 85.64, "gym", "gym")
def _(t, T): crowd(t, "quiet"); folks(t, "quiet"); seated(t, dict(head=(-4, 0, 0)), "worried"); push(t, T, (3.4, 3.4, 8.2), (2.9, 2.2, 7.6), (-1.2, -15, 2.6), 28); R["cam"].data.dof.aperture_fstop = 5.6
@shot("a89_laughed", 86.88, "gym", "gym")
def _(t, T): crowd(t, "quiet", laugh=True, rows=4); folks(t, "quiet"); cu(t, T, *LAUGH, 1.6 - 1.5 * .85, .85, d=5.0, lens=42, a=188, push_=.6)
@shot("a90_looked", 87.64, "gym", "gym")
def _(t, T): stage(t, [(0, "sad"), (.3, "sad+tear")], dict(head=(10, -22, 0), aL=(10, 8, 0))); cu(t, T, *P1, SZ, .72, d=4.0, lens=44, a=-14, push_=.3, dz=-.4)
@shot("a91_feltit", 88.32, "gym", "gym")
def _(t, T): crowd(t, "quiet", rows=3); seated(t, dict(head=(-6, 0, 2.2 * sin(t * 30) if t > .78 else 0)), [(0, "worried"), (.78, "tickle")]); cu(t, T, *MAXSEAT, MZ, d=4.5, lens=42, a=174, push_=.5)
@shot("a92_tickle", 89.62, "gym", "gym")
def _(t, T): crowd(t, "quiet", rows=2); seated(t, dict(head=(-8 - 14 * ez(t / .5), 0, 2.4 * sin(t * 30)), lean=(-4, 0, 0)), "tickle", live=False); cu(t, T, *MAXSEAT, MZ, d=2.9, lens=44, a=188, push_=.3, h=4.6, shake=.02)
@shot("a93_ifclosed", 90.16, "gym", "gymif")
def _(t, T):
    crowd(t, "quiet", rows=3); folks(t, "quiet"); sn("max", *MAXSEAT, 180, t, .78, dict(MSIT, aL=(46, 8, 0), aR=(46, 8, 0)), "tickle", 0, MZ, 1.1)
    push(t, T, (-.9, -1.2, 4.7), (-1.2, -1.9, 4.5), (-2.3, -7, 3.7), 34)
@shot("a94_onemore", 91.72, "gym", "gymif")
def _(t, T): crowd(t, "quiet", rows=4); folks(t, "quiet"); push(t, T, (-3.4, -1.6, 4.0), (-3.0, -3.2, 3.6), (-2.3, -7.5, 2.9), 40)
@shot("a95_looked", 92.86, "gym", "gym")
def _(t, T):
    crowd(t, "quiet", rows=4); folks(t, "quiet"); r = seated(t, dict(head=(-6, -20 * ez(t / .4), 0), lean=(-3, 0, 0)), [(0, "tickle"), (.35, "determined")], live=False); X["lid"].rotation_euler = (0, 0, 0)
    push(t, T, (7.6, 9.6, 6.6), (7.2, 9.0, 6.4), (-.6, -3.6, 3.6), 50); R["cam"].data.dof.aperture_fstop = 5.6  # over the box at Max: no sight line here, it would run straight at the lens and across his face
shot("a00_hook", 94.22, "gym", "gym")(hook)
@shot("a96_burning", 95.30, "gym", "gym")
def _(t, T): crowd(t, "quiet", rows=2); seated(t, dict(head=(-5, 0, 2.6 * sin(t * 40)), lean=(-3, 0, 0), aL=(52, 12, 0), aR=(52, 12, 0)), "wide+tear", live=False); X["key"] = 1.6; cu(t, T, *MAXSEAT, MZ, d=2.5, lens=46, a=180, push_=.25, h=4.66, shake=.025)
@shot("a97_achoo", 95.82, "gym", "gym")
def _(t, T):
    crowd(t, "gasp", rows=3); folks(t, "gasp"); sn("max", *MAXSEAT, 180, t, .2, dict(MSIT, aL=(52, 12, 0), aR=(52, 12, 0), head=(-5, 0, 0)), "wide", 0, MZ, 1.5, "achoo2", "wide"); X["key"] = 1.6
    cu(t, T, *MAXSEAT, MZ, d=5.2, lens=36, a=188, push_=-.6, shake=.05 if .18 < t < .45 else .015)
# ================================================================= INSIDE THE BOX
def inbox(t, face, lit=0):
    r = mx(t, -.6, .3, 6, dict(lL=(-88, 4, 0), lR=(-88, 4, 0), aL=(26, -26, 0), aR=(26, -26, 0), head=(4, 0, -8), lean=(4, 0, 4)), face, z=-1.72)  # kneeling: the legs are folded away behind him; X["slit"].hide_render = not lit; X["slitlight"].data.energy = 260 * lit; return r
@shot("a98_dark", 96.48, "box", "box")
def _(t, T): inbox(t, [(0, "wide"), (.5, "awe")]); X["key"] = 1.5; X["rimk"] = .7; cu(t, T, -.6, .3, -1.72, .88, d=4.3, lens=36, a=4, push_=.4, h=4.3)
@shot("a99_rabbit", 97.36, "box", "box")
def _(t, T):
    k = ez(t / .3); inbox(t, [(0, "awe"), (.3, "neutral+r"), (.7, "worried")], k); e = at(use("rabbit"), (.85, 1.3, 1.75), (0, 0, -24), 1.0); [setattr(q, "rotation_euler", (rad(-8 + 10 * sin(t * 13 + sx)), rad(sx * 8), 0)) for q, sx in X["rear"]]; at(use("carrots"), (1.75, 1.2, 1.77), (0, 0, 30))
    X["key"] = 1.0 + 1.6 * k; X["rimk"] = 1.6; push(t, T, (.2, -4.5, 2.2), (.12, -4.1, 2.15), (.05, .5, 2.0), 32)
@shot("b00_lid", 98.32, "lid", "lid")
def _(t, T):
    k = ez((t - .12) / .42); X["lid2"].rotation_euler = (rad(-112 * k), 0, 0); act("pip", 0, -2.3, 180, t, dict(lean=(52, 0, 0), head=(32, 0, 3 * sin(t * 5)), aL=(84, 14, 0), aR=(84, 14, 0)), [(0, "awe"), (.75, "happy")], z=1.6)
    cam(t, [(0, (0, .2, .5), (0, -.42, 4.1), 24), (T, (0, .1, 1.0), (0, -.5, 4.1), 24)], shake=.01); X["key"] = 1.3 * k; R["cam"].data.dof.aperture_fstop = 5.6; sc.view_settings.exposure = -2.2 * (1 - k)
# ================================================================= THE BEST TRICK ANYBODY HAD EVER SEEN
@shot("b01_crazy", 99.70, "gym", "gym")
def _(t, T): crowd(t, "cheer"); folks(t, "cheer"); confetti(t, 0, -14, 15, 22, 14); push(t, T, (-3, 3.6, 8.6), (-2, 2.2, 7.8), (0, -15, 3.4), 26, shake=.03); R["cam"].data.dof.aperture_fstop = 5.6
def duo(t, fm="happy", fp="happy", pm=None, ppose=None, mrot=-12, prot=12):  # Max and Pip side by side at the front of the stage, the open box behind them
    X["lid"].rotation_euler = (rad(-104), 0, 0); sc.view_settings.exposure = STAGE_EXP; at(use("rabbit"), (PBX - .5, PBY - .9, SZ + 2.32), (0, 0, -20)); return mx(t, 3.3, 3.0, mrot, pm, fm, z=SZ), pp(t, -.2, 3.0, prot, ppose, fp, z=SZ)
@shot("b02_best", 101.00, "gym", "gym")
def _(t, T):
    k = back(t / .3); j = ez((t - .8) / .45); X["lid"].rotation_euler = (rad(-104), 0, 0); sc.view_settings.exposure = STAGE_EXP; confetti(t, 2, 4, 14, 9, 5); x, y = PBX + (3.3 - PBX) * j, PBY + (3.0 - PBY) * j; z = SZ + .42 * (1 - j) - 1.6 * (1 - k) + 2.6 * sin(math.pi * j)  # he pops up out of the box, then jumps down beside Pip
    mx(t, x, y, -12, dict(aL=(160, 18, 0), aR=(160, 18, 0), head=(-8, 0, 0), lL=(20 * sin(math.pi * j), 8, 0), lR=(-16 * sin(math.pi * j), 8, 0)), "happy", z=z, live=False); b = .5 * abs(sin(t * 8)); pp(t, -.2, 3.0, 20, dict(aL=(160, 20, 0), aR=(160, 20, 0), head=(-8, 20, 0)), "happy", z=SZ + b, live=False)
    at(use("rabbit"), (PBX - .5, PBY - .9, SZ + 2.32), (0, 0, -20)); push(t, T, (1.8, -8.6, 5.4), (1.9, -7.6, 5.5), (1.9, 4.4, 6.0), 32); R["cam"].data.dof.aperture_fstop = 4
def hug(t, fm="smile", fp="happy+tear", k=1.0):
    """Pip grabs Max (a marked hug: they touch). Max still faces the house; Pip tucks in sideways against his chest with his face turned out to us, near arm across Max's tummy; Max's arms fold round him"""
    X["lid"].rotation_euler = (rad(-104), 0, 0); sc.view_settings.exposure = STAGE_EXP; at(use("rabbit"), (PBX - .5, PBY - .9, SZ + 2.32), (0, 0, -20))
    m = mx(t, 3.3, 3.0, -8 * k, dict(lean=(5 * k, 0, 0), head=(12 * k, -22 * k, 6 * k), aR=(8 + 44 * k, 8 + 8 * k, 0), aL=(8 + 52 * k, 8 - 46 * k, 0)), fm, z=SZ, live=False)
    p = pp(t, -.2 + 2.05 * k, 3.0 - .9 * k, 75 * k, dict(lean=(9 * k, 0, 0), head=(-2, -58 * k, 5 * k), aL=(74 * k, 6, 0), aR=(76 * k, 4, 0)), fp, z=SZ, live=False); return m, p
@shot("b03_grab", 102.52, "gym", "gym")
def _(t, T): k = ez(t / .34); hug(t, [(0, "happy"), (.3, "smile")], [(0, "happy"), (.3, "happy+tear")], k); push(t, T, (2.2, -6.2, 5.3), (2.3, -5.5, 5.4), (2.35, 3.0, 5.7), 34)
@shot("b04_bless", 103.14, "gym", "gym")
def _(t, T): hug(t); push(t, T, (2.5, -4.6, 6.2), (2.6, -3.9, 6.25), (2.7, 2.6, 6.1), 44)
@shot("b05_here", 104.38, "gym", "gym")
def _(t, T): hug(t, [(0, "smile"), (.4, "smile+tear")]); cu(t, T, 3.3, 3.0, SZ, .88, d=4.8, lens=44, a=-6, push_=.35, tx=.3)
@shot("b06_else", 105.68, "gym", "gym")
def _(t, T):
    crowd(t, "cheer", rows=4); act("maxmom", *MOMSEAT, 180, t, dict(MSIT, aL=(42, 6, 0), aR=(42, 6, 0), head=(0, 30, 0)), [(0, "happy"), (.95, "neutral+r")], z=.1)
    sn("maxdad", DADSEAT[0], DADSEAT[1] + 1.5, 180, t, .85, dict(aL=(150, 16, 0), aR=(150, 16, 0)), "happy", 0, 0, 1.1); push(t, T, (-6.7, 2.6, 4.9), (-6.5, 1.8, 4.7), (-6.8, -7, 3.9), 28)  # ...and Dad is gone again
@shot("b07_showup", 107.42, "gym", "gym")
def _(t, T):
    b = ez((t - .35) / .4); duo(t, "happy", "happy", dict(aL=(20 + 130 * (1 - b), 20, 0), aR=(160 - 150 * b, 20, 0), lean=(26 * b, 0, 0), head=(10 * b, 0, 0)), dict(aL=(160 - 150 * b, 20, 0), aR=(20 + 130 * (1 - b), 20, 0), lean=(26 * b, 0, 0), head=(10 * b, 0, 0)), 0, 0)
    confetti(t, 2, 3, 14, 9, 5); push(t, T, (1.4, -7.6, 4.4), (1.5, -6.8, 4.5), (1.55, 3.0, 5.5), 34); R["cam"].data.dof.aperture_fstop = 4
@shot("b08_next", 108.52, "gym", "gym")
def _(t, T): duo(t, [(0, "smile"), (.4, "sly")], "smile", dict(aR=(88, -8, 0), head=(-2, 0, -5), lean=(4, 0, 0)), dict(head=(-10, 24, 0))); cu(t, T, 3.3, 3.0, SZ, .88, d=5.2, lens=40, a=6, push_=.4, dz=.3)
@shot("b09_keep", 109.60, "gym", "gym")
def _(t, T): duo(t, "wide", "smile", dict(head=(-4, 0, 0), aL=(70, 34, 0), aR=(70, 34, 0))); cu(t, T, 3.3, 3.0, SZ, .88, d=3.5, lens=42, a=-4, push_=.3)
shot("a00_hook", 110.34, "gym", "gym")(hook)
