"""In This Town, Two Giants Knock on New Year's. Pick the Wrong One...: shot generator -> roblox-shorts/render/shots/giants/*.json
+ shots/edit_giants.json.

Regenerate (from roblox-shorts/render): python3 shots/giants_src/make_giants.py && python3 continuity.py shots/giants --write
(then python3 qc_check.py shots/giants). gw.json here = the Scribe words of the approved narration (Adam, 101.8 s, not
re-voiced) aligned to the script lines of studio/scripts/2026-12-22/hit_scripts_v3.md, Script 2 (captions keep Scribe's
"31st", "12:31", "1st").

Built like Frost Man / Lightest House (the same faces / feet / camera / edit code). Cast: the narrator "I" is cast v2 Zack
(never named), Grandpa (Frost Man's Grandpa wearing Kai's black puffer with the orange stripes: the shared jacket),
the baker (gus + chef hat), Mr. Fig (grandpa, from Lightest House), the mayor (booed_man in a navy coat + chain), the CAKE
GIANT (giants/cake_giant at scale 6.5: party tux, shiny party hat + rainbow wig, a bus-sized cake, NO SHADOW) who is the
Old Year in a costume (giants/old_year: bald, wrinkly, tired), and the BLANKET GIANT (giants/blanket_giant: hooded gray
blanket, a broom, duck socks under the hem) who is a giant baby (giants/baby_new: diaper, a sash reading NEW).
Place: lightest/town (the same snowy street, New Year's Eve, xmas_night) with the town gate (giants/gate) across the
road at its east end (x 86): the town on the -x side, the giants outside. g(u, v, y): u = right as seen from the town
looking at the gate (+z), v = metres from the gate into the town (-x). Our living room is house/living.
Owner rules: hook frame (0-1.0 s: the gate under fireworks, cake giant left, blanket giant right, the kid between them
with his hand on the gate lock, "WHICH ONE?", slow push-in) and the last shot lands on the same camera (loop); cuts
every ~1-1.5 s, fast cuts on the three "Pick the nice one" faces; mouths move on 4 shots only (the baker's line,
Grandpa's "Look closer", the mayor's "grounded", the Old Year's whisper); a body width of air between characters;
whips / shakes on the BOOMs, the knock, the blanket falling and the hat sliding; dissolves at place changes; the 3 fair
clues (no shadow, candles 12 31, duck socks) planted in the arrival shots and paid off when said; Easter eggs in
shots/giants/EASTER_EGGS.md. Shot names start with 't'.
"""
import copy
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RENDER = os.path.dirname(os.path.dirname(HERE))  # roblox-shorts/render
OUT = f'{RENDER}/shots/giants'
W = json.load(open(f'{HERE}/gw.json'))
WORDS = [w for w in W['words'] if w.get('type', 'word') == 'word']
LINES = {l['line']: l for l in W['lines']}
IDX = {**json.load(open(f'{RENDER}/assets/cast/index.json')), **json.load(open(f'{RENDER}/assets/cast/v2/index.json')),
       **json.load(open(f'{RENDER}/assets/frost/cast.json')), **json.load(open(f'{RENDER}/assets/giants/cast.json'))}
BODIES = [f'cast/crowd_{i:02d}' for i in range(1, 13) if i not in (1, 11)]  # no headphones (owner)
FPS = 30
HANDLE = 0.3
END = 101.799
TAIL = 0.0           # "...it's my turn again, because" runs straight back into "In this town" (loop)
AD = 1.1             # grown-ups
GS = 6.0             # the giants

def wt(word, line, k=0):
    word = re.sub(r'[^a-z0-9]', '', word.lower())
    ws = [w for w in WORDS if w['line'] == line and re.sub(r'[^a-z0-9]', '', w['text'].lower()) == word]
    return ws[k]['start']


def c(word, line, k=0, dt=-0.08):
    return round(wt(word, line, k) + dt, 3)



CUTS = [
    # 0: hook frame; the town at midnight on New Year's Eve; two giants knock on the town gate; one kid picks
    # cold open (owner rule, Dec 23): three flash-forward shots from the climax under line 0, then a whip back on "knock"
    ('ta01_hook', 0.0), ('ta02_ffchant', c('on', 0)), ('ta03_fflock', c('eve', 0)), ('ta04_knock', c('knock', 0)),
    ('ta05_kid', c('and', 0)), ('ta06_which', c('which', 0)),
    # 1: one of them is the New Year, the other one is a fake
    ('tb01_newyear', c('one', 1)), ('tb02_fake', c('the', 1, 1)),
    # 2: pick the real one, the calendar flips; pick the fake, December 31st forever
    ('tc01_real', c('pick', 2)), ('tc02_fake', c('pick', 2, 1)), ('tc03_forever', c('december', 2)),
    # 3: no birthdays, no summer, the same day over and over
    ('td01_bday', c('no', 3)), ('td02_summer', c('no', 3, 1)), ('td03_same', c('the', 3)),
    # 4: Grandpa: one year we almost picked wrong; leftover party snacks for a month
    ('te01_grandpa', c('grandpa', 4)), ('te02_almost', c('we', 4)), ('te03_snacks', c('and', 4)), ('te04_month', c('snacks', 4)),
    # 5-6: this year the kid who picks is me; everybody told me what to do
    ('tf01_thisyear', c('and', 5)), ('tf02_me', c('the', 5)), ('tg01_everybody', c('everybody', 6)),
    # 7: the baker / Mr. Fig / the mayor: "Pick the nice one" (fast cuts on the three faces); grounded; not even my dad
    ('th01_baker', c('the', 7)), ('th02_nice', c('pick', 7)), ('th03_fig', c('mr', 7)), ('th04_nice', c('pick', 7, 1)),
    ('th05_mayor', c('the', 7, 3)), ('th06_nice', c('pick', 7, 2)), ('th07_grounded', c('or', 7)), ('th08_dad', c('hes', 7)),
    # 8: my grandpa just said, "Look closer."
    ('ti01_grandpa', c('my', 8)), ('ti02_closer', c('look', 8)),
    # 9: five minutes to midnight; the ground shook; Boom, boom
    ('tj01_five', c('at', 9)), ('tj02_shook', c('the', 9)), ('tj03_boom', c('boom', 9, 0, -0.1)),
    # 10: the first giant was amazing: the party hat, the smile, the bus-sized cake, the sparklers (clues: no shadow, 12 31)
    ('tk01_first', c('the', 10)), ('tk02_hat', c('a', 10)), ('tk03_smile', c('a', 10, 1)), ('tk04_cake', c('and', 10)),
    ('tk05_sparklers', c('covered', 10)),
    # 11: cotton candy; he waved at me; he already knew my name
    ('tl01_smelled', c('he', 11)), ('tl02_waved', c('he', 11, 1)), ('tl03_name', c('already', 11)),
    # 12: the second giant: an old gray blanket (clue: duck socks), the hood, a broom, not one word, a grunt
    ('tm01_second', c('the', 12)), ('tm02_blanket', c('he', 12)), ('tm03_hood', c('blanket', 12)), ('tm04_broom', c('holding', 12)),
    ('tm05_word', c('he', 12, 1)), ('tm06_grunt', c('he', 12, 2)),
    # 13-14: the whole town chanting Cake; honestly I really wanted that cake
    ('tn01_chant', c('the', 13)), ('tn02_cake', c('cake', 13)), ('to01_honest', c('and', 14)), ('to02_cake', c('wanted', 14)),
    # 15-17: I walked up to the gate, hand on the lock; one minute to midnight; Grandpa's words; Look closer; so I did
    ('tp01_walk', c('i', 15)), ('tp02_lock', c('hand', 15)), ('tq01_minute', c('one', 16)), ('tq02_words', c('and', 16)),
    ('tq03_closer', c('look', 16)), ('tr01_did', c('so', 17)),
    # 18: fireworks; every single person had a shadow; except the cake giant
    ('ts01_fireworks', c('the', 18)), ('ts02_shadow', c('and', 18)), ('ts03_had', c('had', 18)), ('ts04_except', c('except', 18)),
    # 19: his candles didn't say Happy New Year; they said 12:31
    ('tt01_candles', c('his', 19)), ('tt02_1231', c('they', 19)),
    # 20: under the gray blanket; tiny socks; little ducks
    ('tu01_under', c('and', 20)), ('tu02_socks', c('giant', 20)), ('tu03_ducks', c('with', 20)),
    # 21: ten seconds left; the whole town chanting Cake (the orange gi guy gets bowled over)
    ('tv01_ten', c('ten', 21)), ('tv02_chant', c('the', 21)),
    # 22: I opened the gate. For the blanket giant. (the either/or card)
    ('tw01_opened', c('i', 22)), ('tw02_for', c('for', 22)),
    # 23-24: everybody gasped; somebody dropped a trumpet; three, two, one
    ('tx01_gasp', c('everybody', 23)), ('tx02_trumpet', c('somebody', 23)), ('ty01_count', c('three', 24)),
    # 25: the blanket fell off: a baby; a giant baby in a diaper; a little sash that said "New"
    ('tz01_fell', c('the', 25)), ('tz02_baby', c('and', 25)), ('tz03_giantbaby', c('a', 25, 1)), ('tz04_diaper', c('diaper', 25)),
    ('tz05_sash', c('sash', 25)),
    # 26: he swung his broom; the old year swept away like dust; the calendar flipped; January 1st
    ('ua01_swung', c('he', 26)), ('ua02_swept', c('and', 26)), ('ua03_dust', c('like', 26)), ('ua04_flipped', c('the', 26, 1)),
    ('ua05_jan1', c('january', 26)),
    # 27: the cake giant's party hat slid off; underneath he was old; wrinkly, tired; the Old Year in a costume
    ('ub01_hat', c('then', 27)), ('ub02_slid', c('slid', 27)), ('ub03_old', c('underneath', 27)), ('ub04_wrinkly', c('wrinkly', 27)),
    ('ub05_costume', c('it', 27)),
    # 28: he looked down at me and whispered, "I just wanted one more day."
    ('uc01_looked', c('he', 28)), ('uc02_whisper', c('i', 28)),
    # 29: half the town still says I should have picked the cake
    ('ud01_half', c('half', 29)), ('ud02_cake', c('i', 29)),
    # 30: next year, when the knocking starts, it's my turn again. Because (-> the hook frame)
    ('ue01_next', c('and', 30)), ('ue02_turn', c('its', 30)), ('ue03_loop', c('again', 30, 0, 0.1)),
]
TIMES = {}
for i, (nm, t0) in enumerate(CUTS):
    TIMES[nm] = (round(t0, 3), round(CUTS[i + 1][1], 3) if i + 1 < len(CUTS) else END)


# ------------------------------------------------------------------ actors
def actor(cid, pos, rotY=0, **kw):
    e = IDX[cid]
    aid = kw.pop('id', cid)
    a = dict(id=aid, asset=e['asset'], wear=copy.deepcopy(e['wear']), pos=list(pos), rotY=rotY, blink=True, idle=1.0)
    a.update(kw)
    a.setdefault('poses', [dict(t=0, pose='stand')])
    return a


def extra(i, pos, rotY=0, pose='stand', face='happy', seed=0, **kw):
    a = dict(id=kw.pop('id', f'x{seed}_{i}'), asset=BODIES[(i * 7 + seed) % len(BODIES)], pos=list(pos), rotY=rotY,
             poses=[dict(t=0, pose=pose)], faces=[dict(t=0, face=face)], blink=True, idle=1.0, phase=((i * 0.37 + seed * 0.11) % 1))
    a.update(kw)
    return a


def crowd(seed, n, area, face, poses, faces, avoid=(), pitch=-4, **kw):
    cr = dict(seed=seed, n=n, area=list(area), face=list(face), poses=list(poses), faces=list(faces), pitch=pitch, bodies=BODIES,
              spacing=3.6, avoid=[list(a) for a in avoid], scale=[0.95, 1.1])
    cr.update(kw)
    return cr


# ------------------------------------------------------------------ camera
def cam(t, eye, tgt, fov=42, **kw):
    k = dict(t=round(t, 3), pos=[round(v, 2) for v in eye], target=[round(v, 2) for v in tgt], fov=fov, roll=0)
    k.update(kw)
    return k


def push(T, eye, tgt, fov=42, d=1.0, side=0.0, rise=0.0, ease='inOutSine'):
    v = [tgt[i] - eye[i] for i in range(3)]
    L = math.sqrt(sum(x * x for x in v)) or 1
    u = [x / L for x in v]
    sx, sz = -u[2], u[0]
    e2 = [eye[0] + u[0] * d + sx * side, eye[1] + u[1] * d + rise, eye[2] + u[2] * d + sz * side]
    t2 = [tgt[0] + sx * side, tgt[1] + rise, tgt[2] + sz * side]
    return [cam(0, eye, tgt, fov), cam(T, e2, t2, fov, ease=ease)]


HAND_MIN = 0.28      # handheld floor (0.6 = the stage default)
CAM_LOCKED = ('ta01_hook', 'ta02_ffchant', 'ta03_fflock', 'ue03_loop')


def roll_(keys, r0, r1):
    """A slight dutch tilt that settles (or grows) over the shot."""
    keys[0]['roll'], keys[-1]['roll'] = r0, r1
    return keys


def on(who, T, yaw, dist=5.6, fov=40, dy=-0.6, push_=0.6, yaw2=None, pitch=None, ox=0.0):
    p = pitch if pitch is not None else round(math.degrees(math.atan2(-dy, dist)), 2)
    p = max(-5.0, min(5.0, p)) if pitch is None else p
    return [dict(t=0, look=f'{who}.Head', off=[ox, dy, 0], orbit=[yaw, p, dist], fov=fov),
            dict(t=round(T, 3), look=f'{who}.Head', off=[ox, dy, 0], orbit=[yaw if yaw2 is None else yaw2, p, dist - push_], fov=fov, ease='inOutSine')]


def CU(who, T, yaw, **kw):
    kw.setdefault('dist', 5.4)
    kw.setdefault('dy', 0.3)
    kw.setdefault('push_', 0.5)
    return on(who, T, yaw, **kw)


def WU(who, T, yaw, **kw):
    """Waist-up: face AND outfit (owner, Dec 23)."""
    kw.setdefault('dist', 7.6)
    kw.setdefault('dy', -0.7)
    kw.setdefault('push_', 1.0)
    kw.setdefault('fov', 42)
    return on(who, T, yaw, **kw)


def MS(who, T, yaw, **kw):
    kw.setdefault('dist', 9.0)
    kw.setdefault('dy', -0.7)
    kw.setdefault('fov', 42)
    kw.setdefault('push_', 0.9)
    return on(who, T, yaw, **kw)


def face_to(a, b, off=0.0):
    return round(math.degrees(math.atan2(b[0] - a[0], b[2] - a[2])) + off, 1)


def turn3(pos, eye, at, a=50):
    """Yaw of someone at pos who looks towards `at` but keeps a 3/4 face to the camera at `eye` (a deg off the lens)."""
    base = face_to(pos, eye)
    w = (face_to(pos, at) - base + 180) % 360 - 180
    return round(base + max(-a, min(a, w)), 1)


def pitch_of(k):
    e, g = k['pos'], k['target']
    return math.degrees(math.atan2(e[1] - g[1], math.hypot(e[0] - g[0], e[2] - g[2])))


SHOTS = []


def shot(name, set_, light, close=False, **kw):
    t0, t1 = TIMES[name]
    d = dict(name=name, t0=t0, t1=t1, dur=round(t1 - t0, 3), set=set_, light=light, close=close, dirs={}, say=[])
    d.update(kw)
    d['T'] = round(d['dur'] + HANDLE + d.get('dur_extra', 0), 3)
    SHOTS.append(d)
    return d


def rel(d, t):
    return round(max(0.0, t - d['t0']), 3)


def R(d, word, line, k=0):
    return rel(d, wt(word, line, k))


# ------------------------------------------------------------------ props
def sparkle(t, pos, color='#ffffff', n=16, size=0.14, spread=0.8, life=0.8):
    return dict(t=round(t, 3), pos=[round(v, 3) for v in pos], color=color, n=n, size=size, spread=spread, life=life)


def P(id_, asset, pos, rot=(0, 0, 0), size=None, **kw):
    d = dict(id=id_, asset=asset, pos=[round(v, 3) for v in pos], rot=list(rot))
    if size:
        d['size'] = size
    d.update(kw)
    return d


def keyed(id_, asset, keys, size=None, **kw):
    ks = []
    for t, pos, rot in sorted(keys, key=lambda k: k[0]):
        k = dict(t=round(t, 3), pos=[round(v, 3) for v in pos])
        k['rot'] = [round(v, 2) for v in (rot if rot is not None else (ks[-1]['rot'] if ks else [0, 0, 0]))]
        if ks and abs(ks[-1]['t'] - k['t']) < 1e-4:
            ks[-1] = k
            continue
        ks.append(k)
    d = dict(id=id_, asset=asset, pos=ks[0]['pos'], rot=ks[0]['rot'], keys=ks)
    if size:
        d['size'] = size
    d.update(kw)
    return d


def walkto(a0, a1, t0, t1, yaw, yaw1=None):
    y1 = yaw if yaw1 is None else yaw1
    return [dict(t=-1, pos=list(a0), rotY=yaw), dict(t=round(t0, 3), pos=list(a0), rotY=yaw), dict(t=round(t1, 3), pos=list(a1), rotY=y1),
            dict(t=99, pos=list(a1), rotY=y1)]


def popout(a0, a1, t0, t1, yaw):
    """Parked under the floor until t0, then out of a doorway and away (nobody squeezes through the 2.4-stud frame on camera)."""
    under = [a0[0], -30.0, a0[2]]
    return [dict(t=-1, pos=under, rotY=yaw), dict(t=round(t0, 3), pos=list(a0), rotY=yaw, cut=True),
            dict(t=round(t1, 3), pos=list(a1), rotY=yaw), dict(t=99, pos=list(a1), rotY=yaw)]


def pivot(id_, keys):
    return keyed(id_, 'king/brick', keys, size=0.001)



# ------------------------------------------------------------------ the place
TOWN, LIV = 'lightest/town', 'house/living'
NIGHT = 'xmas_night'
GX, GZ = 86.0, 18.0                 # the gate's centre (across the road at the town's east end)
TO_GATE, TO_TOWN = 90, -90          # rotY: facing the gate from the town / facing the town (the giants)


def g(u, v, y=0.0):
    """Gate frame -> world: u = right as seen from the town looking at the gate, v = into the town from the gate."""
    return (round(GX - v, 3), round(y, 3), round(GZ + u, 3))


CG0, BG0 = g(-11.5, -28.0), g(11.5, -28.0)        # where the giants stand outside the gate
KID_LOCK = g(0.9, 1.7)                             # the kid beside the lock, facing -u (his right hand on it)
LOCK = g(-0.55, 0.8, 3.15)
FW_COLS = ['#ff4a6a', '#ffd34d', '#4ad0ff', '#7aff7a', '#ff9a3a', '#d48aff', '#ffffff']
GATE_L = [dict(pos=list(g(-10, 4.5, 9.0)), color='#ffc878', intensity=40, dist=26), dict(pos=list(g(10, 4.5, 9.0)), color='#ffc878', intensity=40, dist=26),
          dict(pos=list(g(0, 9.0, 6.0)), color='#ffd8a8', intensity=34, dist=18), dict(pos=list(g(0, -12, 40)), color='#c8a8ff', intensity=60, dist=70),
          dict(pos=list(g(-16, -6, 30)), color='#ffb8d8', intensity=40, dist=40), dict(pos=list(g(16, -6, 30)), color='#a8c8ff', intensity=40, dist=40),
          dict(pos=list(g(0, 30, 10)), color='#ffd08a', intensity=30, dist=30)]
LIV_L = [dict(pos=[0.0, 9.0, 2.0], color='#ffc878', intensity=30, dist=24), dict(pos=[-5.0, 2.5, -7.8], color='#ff9a40', intensity=26, dist=12),
         dict(pos=[5.0, 7.0, -8.0], color='#7a9aff', intensity=20, dist=16), dict(pos=[10.0, 6.0, -4.5], color='#ffd070', intensity=18, dist=12)]
LIV_PROPS = [P('fire', 'house/fire', (-5.0, 0.3, -9.0)), P('tree', 'house/tree_on_a', (10.5, 0.0, -5.5)), P('lamp', 'house/lampshade', (-12.8, 7.1, -4.2)),
             P('couch', 'house/couch', (5.0, 0.0, -7.6))]


def fireworks(T, centre, seed=0, n=4, span=(24, 10), big=1.0, t0=0.0):
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        t = t0 + (k + rnd.uniform(0.0, 0.7)) * max(0.2, (T - t0)) / n - 0.2
        pos = [centre[0] + rnd.uniform(-6, 6), centre[1] + rnd.uniform(-span[1], span[1]), centre[2] + rnd.uniform(-span[0], span[0])]
        col = FW_COLS[(seed + k) % len(FW_COLS)]
        out.append(dict(t=round(max(-0.3, t), 3), pos=[round(v, 2) for v in pos], color=col, n=46, size=1.3 * big, spread=10 * big, life=1.5))
        out.append(dict(t=round(max(-0.3, t) + 0.05, 3), pos=[round(v, 2) for v in pos], color='#ffffff', n=12, size=0.7 * big, spread=4 * big, life=0.9))
    return out


SKY = g(0, -40, 62)                 # fireworks over the gate, behind the giants (seen from the town)
SKY_IN = g(0, 40, 50)               # fireworks over the town (seen from outside)


def gate_props(cal='dec', leaves=0.0, lock=True, cat=True, ballot=True, extra=(), arch=True):
    out = [P('gate', 'giants/gate' if arch else 'giants/gate_open', g(0, 0), (0, -90, 0))]
    if arch:
        out.append(P('ban', 'giants/banner', g(0, 2.7, 20.3), (0, -90, 0)))
    else:                               # low hook camera: no arch beam, so nothing rides on it
        cal = cat = False
    if isinstance(leaves, list):        # keyed opening: [(t, angle)]
        out.append(keyed('lfL', 'giants/gate_leaf', [(t, g(-7, 0), (0, -90 + a, 0)) for t, a in leaves]))
        out.append(keyed('lfR', 'giants/gate_leaf', [(t, g(7, 0), (0, 90 - a, 0)) for t, a in leaves]))
    else:
        out += [P('lfL', 'giants/gate_leaf', g(-7, 0), (0, -90 + leaves, 0)), P('lfR', 'giants/gate_leaf', g(7, 0), (0, 90 - leaves, 0))]
    if cal:
        out.append(P('cal', 'giants/cal_dec31' if cal == 'dec' else 'giants/cal_jan1', g(0, 0, 22.15), (0, -90, 0)))
    if lock:
        out.append(P('lock', 'lightest/padlock', LOCK, (0, -90, 0)))
    if cat:
        out += [P('cat', 'frost/cat_band', g(4.6, 1.0, 22.32), (0, -70, 0), size=1.4), P('cathat', 'giants/cat_hat', g(4.62, 1.26, 24.45), (0, -70, 0), size=1.6)]
    if ballot:
        out.append(P('ballot', 'giants/ballot_box', g(-12.5, 7.0), (0, -90, 0)))
    out.extend(extra)
    return out


# ------------------------------------------------------------------ cast
def kid(pos, rotY=TO_GATE, **kw):
    return actor('zack', pos, rotY, **kw)


def grandpa(pos, rotY=TO_GATE, **kw):
    a = actor('grandpa_puff', pos, rotY, id='gpa', **kw)
    a['scale'] = AD
    return a


def baker(pos, rotY=TO_GATE, **kw):
    a = actor('gus', pos, rotY, id='baker', **kw)
    a['scale'] = AD
    a['wear'] = dict(a['wear'], top=dict(a['wear']['top'], color='#f6f2ea', shirt='#f6f2ea'), pants=dict(a['wear']['pants'], color='#e8e2d6'))
    a['props'] = a.get('props', []) + [dict(asset='lightest/chef_hat', on='Head', offset=[0, 0.75, 0], rot=[0, 0, 0], size=0.55)]
    return a


def fig(pos, rotY=TO_GATE, **kw):
    a = actor('grandpa', pos, rotY, id='fig', **kw)
    a['scale'] = AD
    return a


def mayor(pos, rotY=TO_GATE, **kw):
    a = actor('booed_man', pos, rotY, id='mayor', **kw)
    a['scale'] = AD
    a['wear'] = dict(a['wear'], top=dict(a['wear']['top'], color='#2a3a6a', cuff='#1f2c52', collar='#1f2c52'))
    a['props'] = a.get('props', []) + [dict(asset='lightest/mayor_chain', on='Torso', offset=[0, 0.35, 0.55], rot=[0, 0, 0])]
    return a


def ice_lady(pos=None, rotY=TO_TOWN, **kw):
    a = actor('ice_lady', pos or g(-12.5, 4.6), rotY, id='ice', **kw)
    a['scale'] = AD
    return a


def gi_guy(pos=None, rotY=TO_TOWN, **kw):
    a = actor('gi_guy', pos or g(5.5, 4.6), rotY, id='gi', **kw)
    a.setdefault('poses', [dict(t=0, pose='power_up')])
    a['scale'] = 1.0
    return a


CAKE = dict(asset='giants/cake', on='Torso', offset=[0, 0, 0], rot=[0, 0, 0])
HAT = dict(asset='giants/hat_wig', on='Head', offset=[0, 0, 0], rot=[0, 0, 0])
BROOM = dict(asset='giants/broom', on='RightArm', offset=[0, -1.3, 0.25], rot=[72, 0, 0])


def cake_giant(pos=CG0, rotY=TO_TOWN, hat=True, cake=True, **kw):
    a = actor('cake_giant', pos, rotY, id='cg', **kw)
    a['scale'] = GS
    a['shadow'] = False                 # twist clue 1: the Old Year casts no shadow
    a['hairMotion'] = False
    a['props'] = ([CAKE] if cake else []) + ([HAT] if hat else [])
    if cake and 'poses' not in kw:
        a['poses'] = [dict(t=0, pose='power_up')]
    return a


def old_year(pos=CG0, rotY=TO_TOWN, cake=True, **kw):
    a = actor('old_year', pos, rotY, id='oy', **kw)
    a['scale'] = GS
    a['shadow'] = False
    a['hairMotion'] = False
    a['props'] = [CAKE] if cake else []
    if cake and 'poses' not in kw:
        a['poses'] = [dict(t=0, pose='power_up')]
    return a


def blanket_giant(pos=BG0, rotY=TO_TOWN, broom=True, **kw):
    a = actor('blanket_giant', pos, rotY, id='bg', **kw)
    a['scale'] = GS
    a['hairMotion'] = False
    if broom:
        a['props'] = [BROOM]
        a.setdefault('poses', [dict(t=0, pose='umbrella')])
    return a


def baby(pos=BG0, rotY=TO_TOWN, broom=True, **kw):
    a = actor('baby_new', pos, rotY, id='baby', **kw)
    a['scale'] = GS
    a['hairMotion'] = False
    if broom:
        a['props'] = [BROOM]
        a.setdefault('poses', [dict(t=0, pose='umbrella')])
    return a


def giants(cg=True, bg=True, **kw):
    out = []
    if cg:
        out.append(cake_giant(**kw.get('cgk', {})))
    if bg:
        out.append(blanket_giant(**kw.get('bgk', {})))
    return out


def town_crowd(seed=5, n=14, area=(-9.0, 9.0, 9.0, 26.0), faces=('happy', 'awe'), poses=('stand', 'look_up', 'clap'), avoid=(), **kw):
    """Townsfolk in the street facing the gate (area in gate frame: u0, v0, u1, v1)."""
    u0, v0, u1, v1 = area
    a, b = g(u0, v0), g(u1, v1)
    av = [[g(x, y)[0], g(x, y)[2], r] for x, y, r in avoid]
    return crowd(seed, n, (min(a[0], b[0]), min(a[2], b[2]), max(a[0], b[0]), max(a[2], b[2])), (GX + 30, GZ), list(poses), list(faces),
                 avoid=av, pitch=-14, **kw)


def hat_top(pos):
    """World point at the top of a standing giant's head (the hat base)."""
    return (pos[0], round(5.12 * GS, 3), pos[2])


def head_of(pos):
    return (pos[0], round(4.62 * GS, 3), pos[2])


def sparkle_burst(t, pos, color='#ffd34d', n=18, size=0.3, spread=2.2, life=0.8):
    return dict(t=round(t, 3), pos=[round(v, 2) for v in pos], color=color, n=n, size=size, spread=spread, life=life)


def candles_world(pos=CG0, tip=True):
    """World points of the four sparkler tips on the cake (giant standing, facing the town)."""
    y = round((3.0 + (1.0 if tip else 0.45)) * GS, 2)      # sparkler tips / the number candles' centres
    return [(round(pos[0] - 1.45 * GS, 2), y, round(pos[2] + du * GS, 2)) for du in (-0.62, -0.3, 0.3, 0.62)]


# the hook (and the loop's last frame): low, behind the kid's shoulder at the lock, both giants towering over the gate
KID_HOOK = g(0.5, 1.9)
CG_HOOK, BG_HOOK = g(-8.0, -22.0), g(8.5, -23.0)
HOOK_EYE, HOOK_TGT = g(-1.6, 7.6, 3.6), g(0.5, -22.0, 16.5)
HOOK_FOV = 55
HOOK_YAW = 0
HOOK_TURN = 90
CG_ROT, BG_ROT = 0, 0
HOOK_PUSH = 1.2
STRIP = '^(FPine|SPine)'
HOOK_L = [dict(pos=list(g(-9.0, -8.0, 30.0)), color='#ffb8e0', intensity=160, dist=40), dict(pos=list(g(9.0, -12.0, 30.0)), color='#a8d0ff', intensity=160, dist=40),
          dict(pos=list(g(0.0, -6.0, 14.0)), color='#ffd8a0', intensity=90, dist=30), dict(pos=list(g(-1.5, 5.0, 6.0)), color='#ffc878', intensity=30, dist=10)]


def kid_hook(**kw):
    kw.setdefault('poses', [dict(t=0, pose='point')])
    kw.setdefault('look', [dict(t=0, yaw=HOOK_YAW, pitch=16)])
    return kid(KID_HOOK, TO_GATE + HOOK_TURN, **kw)


CAKE_UP = dict(asset='giants/cake', on='Torso', offset=[2.6, 2.4, -1.1], rot=[0, 0, 0])   # the cake held up beside his head


def hook_giants():
    cg = cake_giant(CG_HOOK, face_to(CG_HOOK, KID_HOOK, CG_ROT), poses=[dict(t=0, pose='cheer')])
    cg['props'] = [CAKE_UP, HAT]
    return [cg, blanket_giant(BG_HOOK, face_to(BG_HOOK, KID_HOOK, BG_ROT))]


def hook_shot(d, T, loop=False):
    d['props'] = gate_props(arch=False)
    d['lights'] = GATE_L + HOOK_L
    d['actors'] = hook_giants() + [kid_hook(poses=[dict(t=0, pose='offer')])]
    d['bursts'] = fireworks(T + 1.0, g(0, -40, 46), seed=1, n=4, span=(22, 8), big=2.2, t0=-0.4) + hook_sparklers(T)
    d['dirs'] = {'zack': '0>shocked', 'cg': '0>grin', 'bg': '0>neutral'}


def hook_sparklers(T):
    """Sparkler showers on the raised cake (hook pose)."""
    tips = [g(u, -17.0, 31.0) for u in (-5.0, -2.5, 0.0, 2.5)]
    return [sparkle_burst(0.12 * j + 0.05 * k, p, n=10, size=0.35, spread=2.0) for j in range(int(T / 0.12) + 2) for k, p in enumerate(tips)]


# ------------------------------------------------------------------ the people in the street (gate frame)
KID_ST = g(0.0, 13.0)                      # the kid in the street, facing the gate
GPA_ST = g(-5.0, 15.5)                     # Grandpa beside him
BAKER_ST, FIG_ST, MAYOR_ST = g(5.5, 17.0), g(-5.6, 21.6), g(2.5, 21.5)
FW_LIGHT = dict(pos=list(g(0, -30, 34)), color='#ffe6c8', intensity=140, dist=90, accent=False)   # a big burst behind the giants
GATE_OUT_L = [dict(pos=list(g(-12, -2, 24)), color='#ffc8e8', intensity=70, dist=50), dict(pos=list(g(12, -2, 24)), color='#c8d8ff', intensity=70, dist=50),
              FW_LIGHT]
CROWD_AVOID = [(0.0, 13.0, 3.6), (-5.0, 15.5, 3.6), (5.5, 17.0, 3.6), (-5.6, 21.6, 3.6), (2.5, 21.5, 3.6), (-12.5, 5.5, 4.0), (5.5, 4.6, 3.6)]
LIV_EXTRA = {}


def dust(t, pos, n=16, spread=3.0, size=0.7, life=1.1):
    """A puff of snow/dust (pale gray-white sparkle)."""
    return sparkle(t, pos, '#e8ecf4', n=n, size=size, spread=spread, life=life)


def gold(t, pos, n=30, spread=4.0):
    return sparkle(t, pos, '#ffd34d', n=n, size=0.35, spread=spread, life=1.2)


def plaza_crowd(seed=5, n=16, faces=('happy', 'awe'), poses=('stand', 'look_up', 'clap'), area=(-10.0, 9.5, 10.0, 31.0), **kw):
    return town_crowd(seed, n, area, faces, poses, avoid=CROWD_AVOID, **kw)


def townsfolk(skip=(), kid_=True, **over):
    """The named people in the street (the kid, Grandpa, the baker, Mr. Fig, the mayor), all facing the gate."""
    out = []
    if kid_ and 'kid' not in skip:
        out.append(kid(over.get('kid_pos', KID_ST), over.get('kid_rot', TO_GATE), **over.get('kid', {})))
    for nm, fn, pos in (('gpa', grandpa, GPA_ST), ('baker', baker, BAKER_ST), ('fig', fig, FIG_ST), ('mayor', mayor, MAYOR_ST)):
        if nm not in skip:
            out.append(fn(over.get(nm + '_pos', pos), over.get(nm + '_rot', TO_GATE), **over.get(nm, {})))
    return out


def eggs(gi=True, ice=True, gi_kw=None, ice_kw=None):
    out = []
    if ice:
        out.append(ice_lady(**(ice_kw or {})))
    if gi:
        out.append(gi_guy(**(gi_kw or {})))
    return out


def town_bursts(T, seed, n=3, big=1.8):
    return fireworks(T + 0.6, SKY, seed=seed, n=n, span=(24, 8), big=big, t0=-0.4)


def build():
    SHOTS.clear()
    G = dict(lights=GATE_L, pitch_ok=True, setStrip=STRIP)

    # ================= 0: HOOK FRAME: the gate under fireworks, cake giant left, blanket giant right, the kid at the lock
    d = shot('ta01_hook', TOWN, NIGHT, **G)
    T = d['T']
    hook_shot(d, T)
    d['camera'] = dict(keys=push(T, HOOK_EYE, HOOK_TGT, HOOK_FOV, d=HOOK_PUSH, rise=0.3), handheld=0.03)

    # FLASH-FORWARD 2: the whole town chanting "Cake!" under the fireworks (from the gate, looking into the street)
    d = shot('ta02_ffchant', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = eggs() + townsfolk(skip=('kid', 'gpa'), baker={'poses': [dict(t=0, pose='cheer')]}, fig={'poses': [dict(t=0, pose='cheer_one')]},
                                     mayor={'poses': [dict(t=0, pose='cheer')]})
    d['crowd'] = [plaza_crowd(5, 16, faces=('cheering', 'yell_happy'), poses=('cheer', 'cheer_one'))]
    d['bursts'] = fireworks(T + 0.4, g(0, 30, 34), seed=40, n=4, span=(16, 6), big=2.4, t0=-0.3)
    d['camera'] = dict(keys=push(T, g(2.5, 3.0, 4.2), g(-0.5, 22.0, 7.5), 58, d=1.4, side=-0.6), handheld=0.07,
                       shake=[dict(t=0.15, amp=0.05, dur=0.2), dict(t=0.45, amp=0.05, dur=0.2)])
    d['dirs'] = {'baker': '0>yell_happy', 'fig': '0>cheering', 'mayor': '0>yell_happy', 'gi': '0>determined', 'ice': '0>cheering'}

    # FLASH-FORWARD 3: 0:10 on the clock: the kid's hand turns the lock (close, the giants' glow behind the bars)
    d = shot('ta03_fflock', TOWN, NIGHT, close=True, lights=GATE_L + HOOK_L, pitch_ok=True, setStrip=STRIP)
    T = d['T']
    d['props'] = [p for p in gate_props(lock=False)] + [keyed('lock', 'lightest/padlock', [(0, LOCK, (0, -90, 0)), (0.25, LOCK, (0, -90, 0)),
                                                                                           (0.6, LOCK, (40, -90, 0)), (T + 1, LOCK, (40, -90, 0))])]
    d['actors'] = hook_giants() + [kid_hook(poses=[dict(t=0, pose='offer')], look=[dict(t=0, yaw=0, pitch=-8)])]
    d['bursts'] = fireworks(T + 0.4, g(0, -40, 46), seed=41, n=2, span=(14, 6), big=2.0, t0=-0.3) + [sparkle(0.6, LOCK, '#ffd34d', n=14, size=0.12, spread=0.6)]
    d['camera'] = dict(keys=push(T, g(-3.6, 4.8, 4.4), (LOCK[0] + 0.3, LOCK[1] + 0.6, LOCK[2] + 0.5), 44, d=0.6), handheld=0.05,
                       shake=[dict(t=0.6, amp=0.04, dur=0.2)])
    d['qc_ignore'] = ['actor_in_geometry', 'face_offscreen', 'face_back']
    d['dirs'] = {'zack': '0>determined'}

    # two giants knock on the town gate (fists on the towers, the leaves rattle, shake)
    d = shot('ta04_knock', TOWN, NIGHT, **G)
    T = d['T']
    kt = [R(d, 'knock', 0) + 0.18 * k for k in range(3)]
    rattle = [(0, 0.0)] + [(t + dt, a) for t in kt for dt, a in ((0.0, 0.0), (0.05, 3.0), (0.12, -1.5), (0.18, 0.0))]
    d['props'] = gate_props(leaves=rattle, ballot=False)
    kn = [dict(t=0, pose='stand')] + [dict(t=round(t - 0.06, 3), pose='knock', fast=True) for t in kt[:1]]
    d['actors'] = [cake_giant(g(-11.5, -11.5), TO_TOWN, cake=False, poses=list(kn)), blanket_giant(g(11.5, -11.5), TO_TOWN, broom=False, poses=list(kn))]
    d['bursts'] = town_bursts(T, 3, n=2) + [dust(t, g(0, -1.5, 9.0), n=16, spread=4.0) for t in kt]
    d['camera'] = dict(keys=push(T, g(0.0, 34.0, 8.0), g(0.0, -6.0, 17.0), 52, d=2.0), handheld=0.05,
                       shake=[dict(t=round(t, 3), amp=0.12, dur=0.25) for t in kt])
    d['dirs'] = {'cg': '0>grin', 'bg': '0>neutral'}

    # one kid has to pick (the kid at the lock, looking up; push-in)
    d = shot('ta05_kid', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants() + [kid(KID_LOCK, 180, poses=[dict(t=0, pose='point_side')], look=[dict(t=0, yaw=20, pitch=14)])]
    d['bursts'] = town_bursts(T, 4, n=2)
    d['camera'] = dict(keys=WU('zack', T, -152, dist=7.6, push_=1.4, yaw2=-142), handheld=0.35, focus='zack.Head')
    d['dirs'] = {'zack': '0>nervous_sweat, pick>gasp'}

    # which one gets in (whip from one giant to the other: the cake giant, then the blanket giant)
    d = shot('ta06_which', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants()
    d['bursts'] = town_bursts(T, 5, n=2)
    e0, e1 = g(3.0, -3.4, 18.0), g(-3.0, -3.4, 18.0)
    d['camera'] = dict(keys=[cam(0, e0, g(-10.5, -28.0, 33.0), 54), cam(0.34, e0, g(-10.5, -28.0, 34.0), 54), cam(0.6, e1, g(10.5, -28.0, 33.0), 54, ease='inOutCubic'),
                             cam(T, (e1[0] + 1.4, e1[1], e1[2]), g(10.5, -28.0, 34.0), 54)], handheld=0.35)
    d['dirs'] = {'cg': '0>grin', 'bg': '0>neutral'}

    # ================= 1: one of them is the New Year, the other one is a fake
    d = shot('tb01_newyear', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants()
    d['bursts'] = town_bursts(T, 6, n=3, big=2.2)
    d['camera'] = dict(keys=push(T, g(0.0, 40.0, 24.0), g(0.0, -28.0, 24.0), 50, d=3.0), handheld=0.04)
    d['dirs'] = {'cg': '0>happy', 'bg': '0>neutral'}

    d = shot('tb02_fake', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants()
    d['camera'] = dict(keys=[dict(k, t=k['t']) for k in on('cg', T, -60, dist=5.8, push_=0.9, dy=0.0)], handheld=0.05, focus='cg.Head')
    d['dirs'] = {'cg': '0>grin, fake>smug_grin'}

    # ================= 2: pick the real one, the calendar flips; pick the fake, it stays December 31st forever
    CALC = g(0, 0.4, 26.5)
    d = shot('tc01_real', TOWN, NIGHT, close=True, **G)
    T = d['T']
    tf = R(d, 'flips', 2)
    page = keyed('pg', 'giants/cal_page', [(0, g(0, 0.16, 31.55), (0, 0, 0)), (tf - 0.05, g(0, 0.16, 31.55), (0, 0, 0)),
                                             (tf + 0.35, g(0, 0.16, 31.55), (0, 0, -175)), (tf + 0.55, g(0, 0.16, 31.55), (0, 0, -175)),
                                             (tf + 0.56, g(0, 0.16, -40.0), (0, 0, -175)), (T + 1, g(0, 0.16, -40.0), (0, 0, -175))])
    d['props'] = gate_props(cal='jan') + [page]
    d['bursts'] = [gold(tf + 0.1, g(0, 1.5, 27.5), n=30, spread=4.0), *fireworks(T + 0.5, g(0, -20, 34), seed=7, n=2, span=(10, 4), big=1.5)]
    d['camera'] = dict(keys=push(T, g(-1.0, 17.0, 26.0), CALC, 46, d=2.2), handheld=0.04)

    d = shot('tc02_fake', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['bursts'] = fireworks(T + 0.5, g(0, -20, 34), seed=8, n=2, span=(10, 4), big=1.5)
    d['camera'] = dict(keys=push(T, g(2.0, 16.0, 27.5), CALC, 46, d=1.6, side=-0.8), handheld=0.05,
                       shake=[dict(t=round(R(d, 'stays', 2), 3), amp=0.05, dur=0.3)])

    d = shot('tc03_forever', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['bursts'] = fireworks(T + 0.5, g(0, -20, 34), seed=9, n=3, span=(10, 4), big=1.5)
    d['camera'] = dict(keys=push(T, g(0.0, 12.0, 27.0), g(0, 0.4, 25.7), 44, d=3.4), handheld=0.04,
                       shake=[dict(t=round(R(d, 'forever', 2), 3), amp=0.08, dur=0.4)])

    # ================= 3: no birthdays (living room), no summer (beach ball in the snow), the same day over and over
    d = shot('td01_bday', LIV, 'night_room', lights=LIV_L, pitch_ok=True, cont={'break': True}, setStrip='^(Gift|TreeSkirt)', **LIV_EXTRA)
    T = d['T']
    d['props'] = LIV_PROPS + [P('tbl', 'giants/snack_table', (0.0, 0.0, -1.5)), P('bc', 'giants/bday_cake', (0.0, 2.8, -0.9))]
    d['actors'] = [kid((0.0, 0, -4.6), 0, poses=[dict(t=0, pose='sad')], look=[dict(t=0, yaw=8, pitch=4)])]
    d['camera'] = dict(keys=push(T, (1.8, 5.6, 6.0), (0.0, 4.0, -3.0), 46, d=1.6, side=-0.6), handheld=0.35)
    d['dirs'] = {'zack': '0>sad, birthdays>sad_wobble'}

    d = shot('td02_summer', TOWN, NIGHT, lights=GATE_L, setStrip=STRIP, pitch_ok=True, cont={'break': True})
    T = d['T']
    bb = g(-13.0, 27.5, 0.75)
    d['props'] = gate_props(cat=False) + [keyed('ball', 'giants/beach_ball', [(0, bb, (0, 0, 0)), (T + 0.5, (bb[0], bb[1], bb[2] + 0.4), (0, 0, -30))], size=1.0)]
    d['actors'] = [kid(g(-10.0, 27.0), -60, poses=[dict(t=0, pose='cross_arms')], look=[dict(t=0, yaw=-20, pitch=-14)])]
    d['camera'] = dict(keys=push(T, g(-9.0, 37.0, 3.6), g(-11.6, 26.5, 2.2), 46, d=1.0), handheld=0.05)
    d['dirs'] = {'zack': '0>sad_wobble'}

    d = shot('td03_same', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = eggs() + townsfolk(skip=('kid',), gpa={'poses': [dict(t=0, pose='clap')]})
    d['crowd'] = [plaza_crowd(5, 14, poses=('cheer', 'clap'), faces=('tired', 'side_eye'))]
    d['bursts'] = town_bursts(T, 2, n=3, big=2.0) + town_bursts(T, 2, n=3, big=2.0)[:0]
    d['camera'] = dict(keys=push(T, g(6.0, 44.0, 12.0), g(0.0, 8.0, 8.0), 50, d=1.6, side=-1.0), handheld=0.04)

    # ================= 4: Grandpa (living room): one year we almost picked wrong; leftover party snacks for a month
    LIVK = dict(lights=LIV_L, pitch_ok=True, setStrip='^(Gift|TreeSkirt)', **LIV_EXTRA)
    d = shot('te01_grandpa', LIV, 'night_room', cont={'break': True}, **LIVK)
    T = d['T']
    d['props'] = LIV_PROPS + [P('tbl', 'giants/snack_table', (0.0, 0.0, -1.5))]
    d['actors'] = [grandpa((-1.5, 0, 4.4), 22, poses=[dict(t=0, pose='stand'), dict(t=0.5, pose='talk_hands')]), kid((2.2, 0, 1.6), -34, look=[dict(t=0, yaw=0, pitch=8)])]
    d['camera'] = dict(keys=push(T, (0.6, 3.8, 15.4), (0.4, 4.0, 2.0), 50, d=1.4, side=0.4), handheld=0.35)
    d['dirs'] = {'gpa': '0>side_eye', 'zack': '0>confused'}

    d = shot('te02_almost', LIV, 'night_room', close=True, **LIVK)
    T = d['T']
    d['props'] = LIV_PROPS + [P('tbl', 'giants/snack_table', (0.0, 0.0, -1.5))]
    d['actors'] = [grandpa((-1.5, 0, 4.4), 22, poses=[dict(t=0, pose='facepalm')]), kid((2.2, 0, 1.6), -34)]
    d['camera'] = dict(keys=WU('gpa', T, 8, dist=7.4, push_=1.2, yaw2=18), handheld=0.35, focus='gpa.Head')
    d['dirs'] = {'gpa': '0>cringe, wrong>grimace'.replace('grimace', 'gritted')}

    d = shot('te03_snacks', LIV, 'night_room', **LIVK)
    T = d['T']
    d['props'] = LIV_PROPS + [P('tbl', 'giants/snack_table', (0.0, 0.0, -1.5))]
    d['actors'] = [extra(0, (-2.6, 0, 1.8), 10, pose='tired_hold', face='tired', seed=21), extra(1, (2.6, 0, 1.8), -10, pose='sad', face='side_eye', seed=21),
                   grandpa((0.0, 0, -4.4), 0, poses=[dict(t=0, pose='tired_hold')])]
    d['camera'] = dict(keys=push(T, (0.0, 4.6, 14.0), (0.0, 3.4, 0.5), 48, d=1.4), handheld=0.04)
    d['dirs'] = {'gpa': '0>tired, snacks>side_eye'}

    d = shot('te04_month', LIV, 'night_room', close=True, **LIVK)
    T = d['T']
    d['props'] = LIV_PROPS + [P('tbl', 'giants/snack_table', (0.0, 0.0, -1.5))]
    d['actors'] = [extra(0, (-2.6, 0, 1.8), 10, pose='tired_hold', face='tired', seed=21), extra(1, (2.6, 0, 1.8), -10, pose='sad', face='side_eye', seed=21)]
    d['camera'] = dict(keys=WU('x21_0', T, 2, dist=7.8, push_=1.2, yaw2=14), handheld=0.35, focus='x21_0.Head')
    d['dirs'] = {'x21_0': '0>tired, month>sad_wobble'}

    # ================= 5-6: and this year, the kid who picks is me; everybody told me what to do (the gate street, night)
    d = shot('tf01_thisyear', TOWN, NIGHT, cont={'break': True}, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = eggs() + townsfolk(kid={'look': [dict(t=0, yaw=0, pitch=6)]})
    d['crowd'] = [plaza_crowd(5, 14, faces=('happy', 'awe'), poses=('stand', 'look_up', 'clap'))]
    d['bursts'] = town_bursts(T, 10, n=2)
    d['camera'] = dict(keys=push(T, g(1.5, 2.5, 7.5), g(0.0, 16.0, 4.0), 50, d=2.0), handheld=0.04)
    d['dirs'] = {'zack': '0>nervous_sweat'}

    d = shot('tf02_me', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = townsfolk(kid={'look': [dict(t=0, yaw=0, pitch=6)]})
    d['camera'] = dict(keys=WU('zack', T, 98, dist=7.4, push_=1.8, yaw2=88), handheld=0.35, focus='zack.Head')
    d['dirs'] = {'zack': '0>gasp, me>nervous_sweat'}

    ring = dict(kid_rot=TO_GATE, gpa_pos=g(-4.5, 9.5), gpa_rot=-150 + 180, baker_pos=g(4.6, 9.0), baker_rot=-30 + 180 - 180,
                fig_pos=g(-4.2, 16.8), fig_rot=-45, mayor_pos=g(4.2, 17.0), mayor_rot=-135)
    d = shot('tg01_everybody', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    tk = [dict(t=0, pose='point'), dict(t=0.4, pose='talk_hands')]
    d['actors'] = townsfolk(kid_pos=g(0, 13.0), kid={'poses': [dict(t=0, pose='shrug')]}, gpa_pos=g(-4.6, 9.4), gpa_rot=40,
                            baker_pos=g(4.6, 9.4), baker_rot=140, baker={'poses': list(tk)}, fig_pos=g(-4.6, 17.0), fig_rot=-40, fig={'poses': list(tk)},
                            mayor_pos=g(4.8, 17.2), mayor_rot=-140, mayor={'poses': list(tk)})
    d['crowd'] = [plaza_crowd(6, 10, area=(-10.0, 21.0, 10.0, 31.0), faces=('happy',), poses=('point', 'stand'))]
    d['camera'] = dict(keys=push(T, g(0.0, 13.0, 15.5), g(0.0, 13.0, 3.0) if False else g(0.4, 13.6, 2.0), 54, d=1.6), handheld=0.04)
    d['camera']['keys'] = push(T, g(-1.0, 4.0, 9.0), g(0.0, 15.0, 3.0), 52, d=1.6)
    d['dirs'] = {'zack': '0>nervous_sweat', 'baker': '0>grin', 'fig': '0>happy', 'mayor': '0>smug'}

    # ================= 7: "Pick the nice one" x3 (fast cuts on the three faces); grounded; he's not even my dad
    def adult_cu(name, who, rot, line_word=None, talk=False, say=None, dirs='', pose='point', dist=7.6, yaw=None):
        d = shot(name, TOWN, NIGHT, close=True, **G)
        T = d['T']
        d['props'] = gate_props()
        over = {who + '_pos': g(0, 18.0), who + '_rot': rot, who: {'poses': [dict(t=0, pose='stand'), dict(t=0.15, pose=pose)]}}
        others = [x for x in ('gpa', 'baker', 'fig', 'mayor') if x != who]
        d['actors'] = townsfolk(skip=tuple(others), kid_=False, **over)
        d['crowd'] = [plaza_crowd(6, 8, area=(-10.0, 23.0, 10.0, 33.0), faces=('happy',), poses=('stand',))]
        d['camera'] = dict(keys=WU(who, T, (rot if yaw is None else yaw) - 6, dist=dist, push_=1.3, yaw2=(rot if yaw is None else yaw) + 6), handheld=0.35, focus=who + '.Head')
        d['dirs'] = {who: dirs}
        if talk:
            d['talk'] = True
            d['say'] = [say]
        return d

    d = shot('th01_baker', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = townsfolk(skip=('gpa', 'fig', 'mayor'), kid_pos=g(-3.6, 13.0), kid_rot=110, baker_pos=g(0, 18.0), baker_rot=TO_GATE,
                            baker={'poses': [dict(t=0, pose='walk')], 'move': walkto(g(3.0, 20.0), g(0, 18.0), 0.0, T, 120, TO_GATE)})
    d['crowd'] = [plaza_crowd(6, 8, area=(-10.0, 23.0, 10.0, 33.0), faces=('happy',), poses=('stand',))]
    d['camera'] = dict(keys=WU('baker', T, 78, dist=8.6, push_=0.8, yaw2=96), handheld=0.4)
    d['dirs'] = {'baker': '0>happy', 'zack': '0>neutral'}
    adult_cu('th02_nice', 'baker', TO_GATE, talk=True, say=('baker', 7, 'pick', 7, 'one'), dirs='0>grin', pose='point')
    d = shot('th03_fig', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = townsfolk(skip=('gpa', 'baker', 'mayor'), kid_pos=g(-3.6, 13.0), kid_rot=110, fig_pos=g(-1.0, 18.5),
                            fig={'poses': [dict(t=0, pose='walk')], 'move': walkto(g(-5.0, 21.0), g(-1.0, 18.5), 0.0, T, 60, TO_GATE)})
    d['crowd'] = [plaza_crowd(6, 8, area=(-10.0, 23.0, 10.0, 33.0), faces=('happy',), poses=('stand',))]
    d['camera'] = dict(keys=WU('fig', T, 70, dist=8.6, push_=0.8, yaw2=80), handheld=0.4)
    d['dirs'] = {'fig': '0>happy'}
    adult_cu('th04_nice', 'fig', TO_GATE, dirs='0>grin', pose='finger_up')
    d = shot('th05_mayor', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = townsfolk(skip=('gpa', 'baker', 'fig'), kid_pos=g(-3.6, 13.0), kid_rot=110, mayor_pos=g(0.5, 18.5),
                            mayor={'poses': [dict(t=0, pose='walk')], 'move': walkto(g(4.5, 21.0), g(0.5, 18.5), 0.0, T, 120, TO_GATE)})
    d['crowd'] = [plaza_crowd(6, 8, area=(-10.0, 23.0, 10.0, 33.0), faces=('happy',), poses=('stand',))]
    d['camera'] = dict(keys=WU('mayor', T, 78, dist=8.6, push_=0.8, yaw2=96), handheld=0.4)
    d['dirs'] = {'mayor': '0>smug'}
    adult_cu('th06_nice', 'mayor', TO_GATE, dirs='0>smug_grin', pose='point')
    adult_cu('th07_grounded', 'mayor', TO_GATE, talk=True, say=('mayor', 7, 'or', 7, 'grounded'), dirs='0>angry, grounded>furious', pose='point', dist=6.0)
    d = shot('th08_dad', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = townsfolk(skip=('gpa', 'baker', 'fig'), kid_pos=g(0, 12.0), mayor_pos=g(0, 18.0), mayor={'poses': [dict(t=0, pose='point')]},
                            kid={'poses': [dict(t=0, pose='cross_arms')]})
    d['camera'] = dict(keys=WU('zack', T, 112, dist=7.6, push_=1.0, yaw2=104), handheld=0.35, focus='zack.Head')
    d['dirs'] = {'zack': '0>side_eye, dad>squint_doubt'}

    # ================= 8: my grandpa just said, "Look closer."
    d = shot('ti01_grandpa', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = townsfolk(skip=('baker', 'fig', 'mayor'), kid_pos=g(0, 12.0), kid_rot=-140, gpa_pos=g(-3.4, 15.6), gpa_rot=40,
                            gpa={'poses': [dict(t=0, pose='stand'), dict(t=0.4, pose='pat')]})
    d['crowd'] = [plaza_crowd(7, 8, area=(-10.0, 21.0, 10.0, 31.0), faces=('happy',), poses=('stand', 'look_up'))]
    d['camera'] = dict(keys=MS('gpa', T, 75, dist=11.0), handheld=0.04)
    d['dirs'] = {'gpa': '0>smile_small', 'zack': '0>confused'}

    d = shot('ti02_closer', TOWN, NIGHT, close=True, talk=True, say=[('gpa', 8, 'look', 8, 'closer')], **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = townsfolk(skip=('baker', 'fig', 'mayor'), kid_=False, gpa_pos=g(-3.4, 15.6), gpa_rot=40)
    d['camera'] = dict(keys=CU('gpa', T, 60, dist=4.8, push_=1.0), handheld=0.04, focus='gpa.Head')
    d['dirs'] = {'gpa': '0>wink, closer>smile_small'}

    # ================= 9: five minutes to midnight; the ground shook; Boom, boom (the giants arrive across the snow)
    d = shot('tj01_five', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = eggs() + townsfolk()
    d['crowd'] = [plaza_crowd(5, 14, faces=('awe', 'scared'), poses=('look_up', 'stand'))]
    d['bursts'] = town_bursts(T, 11, n=2)
    d['camera'] = dict(keys=push(T, g(-12.0, 40.0, 22.0), g(0.0, 6.0, 6.0), 50, d=2.0), handheld=0.04)

    d = shot('tj02_shook', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = eggs() + townsfolk(kid={'poses': [dict(t=0, pose='recoil')]}, gpa={'poses': [dict(t=0, pose='recoil')]},
                                     baker={'poses': [dict(t=0, pose='recoil')]})
    d['crowd'] = [plaza_crowd(5, 14, faces=('scared', 'shocked'), poses=('recoil', 'look_up'))]
    ts = R(d, 'shook', 9)
    d['bursts'] = [dust(ts + k * 0.1, g(-8 + 8 * k, 0.5, 8.4), n=14, spread=4.0) for k in range(3)]
    d['camera'] = dict(keys=roll_(push(T, g(1.4, 1.6, 3.4), g(0.6, 14.0, 3.6), 50, d=1.4), 4, -3), handheld=0.6, shake=[dict(t=round(ts, 3), amp=0.25, dur=0.5)])
    d['dirs'] = {'zack': '0>shocked', 'gpa': '0>gasp', 'baker': '0>scared'}

    # BOOM, BOOM: on the wall top looking out: the giants stomp up across the snow (fireworks behind them; the cake giant
    # has NO shadow, the blanket giant does: clue 1 planted)
    d = shot('tj03_boom', TOWN, NIGHT, lights=GATE_L + [FW_LIGHT], pitch_ok=True, setStrip=STRIP)
    T = d['T']
    b1, b2 = R(d, 'boom', 9, 0), R(d, 'boom', 9, 1)
    d['props'] = gate_props()
    d['actors'] = [cake_giant(g(-11.5, -33.0), TO_TOWN, poses=[dict(t=0, pose='walk')], move=walkto(g(-11.5, -36.0), g(-11.5, -28.0), 0.0, T + 0.3, TO_TOWN)),
                   blanket_giant(g(11.5, -33.0), TO_TOWN, poses=[dict(t=0, pose='walk')], move=walkto(g(11.5, -36.0), g(11.5, -28.0), 0.0, T + 0.3, TO_TOWN))]
    d['bursts'] = [dust(b1, g(-11.5, -32, 0.5), n=24, spread=6.0, size=0.9), dust(b2, g(11.5, -31, 0.5), n=24, spread=6.0, size=0.9)] + \
        fireworks(T + 0.4, g(0, -60, 50), seed=12, n=2, span=(20, 6), big=2.4)
    d['camera'] = dict(keys=push(T, g(0.0, 13.0, 2.4), g(0.0, -30.0, 20.0), 58, d=2.0), handheld=0.4,
                       shake=[dict(t=round(b1, 3), amp=0.3, dur=0.4), dict(t=round(b2, 3), amp=0.3, dur=0.4)])
    d['dirs'] = {'cg': '0>grin', 'bg': '0>neutral'}

    # ================= 10: the first giant was amazing (low, tilt up; fireworks; no shadow under him)
    d = shot('tk01_first', TOWN, NIGHT, lights=GATE_L + [FW_LIGHT], pitch_ok=True, setStrip=STRIP)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(bg=False)
    d['bursts'] = fireworks(T + 0.4, g(-10, -50, 46), seed=13, n=3, span=(14, 6), big=2.4) + [sparkle_burst(0.2 + 0.25 * k, p, n=10) for k, p in enumerate(candles_world())]
    d['camera'] = dict(keys=[cam(0, g(-1.0, -7.0, 24.0), g(-11.5, -28.0, 14.0), 54), cam(T, g(-1.2, -7.3, 24.6), g(-11.5, -28.0, 28.0), 54, ease='inOutSine')],
                       handheld=0.04)
    d['dirs'] = {'cg': '0>grin, amazing>big_laugh'}

    d = shot('tk02_hat', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(bg=False)
    d['bursts'] = fireworks(T + 0.4, g(-10, -40, 52), seed=14, n=2, span=(10, 4), big=1.6)
    d['camera'] = dict(keys=on('cg', T, -75, dist=4.6, push_=0.8, dy=0.9, pitch=4), handheld=0.04, focus='cg.Head')
    d['dirs'] = {'cg': '0>grin'}

    d = shot('tk03_smile', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(bg=False)
    d['camera'] = dict(keys=CU('cg', T, -95, dist=4.0, push_=0.9, dy=0.15), handheld=0.04, focus='cg.Head')
    d['dirs'] = {'cg': '0>big_laugh, smile>grin'}

    # the cake the size of a bus (the crowd tiny in front of the gate for scale)
    d = shot('tk04_cake', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(bg=False) + [kid(g(-1.2, -9.0), turn3(g(-1.2, -9.0), g(3.6, -2.6), CG0, 50), look=[dict(t=0, yaw=0, pitch=-14)])]
    d['bursts'] = [sparkle_burst(0.1 + 0.2 * k, p, n=12) for k, p in enumerate(candles_world())] + town_bursts(T, 15, n=2)
    d['camera'] = dict(keys=push(T, g(3.6, -2.6, 2.6), g(-7.0, -20.0, 10.5), 58, d=1.6), handheld=0.35)
    d['dirs'] = {'zack': '0>awe, bus>starry_eyes'}

    # sparklers (clue 2 planted: the number candles read 12 31, held ~1 s, never pointed at)
    d = shot('tk05_sparklers', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(bg=False)
    cw = candles_world()
    cn = candles_world(tip=False)
    mid = (cn[0][0], cn[0][1], round((cn[0][2] + cn[3][2]) / 2, 2))
    d['bursts'] = [sparkle_burst(0.0 + 0.12 * j + 0.06 * k, p, n=10, spread=1.6) for j in range(6) for k, p in enumerate(cw)]
    d['camera'] = dict(keys=push(T, (mid[0] - 11.0, mid[1] + 1.0, mid[2] + 3.0), mid, 48, d=2.0), handheld=0.04)
    d['dirs'] = {'cg': '0>grin'}

    # ================= 11: cotton candy smell (pink puffs drift over the crowd); he waved; he knew my name
    d = shot('tl01_smelled', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(bg=False) + townsfolk(skip=('fig', 'mayor'), kid={'look': [dict(t=0, yaw=0, pitch=12)]})
    d['crowd'] = [plaza_crowd(5, 12, faces=('happy', 'awe'), poses=('look_up', 'stand'))]
    d['bursts'] = [sparkle(0.1 + 0.18 * k, g(-6 + 3 * k, 12 + (k % 3), 7 + (k % 2)), '#ffb8e0', n=20, size=0.6, spread=3.5, life=1.4) for k in range(6)]
    d['camera'] = dict(keys=push(T, g(4.0, 4.0, 7.0), g(-1.0, 15.0, 4.5), 50, d=1.4), handheld=0.04)
    d['dirs'] = {'zack': '0>happy, candy>starry_eyes', 'gpa': '0>squint_doubt', 'baker': '0>happy'}

    d = shot('tl02_waved', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = [cake_giant(cake=False, poses=[dict(t=0, pose='stand'), dict(t=0.15, pose='wave')]), blanket_giant()]
    d['bursts'] = fireworks(T + 0.4, g(-10, -45, 50), seed=16, n=2, span=(10, 4), big=1.8)
    d['camera'] = dict(keys=push(T, g(6.0, 12.5, 2.6), g(-9.5, -28.0, 25.0), 56, d=1.8), handheld=0.35)
    d['dirs'] = {'cg': '0>happy, me>wink'}

    d = shot('tl03_name', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = townsfolk(skip=('baker', 'fig', 'mayor'), kid={'look': [dict(t=0, yaw=0, pitch=18)]})
    d['camera'] = dict(keys=CU('zack', T, 84, dist=6.4, push_=1.6), handheld=0.35, focus='zack.Head')
    d['dirs'] = {'zack': '0>shocked, name>huge_shock'}

    # ================= 12: the second giant: the old gray blanket (clue 3 planted: duck socks), the hood, the broom, a grunt
    d = shot('tm01_second', TOWN, NIGHT, lights=GATE_L + [FW_LIGHT], pitch_ok=True, setStrip=STRIP)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(cg=False)
    d['camera'] = dict(keys=push(T, g(-6.0, 12.5, 2.6), g(9.5, -28.0, 22.0), 56, d=1.8), handheld=0.35)
    d['dirs'] = {'bg': '0>neutral'}

    d = shot('tm02_blanket', TOWN, NIGHT, lights=GATE_L + [FW_LIGHT], pitch_ok=True, setStrip=STRIP)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(cg=False)
    d['camera'] = dict(keys=push(T, g(-9.0, -3.6, 5.0), g(9.0, -28.0, 17.5), 60, d=1.2), handheld=0.35)

    d = shot('tm03_hood', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(cg=False)
    d['camera'] = dict(keys=CU('bg', T, -100, dist=6.5, push_=1.0, dy=0.2), handheld=0.04, focus='bg.Head')

    d = shot('tm04_broom', TOWN, NIGHT, close=True, pitch_ok=True, setStrip=STRIP, lights=GATE_L + [dict(pos=list(g(-2.0, -14.0, 13.0)), color='#ffd8a0', intensity=160, dist=34, accent=True)])
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(cg=False)
    d['camera'] = dict(keys=push(T, g(-6.0, -4.0, 4.0), g(4.6, -26.0, 17.6), 58, d=1.6), handheld=0.35)

    d = shot('tm05_word', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(cg=False) + [kid(g(-1.6, 5.0), face_to(g(-1.6, 5.0), g(-5.5, 14.0)), poses=[dict(t=0, pose='shrug')])]
    d['camera'] = dict(keys=push(T, g(-6.0, 14.0, 2.6), g(5.0, -20.0, 16.0), 56, d=1.0), handheld=0.35)
    d['dirs'] = {'zack': '0>confused, 0.6>side_eye'}

    d = shot('tm06_grunt', TOWN, NIGHT, close=True, **G)
    T = d['T']
    tg = R(d, 'grunted', 12)
    d['props'] = gate_props()
    d['actors'] = townsfolk(skip=('baker', 'fig', 'mayor'), kid={'poses': [dict(t=0, pose='stand'), dict(t=round(tg, 3), pose='recoil', fast=True)]})
    d['crowd'] = [plaza_crowd(5, 10, faces=('scared',), poses=('recoil', 'stand'), area=(-10.0, 17.0, 10.0, 31.0))]
    d['camera'] = dict(keys=WU('zack', T, 98, dist=7.4, push_=1.2), handheld=0.4, focus='zack.Head', shake=[dict(t=round(tg, 3), amp=0.12, dur=0.35)])
    d['dirs'] = {'zack': '0>nervous_sweat, grunted>shocked_big'}

    # ================= 13: the whole town chanting Cake (the ice-dress lady runs her ballot box; the gi guy guards the gate)
    d = shot('tn01_chant', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = eggs(ice_kw=dict(poses=[dict(t=0, pose='offer')])) + townsfolk(skip=('kid',), gpa={'poses': [dict(t=0, pose='cross_arms')]},
                                                                                  baker={'poses': [dict(t=0, pose='cheer_one')]}, fig={'poses': [dict(t=0, pose='cheer')]},
                                                                                  mayor={'poses': [dict(t=0, pose='cheer_one')]}) + \
        [extra(0, g(-10.0, 9.6), TO_TOWN + 180, pose='offer', face='grin', seed=31)]
    d['crowd'] = [plaza_crowd(5, 14, faces=('cheering', 'happy'), poses=('cheer', 'cheer_one', 'clap'))]
    d['bursts'] = town_bursts(T, 17, n=2)
    d['camera'] = dict(keys=push(T, g(-3.0, 1.5, 6.5), g(-1.0, 18.0, 4.0), 54, d=1.6, side=0.6), handheld=0.05)
    d['dirs'] = {'baker': '0>yell_happy', 'fig': '0>cheering', 'mayor': '0>yell_happy', 'gpa': '0>side_eye', 'ice': '0>smile_small', 'gi': '0>determined'}

    d = shot('tn02_cake', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = eggs() + townsfolk(skip=('kid', 'gpa'), baker={'poses': [dict(t=0, pose='cheer')]}, fig={'poses': [dict(t=0, pose='cheer_one')]},
                                     mayor={'poses': [dict(t=0, pose='cheer')]})
    d['crowd'] = [plaza_crowd(5, 14, faces=('cheering',), poses=('cheer', 'cheer_one'))]
    d['bursts'] = town_bursts(T, 18, n=3)
    d['camera'] = dict(keys=push(T, g(2.6, 2.4, 3.0), g(0.4, 18.0, 4.4), 44, d=2.6), handheld=0.5,
                       shake=[dict(t=round(R(d, 'cake', 13, k), 3), amp=0.05, dur=0.2) for k in range(3)])
    d['dirs'] = {'baker': '0>yell_happy', 'fig': '0>cheering', 'mayor': '0>yell_happy', 'gi': '0>determined'}

    # ================= 14: honestly, I really wanted that cake
    d = shot('to01_honest', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(bg=False) + townsfolk(skip=('baker', 'fig', 'mayor', 'gpa'), kid={'look': [dict(t=0, yaw=-25, pitch=18)]})
    d['camera'] = dict(keys=WU('zack', T, 64, dist=7.4, push_=1.4, yaw2=76), handheld=0.35, focus='zack.Head')
    d['dirs'] = {'zack': '0>awe, really>heart_eyes'}

    d = shot('to02_cake', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(bg=False)
    d['bursts'] = [sparkle_burst(0.05 + 0.15 * j, p, n=10, color='#fff2c0') for j in range(4) for p in candles_world()[1:3]]
    cw = candles_world()
    d['camera'] = dict(keys=push(T, (cw[0][0] - 12.0, cw[0][1] - 1.0, cw[1][2] + 2.0), (cw[0][0], cw[0][1] - 3.0, cw[1][2] + 1.0), 50, d=2.0), handheld=0.04)

    # ================= 15: I walked up to the gate, my hand on the lock
    d = shot('tp01_walk', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    k0, k1 = g(0.0, 14.0), g(0.6, 5.5)
    d['actors'] = giants() + eggs() + [kid(k0, TO_GATE, poses=[dict(t=0, pose='walk')], move=walkto(k0, k1, 0.0, T + 0.2, TO_GATE))] + \
        townsfolk(skip=('kid', 'baker', 'fig', 'mayor'))
    d['crowd'] = [plaza_crowd(5, 14, faces=('cheering', 'happy'), poses=('cheer', 'stand'), area=(-10.0, 16.0, 10.0, 31.0))]
    d['camera'] = dict(keys=push(T, g(-3.5, 3.6, 5.0), g(0.3, 10.0, 4.2), 50, d=0.8), handheld=0.04)
    d['dirs'] = {'zack': '0>determined'}

    d = shot('tp02_lock', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants() + [kid(KID_LOCK, 180, poses=[dict(t=0, pose='stand'), dict(t=0.25, pose='point_side')], look=[dict(t=0, yaw=30, pitch=10)])]
    d['camera'] = dict(keys=push(T, g(-3.6, 6.0, 4.6), g(0.2, 1.6, 3.6), 46, d=1.2), handheld=0.04)
    d['dirs'] = {'zack': '0>nervous_sweat'}

    # ================= 16-17: one minute to midnight; Grandpa's words kept bugging me; "Look closer"; so I did
    d = shot('tq01_minute', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants() + [kid(KID_LOCK, 180, poses=[dict(t=0, pose='point_side')], look=[dict(t=0, yaw=20, pitch=10)])]
    d['bursts'] = town_bursts(T, 19, n=3)
    d['camera'] = dict(keys=push(T, g(0.0, 30.0, 18.0), g(0.0, -4.0, 17.0), 48, d=2.4), handheld=0.04)

    d = shot('tq02_words', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants() + [kid(KID_LOCK, 180, poses=[dict(t=0, pose='point_side')], look=[dict(t=0, yaw=35, pitch=0)]),
                              grandpa(g(-5.0, 15.0), TO_GATE)]
    d['camera'] = dict(keys=WU('zack', T, -148, dist=7.2, push_=1.2, yaw2=-138), handheld=0.35, focus='zack.Head')
    d['dirs'] = {'zack': '0>confused, words>squint_doubt', 'gpa': '0>smile_small'}

    d = shot('tq03_closer', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants() + [kid(KID_LOCK, 180, poses=[dict(t=0, pose='point_side')], look=[dict(t=0, yaw=35, pitch=12)])]
    d['camera'] = dict(keys=CU('zack', T, -130, dist=4.8, push_=1.6), handheld=0.03, focus='zack.Head')
    d['dirs'] = {'zack': '0>squint_doubt'}

    d = shot('tr01_did', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants() + [kid(KID_LOCK, 180, poses=[dict(t=0, pose='point_side')], look=[dict(t=0, yaw=0, pitch=20)])]
    d['camera'] = dict(keys=CU('zack', T, -160, dist=4.4, push_=1.2), handheld=0.04, focus='zack.Head')
    d['dirs'] = {'zack': '0>determined'}

    # ================= 18: fireworks; every single person had a shadow; except the cake giant (clue 1 paid off)
    SH_L = GATE_L + [dict(pos=list(g(0, 2.0, 30)), color='#ffe6c8', intensity=160, dist=90, accent=False)]
    d = shot('ts01_fireworks', TOWN, NIGHT, lights=SH_L, pitch_ok=True, setStrip=STRIP)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = eggs() + townsfolk(skip=('kid',))
    d['crowd'] = [plaza_crowd(5, 14, faces=('awe', 'cheering'), poses=('look_up', 'cheer'))]
    d['bursts'] = fireworks(T + 0.4, g(0, 14, 40), seed=20, n=4, span=(20, 6), big=2.4)
    d['camera'] = dict(keys=push(T, g(0.0, 6.0, 15.0), g(0.0, 22.0, 3.0), 54, d=1.4), handheld=0.04)

    d = shot('ts02_shadow', TOWN, NIGHT, lights=SH_L, pitch_ok=True, setStrip=STRIP)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = eggs() + townsfolk(skip=('kid',))
    d['crowd'] = [plaza_crowd(5, 14, faces=('awe', 'cheering'), poses=('look_up', 'cheer'))]
    d['camera'] = dict(keys=push(T, g(0.0, 4.0, 16.0), g(0.0, 20.0, 0.0), 54, d=1.6, side=-1.0), handheld=0.04)

    d = shot('ts03_had', TOWN, NIGHT, lights=SH_L, pitch_ok=True, setStrip=STRIP)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = eggs() + townsfolk(skip=('kid',))
    d['crowd'] = [plaza_crowd(5, 14, faces=('awe', 'cheering'), poses=('look_up', 'cheer'))]
    d['camera'] = dict(keys=push(T, g(0.0, 7.0, 9.5), g(0.0, 20.0, 0.0), 50, d=1.0), handheld=0.04)

    d = shot('ts04_except', TOWN, NIGHT, lights=GATE_L + [FW_LIGHT], pitch_ok=True, setStrip=STRIP)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants()
    d['bursts'] = fireworks(T + 0.4, g(0, -50, 46), seed=21, n=3, span=(20, 6), big=2.4)
    d['camera'] = dict(keys=push(T, g(-2.0, -7.0, 5.0), g(-11.5, -28.0, 2.0), 52, d=1.6), handheld=0.04)

    # ================= 19: his candles didn't say Happy New Year; they said 12:31 (clue 2 paid off)
    d = shot('tt01_candles', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(bg=False)
    cw = candles_world()
    cn = candles_world(tip=False)
    mid = (cn[0][0], cn[0][1], round((cn[0][2] + cn[3][2]) / 2, 2))
    d['bursts'] = [sparkle_burst(0.12 * j + 0.06 * k, p, n=8, spread=1.4) for j in range(8) for k, p in enumerate(cw)]
    d['camera'] = dict(keys=push(T, (mid[0] - 13.0, mid[1] + 4.0, mid[2] - 2.0), (mid[0], mid[1] + 4.0, mid[2]), 50, d=3.0), handheld=0.04)
    d['dirs'] = {'cg': '0>grin, they>smug_grin'}

    d = shot('tt02_1231', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(bg=False)
    d['bursts'] = [sparkle_burst(0.12 * j + 0.06 * k, p, n=8, spread=1.2) for j in range(8) for k, p in enumerate(cw)]
    d['camera'] = dict(keys=push(T, (mid[0] - 15.0, mid[1] + 0.3, mid[2]), (mid[0], mid[1], mid[2]), 64, d=2.0), handheld=0.03)

    # ================= 20: under the gray blanket ... tiny socks with little ducks (clue 3 paid off)
    d = shot('tu01_under', TOWN, NIGHT, lights=GATE_L + [dict(pos=list(g(11.5, -6.0, 5.0)), color='#ffe0c0', intensity=40, dist=20)], pitch_ok=True, setStrip=STRIP)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(cg=False)
    d['camera'] = dict(keys=push(T, g(5.0, -7.0, 4.0), g(11.5, -28.0, 3.5), 52, d=1.6), handheld=0.04)

    d = shot('tu02_socks', TOWN, NIGHT, close=True, lights=GATE_L + [dict(pos=list(g(11.5, -6.0, 4.0)), color='#ffe0c0', intensity=40, dist=20)], pitch_ok=True,
             setStrip=STRIP)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants(cg=False)
    d['camera'] = dict(keys=push(T, g(6.0, -11.5, 1.5), g(8.8, -23.0, 3.0), 50, d=1.8), handheld=0.3)

    d = shot('tu03_ducks', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants() + [kid(KID_LOCK, 180, poses=[dict(t=0, pose='point_side')], look=[dict(t=0, yaw=-15, pitch=-10)])]
    d['camera'] = dict(keys=WU('zack', T, -160, dist=7.2, push_=1.2, yaw2=-150), handheld=0.35, focus='zack.Head')
    d['dirs'] = {'zack': '0>squint_doubt, ducks>smile_small'}

    # ================= 21: ten seconds left; the whole town chanting Cake (the crowd surges: the gi guy is bowled over)
    d = shot('tv01_ten', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants() + eggs() + [kid(KID_LOCK, 180, poses=[dict(t=0, pose='point_side')])]
    d['bursts'] = town_bursts(T, 22, n=3, big=2.2)
    d['camera'] = dict(keys=push(T, g(0.0, 36.0, 20.0), g(0.0, -6.0, 18.0), 50, d=2.6), handheld=0.05)

    d = shot('tv02_chant', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props()
    gi0 = g(5.5, 4.6)
    rush = []
    for i, (u, v) in enumerate(((6.0, 14.0), (11.0, 15.0), (2.5, 17.5), (13.5, 19.5))):
        a0, a1 = g(u, v), g(u + 0.3, v - 6.0)
        rush.append(extra(i, a0, TO_GATE, pose='run', face='yell_happy', seed=33, move=walkto(a0, a1, 0.0, T + 0.3, TO_GATE)))
    d['actors'] = [ice_lady(poses=[dict(t=0, pose='cheer_one')]),
                   gi_guy(gi0, TO_TOWN, poses=[dict(t=0, pose='power_up'), dict(t=0.55, pose='fall')])] + rush
    d['crowd'] = [plaza_crowd(5, 12, faces=('cheering',), poses=('cheer', 'cheer_one'), area=(-10.0, 18.0, 10.0, 31.0))]
    d['qc_ignore'] = ['foot_float', 'actor_overlap', 'face_back']
    d['camera'] = dict(keys=push(T, g(-1.0, 12.0, 4.5), g(5.5, 4.6, 3.0), 52, d=1.2), handheld=0.07, shake=[dict(t=0.6, amp=0.08, dur=0.3)])
    d['dirs'] = {'gi': '0>determined, 0.55>shocked_big', 'ice': '0>happy'}

    # ================= 22: I opened the gate. For the blanket giant. (card: cake or broom?)
    d = shot('tw01_opened', TOWN, NIGHT, **G)
    T = d['T']
    to = R(d, 'opened', 22)
    d['props'] = gate_props(leaves=[(0, 0.0), (to + 0.05, 0.0), (to + 0.6, 70.0), (T + 1, 75.0)], lock=False, ballot=False) + \
        [keyed('lock', 'lightest/padlock', [(0, LOCK, (0, -90, 0)), (to, LOCK, (0, -90, 0)), (to + 0.35, (LOCK[0] - 0.4, 0.45, LOCK[2]), (0, -60, 90)),
                                            (T + 1, (LOCK[0] - 0.4, 0.45, LOCK[2]), (0, -60, 90))])]
    d['actors'] = giants() + [kid(KID_LOCK, 180, poses=[dict(t=0, pose='point_side'), dict(t=round(to + 0.2, 3), pose='stand')])]
    d['camera'] = dict(keys=push(T, g(-8.5, 9.5, 3.4), g(1.0, 0.0, 5.0), 50, d=1.6), handheld=0.4, shake=[dict(t=round(to + 0.5, 3), amp=0.06, dur=0.3)])
    d['dirs'] = {'zack': '0>determined'}

    d = shot('tw02_for', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(leaves=78.0, lock=False, ballot=False) + [P('lock', 'lightest/padlock', (LOCK[0] - 0.4, 0.45, LOCK[2]), (0, -60, 90))]
    d['actors'] = giants() + [kid(g(-1.4, 3.4), turn3(g(-1.4, 3.4), g(-6.0, 13.0), BG0, 45), poses=[dict(t=0, pose='recoil')], look=[dict(t=0, yaw=0, pitch=-12)])]
    d['actors'][-1]['rotY'] = TO_GATE + 30
    d['actors'][-1]['poses'] = [dict(t=0, pose='point')]
    d['camera'] = dict(keys=push(T, g(-6.0, 13.0, 2.6), g(4.5, -24.0, 20.0), 56, d=1.6), handheld=0.35)
    d['dirs'] = {'zack': '0>determined_grin', 'cg': '0>shocked', 'bg': '0>neutral'}

    # ================= 23-24: everybody gasped; somebody dropped a trumpet; three, two, one
    d = shot('tx01_gasp', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(leaves=78.0, lock=False)
    d['actors'] = eggs(gi=False) + townsfolk(skip=('kid',), gpa={'poses': [dict(t=0, pose='stand')]}, baker={'poses': [dict(t=0, pose='recoil')]},
                                              fig={'poses': [dict(t=0, pose='recoil')]}, mayor={'poses': [dict(t=0, pose='recoil')]})
    d['crowd'] = [plaza_crowd(5, 14, faces=('shocked', 'scared'), poses=('recoil', 'stand'))]
    d['_crowd'] = 'gasped>gasp'
    d['camera'] = dict(keys=push(T, g(0.6, 3.0, 3.6), g(0.2, 18.0, 4.2), 42, d=2.4), handheld=0.4)
    d['dirs'] = {'gpa': '0>smile_small', 'baker': '0>shocked_big', 'fig': '0>gasp', 'mayor': '0>shocked_big', 'ice': '0>shocked'}

    d = shot('tx02_trumpet', TOWN, NIGHT, close=True, **G)
    T = d['T']
    td = R(d, 'dropped', 23)
    tp0 = g(3.6, 15.8, 3.4)
    d['props'] = gate_props(leaves=78.0, lock=False) + [keyed('tr', 'giants/trumpet', [(0, tp0, (0, 90, 0)), (td, tp0, (0, 90, 0)), (td + 0.4, (tp0[0], 0.3, tp0[2]), (0, 120, 80)),
                                                                                      (T + 1, (tp0[0], 0.3, tp0[2]), (0, 120, 80))])]
    d['actors'] = [extra(0, g(3.2, 17.0), TO_GATE, pose='stand', face='shocked_big', seed=35, poses=[dict(t=0, pose='hold_look'), dict(t=round(td, 3), pose='recoil')])]
    d['qc_ignore'] = ['prop_not_held']
    d['camera'] = dict(keys=push(T, g(1.0, 9.0, 4.0), g(3.2, 16.0, 2.6), 46, d=1.0), handheld=0.05)
    d['dirs'] = {'x35_0': '0>shocked_big'}

    d = shot('ty01_count', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(leaves=78.0, lock=False)
    d['actors'] = giants() + [kid(g(0.5, 1.5), TO_GATE + 30, poses=[dict(t=0, pose='stand')], look=[dict(t=0, yaw=-10, pitch=24)])]
    d['bursts'] = town_bursts(T, 23, n=3)
    d['camera'] = dict(keys=push(T, g(0.0, 42.0, 9.0), g(0.0, -10.0, 17.0), 50, d=3.0), handheld=0.04,
                       shake=[dict(t=round(R(d, w, 24), 3), amp=0.04, dur=0.2) for w in ('three', 'two', 'one')])
    d['dirs'] = {'zack': '0>nervous_sweat'}

    # ================= 25: the blanket fell off: a giant baby in a diaper, a sash that said NEW
    BABY = BG0
    d = shot('tz01_fell', TOWN, NIGHT, **G)
    T = d['T']
    tsw = 0.22
    under = (BG0[0], -60.0, BG0[2])
    d['props'] = gate_props(leaves=78.0, lock=False) + [keyed('heap', 'giants/blanket_heap', [(0, (BABY[0], -20, BABY[2]), (0, 0, 0)), (tsw - 0.01, (BABY[0], -20, BABY[2]), (0, 0, 0)),
                                                                                               (tsw, (BABY[0] + 2.0, 0.0, BABY[2]), (0, 20, 0)), (T + 1, (BABY[0] + 2.0, 0.0, BABY[2]), (0, 20, 0))])]
    d['actors'] = [blanket_giant(BABY, TO_TOWN, move=[dict(t=-1, pos=list(BABY)), dict(t=tsw - 0.02, pos=list(BABY)), dict(t=tsw, pos=list(under), cut=True), dict(t=99, pos=list(under))]),
                   baby(BABY, TO_TOWN, move=[dict(t=-1, pos=list(under)), dict(t=tsw - 0.02, pos=list(under)), dict(t=tsw, pos=list(BABY), cut=True), dict(t=99, pos=list(BABY))],
                        poses=[dict(t=0, pose='umbrella')])]
    d['qc_ignore'] = ['actor_overlap', 'foot_float', 'actor_in_geometry']
    d['bursts'] = [dust(tsw + 0.02 * k, g(11.5 + (k - 3) * 2.0, -12.0, 2.0 + k), n=20, spread=5.0, size=1.0) for k in range(6)]
    d['camera'] = dict(keys=push(T, g(-6.0, 12.5, 2.8), g(9.5, -28.0, 22.0), 56, d=2.0), handheld=0.35, shake=[dict(t=tsw, amp=0.2, dur=0.45)])
    d['dirs'] = {'baby': '0>happy', 'bg': '0>neutral'}

    d = shot('tz02_baby', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(leaves=78.0, lock=False) + [P('heap', 'giants/blanket_heap', (BABY[0] + 2.0, 0.0, BABY[2]), (0, 20, 0))]
    d['actors'] = [baby(BABY, TO_TOWN, poses=[dict(t=0, pose='umbrella')])]
    d['bursts'] = fireworks(T + 0.4, g(10, -45, 50), seed=24, n=2, span=(10, 4), big=2.0)
    d['camera'] = dict(keys=push(T, g(-4.0, -4.0, 16.0), g(10.5, -28.0, 32.0), 52, d=2.2), handheld=0.35)
    d['dirs'] = {'baby': '0>happy, baby>big_laugh'}

    d = shot('tz03_giantbaby', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(leaves=78.0, lock=False) + [P('heap', 'giants/blanket_heap', (BABY[0] + 2.0, 0.0, BABY[2]), (0, 20, 0))]
    d['actors'] = [baby(BABY, TO_TOWN, poses=[dict(t=0, pose='umbrella')]), cake_giant(), kid(g(-1.6, 4.0), face_to(g(-1.6, 4.0), g(-7.5, 12.0)), poses=[dict(t=0, pose='recoil')])]
    d['camera'] = dict(keys=push(T, g(-6.5, 13.0, 2.6), g(5.0, -20.0, 17.0), 56, d=1.2), handheld=0.35)
    d['dirs'] = {'baby': '0>grin', 'cg': '0>shocked_big', 'zack': '0>huge_shock'}

    d = shot('tz04_diaper', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(leaves=78.0, lock=False) + [P('heap', 'giants/blanket_heap', (BABY[0] + 2.0, 0.0, BABY[2]), (0, 20, 0))]
    d['actors'] = [baby(BABY, TO_TOWN, poses=[dict(t=0, pose='umbrella')])]
    d['camera'] = dict(keys=push(T, g(2.0, -7.0, 14.0), g(11.5, -28.0, 10.0), 50, d=1.4), handheld=0.04)
    d['dirs'] = {'baby': '0>grin'}

    d = shot('tz05_sash', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props(leaves=78.0, lock=False)
    d['actors'] = [baby(BABY, TO_TOWN, poses=[dict(t=0, pose='umbrella')])]
    d['camera'] = dict(keys=push(T, g(8.0, -9.0, 20.0), g(11.5, -28.0, 18.5), 44, d=3.0), handheld=0.04)
    d['dirs'] = {'baby': '0>happy'}

    # ================= 26: he swung his broom; the old year swept away like dust; the calendar flipped, January 1st
    d = shot('ua01_swung', TOWN, NIGHT, **G)
    T = d['T']
    tsw = R(d, 'swung', 26)
    d['props'] = gate_props(leaves=78.0, lock=False) + [P('heap', 'giants/blanket_heap', (BABY[0] + 2.0, 0.0, BABY[2]), (0, 20, 0))]
    d['actors'] = [baby(BABY, TO_TOWN, poses=[dict(t=0, pose='umbrella'), dict(t=round(tsw, 3), pose='point_side', fast=True)])]
    d['bursts'] = [dust(tsw + 0.05 * k, g(11.5 - 3.0 * k, -8.0, 2.0), n=22, spread=5.0, size=1.1) for k in range(6)]
    d['camera'] = dict(keys=push(T, g(-7.0, 13.0, 2.8), g(6.5, -28.0, 21.0), 58, d=1.8), handheld=0.4, shake=[dict(t=round(tsw + 0.1, 3), amp=0.15, dur=0.4)])
    d['dirs'] = {'baby': '0>determined_grin'}

    d = shot('ua02_swept', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(leaves=78.0, lock=False)
    d['bursts'] = [dust(0.05 * k, g(8.0 - 2.5 * k, -6.0 + (k % 3), 1.0 + 0.8 * k), n=26, spread=6.0, size=1.2, life=1.6) for k in range(12)] + \
        [sparkle(0.3 + 0.1 * k, g(-4.0 - 2 * k, -10, 6 + 2 * k), '#9a9aa6', n=20, size=0.8, spread=6.0, life=1.6) for k in range(6)]
    d['actors'] = [cake_giant()]
    d['camera'] = dict(keys=push(T, g(2.0, 26.0, 9.0), g(-4.0, -16.0, 10.0), 52, d=1.6, side=1.0), handheld=0.05)
    d['dirs'] = {'cg': '0>shocked_big'}

    d = shot('ua03_dust', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(leaves=78.0, lock=False)
    d['bursts'] = [sparkle(0.05 + 0.1 * k, g(-2.0 + 2 * k, -14 + k, 20 + 4 * k), '#b8b8c6', n=24, size=0.9, spread=7.0, life=1.6) for k in range(6)] + \
        fireworks(T + 0.4, g(0, -40, 52), seed=25, n=2, span=(14, 6), big=2.0)
    d['camera'] = dict(keys=push(T, g(-3.0, -4.0, 8.0), g(7.2, -28.0, 28.0), 60, d=1.6, rise=1.0), handheld=0.4)
    d['dirs'] = {'baby': '0>yell_happy'}
    d['actors'] = [baby(BABY, TO_TOWN, poses=[dict(t=0, pose='point_side')])]

    d = shot('ua04_flipped', TOWN, NIGHT, close=True, **G)
    T = d['T']
    tf = R(d, 'flipped', 26) - 0.1
    page = keyed('pg', 'giants/cal_page', [(0, g(0, 0.16, 31.55), (0, 0, 0)), (tf, g(0, 0.16, 31.55), (0, 0, 0)),
                                             (tf + 0.35, g(0, 0.16, 31.55), (0, 0, -175)), (tf + 0.55, g(0, 0.16, 31.55), (0, 0, -175)),
                                             (tf + 0.56, g(0, 0.16, -40.0), (0, 0, -175)), (T + 1, g(0, 0.16, -40.0), (0, 0, -175))])
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False) + [page]
    d['bursts'] = [gold(tf + 0.15, g(0, 1.5, 27.5), n=40, spread=5.0)] + fireworks(T + 0.4, g(0, -20, 34), seed=26, n=2, span=(10, 4), big=1.6)
    d['camera'] = dict(keys=push(T, g(-1.0, 17.0, 26.0), CALC, 46, d=2.0), handheld=0.04)

    d = shot('ua05_jan1', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False)
    d['actors'] = [baby(BABY, TO_TOWN, poses=[dict(t=0, pose='cheer')]), cake_giant()] + eggs(gi=False) + townsfolk(skip=('kid',), kid_=False)
    d['crowd'] = [plaza_crowd(5, 14, faces=('awe', 'cheering'), poses=('look_up', 'cheer'))]
    d['bursts'] = town_bursts(T, 27, n=4, big=2.4)
    d['camera'] = dict(keys=push(T, g(-2.0, 50.0, 12.0), g(0.0, -6.0, 18.0), 50, d=3.0), handheld=0.04)
    d['dirs'] = {'baby': '0>big_laugh', 'cg': '0>shocked'}

    # ================= 27: the cake giant's party hat slid off: underneath, old, wrinkly, tired: the Old Year in a costume
    d = shot('ub01_hat', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False)
    d['actors'] = [cake_giant(look=[dict(t=0, yaw=0, pitch=0), dict(t=0.6, yaw=-10, pitch=-8)])]
    d['camera'] = dict(keys=on('cg', T, -70, dist=5.0, push_=0.8, dy=0.6, pitch=3), handheld=0.04, focus='cg.Head')
    d['dirs'] = {'cg': '0>shocked, hat>nervous_sweat'}

    d = shot('ub02_slid', TOWN, NIGHT, close=True, **G)
    T = d['T']
    ht = hat_top(CG0)
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False) + [keyed('hatf', 'giants/hat_free', [(0, ht, (0, 0, 0)), (0.12, (ht[0], ht[1] - 0.3, ht[2] + 1.0), (0, 0, -14)),
                                                                                                   (0.45, (ht[0] - 6.0, ht[1] - 8.0, ht[2] + 7.0), (30, 0, -60)),
                                                                                                   (0.9, (ht[0] - 10.0, 2.0, ht[2] + 9.0), (80, 0, -120)),
                                                                                                   (T + 1, (ht[0] - 10.0, 2.0, ht[2] + 9.0), (80, 0, -120))], size=GS)]
    d['actors'] = [old_year(look=[dict(t=0, yaw=0, pitch=0), dict(t=0.4, yaw=0, pitch=-10)])]
    d['qc_ignore'] = ['prop_not_held', 'actor_in_geometry']
    d['camera'] = dict(keys=on('oy', T, -80, dist=5.6, push_=0.6, dy=0.4, pitch=4), handheld=0.06, focus='oy.Head', shake=[dict(t=0.05, amp=0.1, dur=0.3)])
    d['dirs'] = {'oy': '0>shocked, 0.4>sad'}

    d = shot('ub03_old', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False)
    d['actors'] = [old_year()]
    d['camera'] = dict(keys=WU('oy', T, -98, dist=6.6, push_=1.4, yaw2=-88), handheld=0.3, focus='oy.Head')
    d['dirs'] = {'oy': '0>sad, old>tired'}

    d = shot('ub04_wrinkly', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False)
    d['actors'] = [old_year(look=[dict(t=0, yaw=0, pitch=-12)])]
    d['camera'] = dict(keys=CU('oy', T, -105, dist=3.8, push_=0.8, dy=0.1), handheld=0.04, focus='oy.Head')
    d['dirs'] = {'oy': '0>tired, tired>sad_wobble'}

    d = shot('ub05_costume', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False) + [P('hatf', 'giants/hat_free', (CG0[0] - 10.0, 2.0, CG0[2] + 9.0), (80, 0, -120), size=GS)]
    d['actors'] = [old_year(), baby(BABY, TO_TOWN, poses=[dict(t=0, pose='umbrella')]), kid(g(1.4, 4.0), face_to(g(1.4, 4.0), g(6.5, 12.0)))]
    d['qc_ignore'] = ['prop_not_held']
    d['camera'] = dict(keys=push(T, g(6.5, 13.0, 2.6), g(-5.0, -20.0, 17.0), 56, d=1.2), handheld=0.35)
    d['dirs'] = {'oy': '0>tired', 'baby': '0>happy', 'zack': '0>shocked_big, 0.6>sad'}

    # ================= 28: he looked down at me and whispered, "I just wanted one more day."
    d = shot('uc01_looked', TOWN, NIGHT, **G, qc_ignore=['face_back'])
    T = d['T']
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False)
    d['actors'] = [old_year(look=[dict(t=0, yaw=0, pitch=-6), dict(t=0.3, yaw=8, pitch=-34)]), kid(g(1.8, 4.2), turn3(g(1.8, 4.2), g(6.5, 12.6), CG0, 55), look=[dict(t=0, yaw=0, pitch=-12)])]
    d['camera'] = dict(keys=push(T, g(6.5, 12.6, 3.0), g(-5.2, -20.0, 19.5), 54, d=1.0), handheld=0.35)
    d['dirs'] = {'oy': '0>sad', 'zack': '0>sad'}

    d = shot('uc02_whisper', TOWN, NIGHT, close=True, talk=True, say=[('oy', 28, 'i', 28, 'day')], **G)
    T = d['T']
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False)
    d['actors'] = [old_year(look=[dict(t=0, yaw=8, pitch=-30)])]
    d['camera'] = dict(keys=CU('oy', T, -75, dist=3.6, push_=0.6, dy=0.0, pitch=-6), handheld=0.03, focus='oy.Head')
    d['dirs'] = {'oy': '0>sad_wobble, day>teary'}

    # ================= 29: half the town still says I should have picked the cake
    d = shot('ud01_half', TOWN, NIGHT, **G)
    T = d['T']
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False)
    d['actors'] = eggs(gi=False) + townsfolk(skip=('kid',), baker={'poses': [dict(t=0, pose='cross_arms')]}, mayor={'poses': [dict(t=0, pose='cross_arms')]},
                                              fig={'poses': [dict(t=0, pose='cheer')]}, gpa={'poses': [dict(t=0, pose='clap')]})
    d['crowd'] = [plaza_crowd(5, 7, faces=('cheering',), poses=('cheer', 'clap'), area=(-10.0, 9.5, 0.0, 31.0)),
                  plaza_crowd(8, 7, faces=('pout', 'angry'), poses=('cross_arms', 'stand'), area=(1.0, 9.5, 10.0, 31.0))]
    d['camera'] = dict(keys=push(T, g(0.6, 3.0, 3.6), g(0.2, 18.0, 4.2), 44, d=2.2), handheld=0.35)
    d['dirs'] = {'baker': '0>pout', 'mayor': '0>angry', 'fig': '0>cheering', 'gpa': '0>happy'}

    d = shot('ud02_cake', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props(cal='jan', leaves=78.0, lock=False)
    d['actors'] = [kid(g(-1.0, 1.5), TO_GATE - 150, poses=[dict(t=0, pose='shrug')], look=[dict(t=0, yaw=0, pitch=0)]), old_year()]
    d['camera'] = dict(keys=WU('zack', T, -66, dist=7.2, push_=1.2, yaw2=-56), handheld=0.35, focus='zack.Head')
    d['dirs'] = {'zack': '0>side_eye, cake>smug_grin'}

    # ================= 30: next year, when the knocking starts, it's my turn again. Because (-> the hook frame)
    d = shot('ue01_next', TOWN, NIGHT, cont={'break': True}, **G)
    T = d['T']
    tk_ = R(d, 'knocking', 30)
    kt = [tk_ + 0.2 * k for k in range(3)]
    rattle = [(0, 0.0)] + [(t + dt, a) for t in kt for dt, a in ((0.0, 0.0), (0.05, 3.0), (0.12, -1.5), (0.18, 0.0))]
    d['props'] = gate_props(leaves=rattle)
    d['actors'] = [kid(g(0.0, 10.4), TO_GATE, look=[dict(t=0, yaw=0, pitch=10)])]
    d['bursts'] = town_bursts(T, 28, n=2) + [dust(t, g(0, -1.5, 8.0), n=16, spread=4.0) for t in kt]
    d['camera'] = dict(keys=WU('zack', T, 112, dist=7.4, push_=0.9, yaw2=100), handheld=0.35, shake=[dict(t=round(t, 3), amp=0.1, dur=0.25) for t in kt])
    d['dirs'] = {'zack': '0>neutral, knocking>determined'}

    d = shot('ue02_turn', TOWN, NIGHT, close=True, **G)
    T = d['T']
    d['props'] = gate_props()
    d['actors'] = giants() + [kid(KID_LOCK, 180, poses=[dict(t=0, pose='point_side')], look=[dict(t=0, yaw=25, pitch=8)])]
    d['camera'] = dict(keys=WU('zack', T, -152, dist=7.2, push_=1.6, yaw2=-142), handheld=0.35, focus='zack.Head')
    d['dirs'] = {'zack': '0>determined_grin'}

    # the loop: swing back to the hook camera (the same gate, giants and kid), landing on the hook's first frame
    d = shot('ue03_loop', TOWN, NIGHT, **G)
    T = d['T']
    dur = d['dur']
    hook_shot(d, T, loop=True)
    h0 = cam(0, HOOK_EYE, HOOK_TGT, HOOK_FOV)
    d['camera'] = dict(keys=[cam(0, (HOOK_EYE[0] - 8.0, HOOK_EYE[1] + 6.0, HOOK_EYE[2] + 8.0), (HOOK_TGT[0], HOOK_TGT[1] + 4.0, HOOK_TGT[2] + 4.0), HOOK_FOV),
                             dict(h0, t=round(dur, 3), ease='inOutSine'), dict(h0, t=round(T, 3))], handheld=0.03)
    return SHOTS

# ------------------------------------------------------------------ faces + talk (faces_v2 approach)
FAM = {
    'scared': ['nervous_sweat', 'scared', 'shocked_big', 'gasp'], 'shocked': ['shocked_big', 'gasp', 'shocked'], 'shocked_big': ['gasp', 'shocked', 'nervous_sweat'],
    'gasp': ['shocked', 'shocked_big'], 'nervous_sweat': ['scared', 'nervous_sweat', 'gasp'], 'happy': ['grin', 'big_laugh', 'happy', 'smile_small'],
    'cheering': ['yell_happy', 'starry_eyes', 'cheering', 'big_laugh'], 'yell_happy': ['cheering', 'big_laugh', 'starry_eyes'], 'big_laugh': ['grin', 'yell_happy', 'happy'],
    'grin': ['smug_grin', 'happy', 'wink', 'grin'], 'smug': ['smug_grin', 'side_eye', 'smug'], 'smug_grin': ['smug', 'wink', 'side_eye'], 'wink': ['grin', 'smug_grin'],
    'angry': ['furious', 'angry', 'gritted'], 'furious': ['angry', 'gritted'], 'gritted': ['determined', 'cringe', 'gritted'],
    'sad': ['sad_wobble', 'sad', 'pout'], 'sad_wobble': ['sad', 'pout', 'crying'], 'crying': ['sad_wobble', 'crying'], 'pout': ['side_eye', 'sad', 'pout'],
    'tired': ['side_eye', 'tired', 'sleepy'], 'determined': ['determined_grin', 'determined', 'gritted'], 'determined_grin': ['determined', 'smug_grin'],
    'neutral': ['side_eye', 'smile_small', 'neutral'], 'smile_small': ['happy', 'smile_small', 'grin'], 'confused': ['squint_doubt', 'confused', 'side_eye'],
    'squint_doubt': ['confused', 'side_eye'], 'side_eye': ['squint_doubt', 'smug', 'side_eye'], 'awe': ['starry_eyes', 'awe', 'heart_eyes'],
    'starry_eyes': ['awe', 'yell_happy', 'big_laugh'], 'relieved': ['happy', 'relieved', 'smile_small'], 'whisper': ['side_eye', 'whisper'],
    'cringe': ['gritted', 'nervous_sweat', 'cringe'],
}
CROWD_POOL = {'cheering': ['yell_happy', 'starry_eyes', 'big_laugh'], 'happy': ['grin', 'smile_small'], 'awe': ['starry_eyes', 'gasp'],
              'angry': ['furious', 'squint_doubt'], 'shocked': ['shocked_big', 'gasp'], 'scared': ['nervous_sweat', 'gasp'], 'confused': ['squint_doubt']}
REACT = {'cheer': ['yell_happy', 'starry_eyes', 'big_laugh', 'cheering'], 'gasp': ['shocked_big', 'gasp', 'shocked']}
BG = re.compile(r'^(x\d+_|nk\d)')
TALKED = []


def norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower())


def syl(w):
    w = norm(w).replace("'", '')
    if not w:
        return 1
    n = len(re.findall(r'[aeiouy]+', w))
    if w.endswith('e') and n > 1 and not w.endswith(('le', 'ee')):
        n -= 1
    return max(1, min(n, 5))


def hsh(*a):
    s = 0
    for x in a:
        s = (s * 131 + sum(map(ord, str(x)))) % 1000003
    return s


def find(ws, anchor, after):
    for exact in (True, False):
        for w in ws:
            if w['lt'] < after - 1e-6:
                continue
            if (w['text'] == anchor) if exact else (norm(w['text']) == norm(anchor)):
                return w['lt']
    return None


def parse(dirn, ws, dur, name):
    keys, after = [], -9
    for it in re.split(r',\s+(?=(?:(?!, ).)*>)', dirn):
        a, f = it.strip().rsplit('>', 1)
        big = f.endswith('!')
        f = f.rstrip('!')
        try:
            t = float(a)
            num = True
        except ValueError:
            num = False
            t = find(ws, a, after)
            if t is None:
                print(f'   ! {name}: anchor not found: {a}')
                continue
            t -= 0.05
        t = max(0.0, min(t, dur - 0.1))
        after = t if num else t + 0.06
        keys.append(dict(t=round(t, 3), face=f, **({'ant': 1} if big and t > 0.25 else {})))
    return keys


def fill(keys, ws, dur, seed, gap=1.55):
    keys = sorted(keys, key=lambda k: k['t'])
    out = []
    for k in keys:
        if out and k['t'] - out[-1]['t'] < 0.28:
            if k.get('ant'):
                out[-1] = k
            continue
        out.append(k)
    res = []
    starts = [w['lt'] for w in ws]
    for j, k in enumerate(out):
        res.append(k)
        nxt = out[j + 1]['t'] if j + 1 < len(out) else dur
        cur, t, n = k['face'], k['t'], 0
        fam = FAM.get(cur, [cur])
        while nxt - t > gap + 0.35:
            tt = t + min(1.3 + ((seed + n * 7) % 5) * 0.1, (nxt - t) / 2)
            near = [s for s in starts if abs(s - tt) < 0.3 and s - t > 0.6 and nxt - s > 0.5]
            if near:
                tt = min(near, key=lambda s: abs(s - tt)) - 0.05
            opts = [f for f in fam if f != cur] or [cur]
            nf = opts[(seed + n) % len(opts)]
            if nf == 'crying' and cur != 'sad_wobble':
                nf = opts[0]
            res.append(dict(t=round(tt, 3), face=nf))
            cur, t, n = nf, tt, n + 1
    ded = []
    for k in res:
        if ded and k['face'] == ded[-1]['face']:
            continue
        ded.append(k)
    return ded


def faces_and_talk(d, s):
    T0, dur = d['t0'], s['duration']
    ws = [dict(w, lt=round(w['start'] - T0, 3), le=round(w['end'] - T0, 3)) for w in WORDS if -0.05 <= w['start'] - T0 < dur]
    said = {}
    for who, l0, w0, l1, w1 in d.get('say', []):
        a_ = next(w for w in ws if w['line'] == l0 and norm(w['text']).replace("'", '') == w0.replace("'", '') or (w['line'] == l0 and norm(w['text']) == w0))
        b_ = next(w for w in ws if w['line'] == l1 and w['lt'] >= a_['lt'] and norm(w['text']).replace("'", '') == w1.replace("'", ''))
        said.setdefault(who, []).extend([w for w in ws if a_['lt'] - 1e-6 <= w['lt'] <= b_['lt'] + 1e-6])
    quoted = {w['lt'] for v in said.values() for w in v}
    nch = 0
    for a in s.get('actors', []):
        aid = a['id']
        seed = hsh(d['name'], aid)
        dirs = d['dirs']
        if aid in dirs:
            keys = parse(dirs[aid], ws, dur, d['name'])
        elif '*' in dirs:
            keys = parse(dirs['*'], ws, dur, d['name'])
            rnd = random.Random(seed)
            for k in keys:
                if k['t'] > 0:
                    k['t'] = round(min(dur - 0.1, k['t'] + rnd.uniform(0.0, 0.45)), 3)
        else:
            keys = a.get('faces') or [dict(t=0, face='neutral')]
        keys = fill(keys, ws, dur, seed, gap=1.55 if not BG.match(aid) else 2.2)
        a['faces'] = keys
        # owner, Dec 22: mouths stay still by default (expression faces do the acting); the mouth moves only on the few
        # shots marked talk=True (the big lines + a zoom close-up): the speaker of a quoted line, or Blokko's narration
        mine = said.get(aid) if d.get('talk') else None
        if aid == 'leo' and d.get('talk') == 'narr':
            mine = [w for w in ws if w['lt'] not in quoted] + (said.get('leo') or [])
        if mine:
            TALKED.append((d['name'], aid))
            a['talk'] = [[round(max(0, w['lt']), 3), round(min(dur, max(w['le'], w['lt'] + 0.08)), 3), syl(w['text'])]
                         for w in sorted(mine, key=lambda w: w['lt']) if w['le'] > 0]
        if not BG.match(aid):
            nch += len(keys) - 1
    for c in s.get('crowd', []):
        base = [f for f in c['faces'] if isinstance(f, str)]
        pool = list(base)
        for f in base:
            for x in CROWD_POOL.get(f, [])[:2]:
                if x not in pool:
                    pool.append(x)
        reacts = []
        if d.get('_crowd'):
            an, kind = d['_crowd'].rsplit('>', 1)
            t = d.get('_crowd_t') if d.get('_crowd_t') is not None else find(ws, an, -1)
            if t is not None:
                reacts.append(dict(t=round(max(0, t - 0.05), 3), pool=REACT[kind], frac=0.8, spread=0.55, hold=1.5))
        c['faces'] = pool + reacts
    return nch


# ------------------------------------------------------------------ feet on the floor (mom_power gen_shots fix_actor)
POSE_SINK = {'fall': 0.201, 'hang_two': 0.176, 'jump': 0.17, 'hang': 0.156, 'reach_down': 0.152, 'cower': 0.145, 'check_glove': 0.144,
             'walk': 0.143, 'float': 0.134, 'walk_finger': 0.132, 'boo': 0.114, 'run': 0.112, 'carry': 0.111, 'float_cross': 0.111,
             'power_up': 0.105, 'shrug_sad': 0.099, 'hero_hover': 0.094, 'point_down': 0.094, 'shout': 0.093, 'whisper': 0.092, 'climb': 0.09}
CROWD_SWAP = {'cower': 'sad', 'shout': 'cheer_one', 'shrug_sad': 'sad'}


def lift_of(pose):
    return round(max(0.0, POSE_SINK.get(pose, 0) - 0.04), 3)


def fix_actor(a):
    poses = a.get('poses') or [dict(t=0, pose='stand')]
    for k in poses[1:]:
        if k.pop('fast', False):   # a deliberate quick beat (the hands, push-ups, presses): small swing, short blend
            k['blend'] = max(k.get('blend', 0.15), 0.12)
        else:
            k['blend'] = max(k.get('blend', 0.5), 0.55)  # qa_motion: shorter blends pop the arms (>14 deg/frame)
    for q in poses:
        if q['pose'] == 'cower':
            q['pose'] = 'cross_arms'
    if a.pop('float', None) is not None:   # falling / flying: no floor to stand on
        return
    if a.get('parent') or a['id'].startswith(('s', 'walk')) and re.match(r'^s\d', a['id']):
        return
    if any(q['pose'].startswith('sit') or q['pose'] in ('kneel_reach',) for q in poses):
        return
    if a.get('move'):
        for k in a['move']:
            if abs(k['pos'][1]) < 0.05 or abs(k['pos'][1] - 0.7) < 0.05 or abs(k['pos'][1] - 0.6) < 0.05 or abs(k['pos'][1] - 1.5) < 0.05:
                pz = ([q for q in poses if q['t'] <= k['t'] + 1e-6] or poses)[-1 if k['t'] >= 0 else 0]['pose']
                if pz not in ('walk', 'run', 'walk_finger'):
                    k['pos'][1] = round(k['pos'][1] + lift_of(pz), 3)
        return
    if not any(lift_of(q['pose']) for q in poses):
        return
    y0, keys = a['pos'][1], []
    for i, q in enumerate(poses):
        L = lift_of(q['pose'])
        if i == 0:
            keys.append(dict(t=-1.0, pos=[a['pos'][0], y0 + L, a['pos'][2]]))
        else:
            prevL = keys[-1]['pos'][1]
            keys.append(dict(t=round(q['t'] - q['blend'], 3), pos=[a['pos'][0], prevL, a['pos'][2]]))
            keys.append(dict(t=round(q['t'], 3), pos=[a['pos'][0], round(y0 + L, 3), a['pos'][2]]))
    keys.append(dict(t=99, pos=list(keys[-1]['pos'])))
    a['move'] = keys
    a.setdefault('gait', False)


def spacing_check(d, s):
    """owner, Dec 22: no overlapping bodies (except a hug). Warn when two actors' feet come closer than MIN_GAP at the
    start or end of the shot (centres; ~a body width of air between R6 kids at scale 0.86-1)."""
    acts = s.get('actors', [])
    def where(a, t):
        mv = a.get('move')
        if not mv:
            return a['pos']
        ks = sorted([k for k in mv if k['t'] <= t], key=lambda k: k['t'])
        return (ks[-1] if ks else mv[0])['pos']
    for i in range(len(acts)):
        for j in range(i + 1, len(acts)):
            a, b = acts[i], acts[j]
            if {a['id'], b['id']} <= set(d.get('hug', ())) or a.get('parent') or b.get('parent'):
                continue
            if min(a.get('scale', 1), b.get('scale', 1)) >= 3:      # the two giants stand side by side outside the gate
                continue
            for t in (0.0, s['duration']):
                p, q = where(a, t), where(b, t)
                dist = math.hypot(p[0] - q[0], p[2] - q[2])
                gap = 2.2 * (a.get('scale', 1) + b.get('scale', 1))
                if dist < gap and abs(p[1] - q[1]) < 3.0:
                    print(f"   ! SPACE {d['name']}: {a['id']} - {b['id']} {dist:.1f} studs apart at t {t:.1f}")


def finish(d):
    for a in d.get('actors', []):
        a['rotY'] = round(((a.get('rotY', 0) + 180) % 360) - 180, 1)   # motion.js springs the heading: keep it in -180..180
        fix_actor(a)
    for c in d.get('crowd', []):
        c['poses'] = list(dict.fromkeys(CROWD_SWAP.get(p, p) for p in c['poses']))
    T = round(d['dur'] + HANDLE + d.get('dur_extra', 0), 3)
    s = dict(name=d['name'], duration=T, fps=FPS, size=[1080, 1920], set=d['set'], light=d['light'], ground=False, dress=False,
             t_start=d['t0'], t_end=d['t1'], saturation=0.1)
    if d.get('look2'):
        s['look2'] = d['look2']
    for k in ('setStrip', 'lights', 'lightScale', 'lightKeys', 'fill'):
        if d.get(k) is not None:
            s[k] = d[k]
    for k in ('props', 'actors', 'crowd', 'bursts', 'camera'):
        if d.get(k):
            s[k] = d[k]
    sc = {a['id']: a.get('scale', 1.0) for a in s.get('actors', [])}
    for k in s['camera']['keys']:   # orbit cameras on a giant: offsets and distance grow with the actor
        if 'look' in k and sc.get(k['look'].split('.')[0], 1.0) != 1.0:
            f = sc[k['look'].split('.')[0]]
            k['off'] = [round(o * f, 3) for o in k['off']]
            k['orbit'] = [k['orbit'][0], k['orbit'][1], round(k['orbit'][2] * f, 3)]
    W = d.get('wide', 1.0)   # portrait frames: pull every non-CU camera back so bodies read full
    for k in s['camera']['keys']:
        if 'look' in k:   # orbit keys follow an actor: distance already chosen
            continue
        e, g = k['pos'], k['target']
        k['pos'] = [round(g[i] + (e[i] - g[i]) * W, 2) for i in range(3)]
        k['fov'] = min(55, max(40, k['fov']))
        p = pitch_of(k)
        if abs(p) > 5.01 and not d.get('pitch_ok'):
            print(f"   ! PITCH {d['name']}: camera pitch {p:.1f} deg outside +-5")
    s['camera'].setdefault('bokeh', 0)
    if d['name'] not in CAM_LOCKED:   # owner, Dec 23: the camera is alive (slight handheld) in every shot but the approved cold open + loop
        s['camera']['handheld'] = max(HAND_MIN, s['camera'].get('handheld', 0))
        for p in s.get('props', []):                   # things that appear out of the ground pop in place (the spline used to overshoot: they floated)
            for k0, k1 in zip(p.get('keys', []), p.get('keys', [])[1:]):
                if abs(k0['pos'][1] - k1['pos'][1]) > 15 and k1['t'] - k0['t'] < 0.1:
                    k1['cut'] = True
    if d.get('cont'):
        s['cont'] = d['cont']
    hug = d.get('hug') or []
    if hug:
        ids = [a['id'] for a in s.get('actors', [])]
        s['qc'] = dict(hug=[[x, y] for i, x in enumerate(hug) for y in hug[i + 1:] if x in ids and y in ids])
    if d.get('qc_ignore'):
        s.setdefault('qc', {})['ignore'] = sorted(set(d['qc_ignore']))
    spacing_check(d, s)
    nch = faces_and_talk(d, s)
    return s, nch








# ------------------------------------------------------------------ edit file
def ws_(word, line, k=0, dt=0.0):
    try:
        return round(wt(word, line, k) + dt, 3)
    except IndexError:
        return round(LINES[line]['start'] + dt, 3)


PINK, BLUE, GOLDC, GRAY, GREEN, RED = '#ff7ab8', '#8fd8ff', '#ffcd40', '#c8ccd6', '#7affc8', '#ff5a5a'
KEYWORDS = {'GIANTS': GOLDC, 'GIANT': GOLDC, "GIANT'S": GOLDC, 'GATE,': '#c8b8ff', 'GATE': '#c8b8ff', 'NEW': GREEN, "YEAR'S": GREEN, 'YEAR,': GREEN,
            'FAKE.': RED, 'FAKE,': RED, 'CALENDAR': GOLDC, 'FLIPS.': GOLDC, 'FLIPPED,': GOLDC, 'DECEMBER': RED, '31ST': RED, 'FOREVER.': RED,
            'BIRTHDAYS,': PINK, 'SUMMER.': GOLDC, 'GRANDPA': '#ffa64a', "GRANDPA'S": '#ffa64a', 'SNACKS': PINK, 'ME.': GREEN,
            'NICE': PINK, 'GROUNDED."': RED, 'DAD.': '#ffffff', 'CLOSER."': BLUE, 'BOOM,': RED, 'BOOM.': RED, 'AMAZING.': GOLDC,
            'HAT,': GOLDC, 'SMILE,': GOLDC, 'CAKE': PINK, 'CAKE,': PINK, 'CAKE.': PINK, 'CAKE."': PINK, 'BUS': PINK, 'SPARKLERS.': GOLDC,
            'COTTON': PINK, 'CANDY.': PINK, 'NAME.': GOLDC, 'GRAY': GRAY, 'BLANKET': GRAY, 'BLANKET,': GRAY, 'HOOD': GRAY, 'BROOM.': '#e0b860',
            'BROOM,': '#e0b860', 'GRUNTED.': GRAY, 'LOCK,': GOLDC, 'MIDNIGHT,': '#c8b8ff', 'SHADOW,': BLUE, 'CANDLES': GOLDC, '"12:31."': RED,
            'SOCKS': BLUE, 'DUCKS': GOLDC, 'TEN': RED, 'OPENED': GREEN, 'GASPED.': RED, 'TRUMPET.': GOLDC, 'BABY,': GREEN, 'BABY': GREEN,
            'DIAPER': '#ffffff', 'SASH': BLUE, '"NEW."': GREEN, 'DUST.': GRAY, 'JANUARY': GREEN, '1ST.': GREEN, 'OLD,': GRAY, 'WRINKLY,': GRAY,
            'TIRED.': GRAY, 'OLD': GRAY, 'COSTUME.': GOLDC, 'WHISPERED,': BLUE, 'DAY."': GOLDC, 'HALF': PINK, 'TURN': GREEN, 'KNOCKING': RED}
WHIP_IN = {'ta04_knock', 'tj03_boom', 'tk01_first', 'tw01_opened', 'tz01_fell', 'ua01_swung', 'ub02_slid', 'tr01_did'}


def write_edit(rows, sets):
    fr = lambda t: round(round(t * FPS) / FPS, 4)  # noqa: E731
    shots = []
    for i, (name, t0, t1, *_) in enumerate(rows):
        s = dict(file=f'{name}.mp4', dur=round(fr(t1) - fr(t0), 4))
        if i and name in WHIP_IN:
            s['in'] = 'whip'
        elif i and sets[i][:2] != sets[i - 1][:2]:
            s['in'], s['frames'] = 'dissolve', 6     # place / time change: a short cross-fade
        else:
            s['in'] = 'cut'
        shots.append(s)
    # SFX: click / chime / ting only (owner). BOOM = click + ting under the camera shake; the knock = clicks.
    booms = [ws_('boom', 9, k) for k in range(2)]
    sfx = [dict(kind='chime', t=ws_('giants', 0), vol=0.4),
           *[dict(kind='click', t=round(ws_('knock', 0) + 0.18 * k, 3), vol=0.7) for k in range(3)],
           dict(kind='ting', t=ws_('fake', 1), vol=0.4),
           dict(kind='chime', t=ws_('flips', 2), vol=0.45), dict(kind='click', t=ws_('forever', 2), vol=0.5),
           dict(kind='ting', t=ws_('birthdays', 3), vol=0.35), dict(kind='ting', t=ws_('summer', 3), vol=0.35),
           dict(kind='click', t=ws_('snacks', 4), vol=0.4),
           dict(kind='ting', t=ws_('me', 5), vol=0.4),
           dict(kind='click', t=ws_('nice', 7, 0), vol=0.45), dict(kind='click', t=ws_('nice', 7, 1), vol=0.45), dict(kind='click', t=ws_('nice', 7, 2), vol=0.45),
           dict(kind='ting', t=ws_('grounded', 7), vol=0.45),
           dict(kind='chime', t=ws_('closer', 8), vol=0.45),
           *[dict(kind='click', t=round(t, 3), vol=0.85) for t in booms], *[dict(kind='ting', t=round(t + 0.02, 3), vol=0.45) for t in booms],
           dict(kind='chime', t=ws_('amazing', 10), vol=0.45), dict(kind='ting', t=ws_('sparklers', 10), vol=0.4),
           dict(kind='ting', t=ws_('name', 11), vol=0.45),
           dict(kind='click', t=ws_('broom', 12), vol=0.4), dict(kind='click', t=ws_('grunted', 12), vol=0.6),
           *[dict(kind='click', t=ws_('cake', 13, k), vol=0.45) for k in range(3)],
           dict(kind='click', t=ws_('lock', 15), vol=0.55),
           dict(kind='chime', t=ws_('closer', 16), vol=0.4),
           dict(kind='chime', t=ws_('shadow', 18), vol=0.45), dict(kind='ting', t=ws_('except', 18), vol=0.5),
           dict(kind='ting', t=ws_('1231', 19), vol=0.55),
           dict(kind='ting', t=ws_('ducks', 20), vol=0.55),
           dict(kind='click', t=ws_('ten', 21), vol=0.5),
           dict(kind='click', t=ws_('opened', 22), vol=0.7), dict(kind='chime', t=ws_('blanket', 22), vol=0.45),
           dict(kind='click', t=ws_('dropped', 23, dt=0.25), vol=0.7),
           *[dict(kind='click', t=ws_(w, 24), vol=0.6) for w in ('three', 'two', 'one')],
           dict(kind='chime', t=ws_('fell', 25), vol=0.55), dict(kind='ting', t=ws_('new', 25), vol=0.55),
           dict(kind='click', t=ws_('swung', 26), vol=0.6), dict(kind='chime', t=ws_('flipped', 26), vol=0.55),
           dict(kind='click', t=ws_('slid', 27), vol=0.55), dict(kind='ting', t=ws_('costume', 27), vol=0.4),
           dict(kind='chime', t=ws_('day', 28), vol=0.35),
           dict(kind='ting', t=ws_('cake', 29), vol=0.4),
           *[dict(kind='click', t=round(ws_('knocking', 30) + 0.2 * k, 3), vol=0.6) for k in range(3)]]
    lab = lambda t0, t1, txt, col='#ffffff', size=92: dict(t0=round(t0, 2), t1=round(t1, 2), y=0.16, lines=[dict(text=txt, size=size, color=col)])  # noqa: E731
    cards = [lab(0.0, TIMES['ta02_ffchant'][0], 'WHICH ONE?', GOLDC, 116),
             lab(TIMES['ta03_fflock'][0] + 0.04, TIMES['ta04_knock'][0] - 0.04, '0:10', RED, 120),   # flash-forward countdown          # the hook frame card
             lab(ws_('five', 9, dt=-0.05), ws_('shook', 9, dt=0.2), '11:55 PM'),
             *[lab(t - 0.02, t + 0.4, 'BOOM', RED, 120) for t in booms],
             lab(ws_('one', 16, dt=-0.05), ws_('and', 16, dt=0.1), '11:59 PM'),
             lab(ws_('ten', 21, dt=-0.05), ws_('the', 21, dt=0.05), '0:10', RED, 120),
             lab(ws_('opened', 22, dt=-0.1), ws_('everybody', 23, dt=-0.05), '\U0001F382 or \U0001F9F9?', '#ffffff', 116),   # owner: the either/or beat
             lab(ws_('three', 24, dt=-0.03), ws_('two', 24, dt=-0.03), '3', RED, 150), lab(ws_('two', 24, dt=-0.03), ws_('one', 24, dt=-0.03), '2', RED, 150),
             lab(ws_('one', 24, dt=-0.03), ws_('the', 25, dt=-0.06), '1', RED, 150)]
    E = dict(name='giants', fps=FPS, size=[1080, 1920], lines=[L['text'] for _, L in sorted(LINES.items())],
             voice=dict(segments=[[0.0, END]]), shots=shots, tail=TAIL, sfx=sfx,
             music=dict(volume=0.16, start=0), captions=dict(y=0.6, size=104, colors=KEYWORDS), cards=cards)
    json.dump(E, open(f'{RENDER}/shots/edit_giants.json', 'w'), indent=1)
    print('edit: total', round(sum(s['dur'] for s in shots) + TAIL, 3), 's,', len(shots), 'shots,', len(sfx), 'sfx,',
          sum(1 for s in shots if s['in'] == 'dissolve'), 'dissolves,', sum(1 for s in shots if s['in'] == 'whip'), 'whips')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not only:
        for f in os.listdir(OUT):
            if f.endswith('.json'):
                os.remove(os.path.join(OUT, f))
    rows, sets, tot, NCH = [], [], 0, 0
    for d in build():
        s, nch = finish(d)
        NCH += nch
        if not only or any(s['name'].startswith(o) for o in only):
            json.dump(s, open(f"{OUT}/{s['name']}.json", 'w'), indent=1)
        tot += d['dur']
        rows.append((s['name'], d['t0'], d['t1'], d['dur'], d['set'] or '-', d['light'], 'CU' if d['close'] else ''))
        sets.append((d['set'], d['light'], (d.get('cont') or {}).get('keep', False)))
    for r in rows:
        print(f'{r[0]:18s} {r[1]:7.2f}-{r[2]:7.2f} {r[3]:5.2f}s {r[4]:16s} {r[5]:11s} {r[6]}')
        if r[3] < 0.5 or r[3] > 2.6:
            print('   ! shot length', r[3])
    assert all(abs(a[2] - b[1]) < 1e-6 for a, b in zip(rows, rows[1:])), 'gap/overlap between shots'
    print('shots', len(rows), 'span', round(tot, 2), 'frames', sum(round((r[3] + HANDLE) * FPS) for r in rows) + round(TAIL * FPS), 'lead face changes', NCH)
    print('mouth moves in', len(set(n for n, _ in TALKED)), 'shots:', sorted(set(TALKED)))
    if '--no-edit' not in sys.argv and not only:
        write_edit(rows, sets)
