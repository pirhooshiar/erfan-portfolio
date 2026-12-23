"""In This Town, the Lightest House Gets Blown Away: shot generator -> roblox-shorts/render/shots/lightest/*.json + shots/edit_lightest.json.

Regenerate (from roblox-shorts/render): python3 shots/lightest_src/make_lightest.py && python3 continuity.py shots/lightest --write
(then python3 qc_check.py shots/lightest). lw.json here = Scribe words of the approved narration (105.5 s, not re-voiced)
aligned to the script lines (studio/scripts/2026-12-22/hit_scripts_v2.md); "10" -> "ten" and the second "clunk" -> "Clonk"
for the captions only.

Built like Short King (shots/king_src/make_king.py: the same faces / feet / camera / edit code). Cast: the narrator "I" is
Kai (cast v2, never named), Grandma (grandma_ines), Milo (cast v2, his bowling ball), Milo's mom (mia_mom), the baker
(gus + chef hat), Mr. Fig (grandpa) and his piano, the mayor (booed_man in a navy coat + chain of office), Waffles (a tiny
dog: forget/dog at 0.45) and the GIANT (otto at scale 9, navy hoodie): mostly hands (lightest/giant_arm), a breath, and
a big friendly face at the window at the end. Places: lightest/town (one snowy street + the weighing field; snow_day for
December, xmas_night on New Year's Eve), house/living (our house inside), ggd/room (the bakery basement, lair light),
p1v4/room_kai (Mr. Fig's room), king/square (school).
Owner rules: the hook frame (0-0.86 s: the giant's hands lowering our tiny lit house onto the scale, the needle at the
edge of LIGHTEST, fireworks, Kai's face in the window, slow push-in, "LIGHTEST?" card) and the last shot ends on the same
camera so the loop is seamless; cuts every 1-1.5 s; mouths move only on 4 shots (Grandma's rule, Milo's "It's all I've
got", the scream, Grandma's "Told you"); a body width of air between characters (hugs / the squish are waived);
dissolves at location changes; Easter eggs (shots/lightest/EASTER_EGGS.md) held 0.5-1+ s, never pointed at.
Shot names start with 'v' + a letter.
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
OUT = f'{RENDER}/shots/lightest'
W = json.load(open(f'{HERE}/lw.json'))
WORDS = [w for w in W['words'] if w.get('type', 'word') == 'word']
LINES = {l['line']: l for l in W['lines']}
IDX = {**json.load(open(f'{RENDER}/assets/cast/index.json')), **json.load(open(f'{RENDER}/assets/cast/v2/index.json'))}
BODIES = [f'cast/crowd_{i:02d}' for i in range(1, 13) if i not in (1, 11)]  # no headphones (owner)
FPS = 30
HANDLE = 0.3
END = 105.482
TAIL = 0.0           # "...squeezes into one house. Because" runs straight back into "In this town" (loop)
AD = 1.1             # grown-ups
GS = 9.0             # the giant
HAND_MIN = 0.28      # handheld floor (0.6 = the stage default)
CAM_LOCKED = ('va01_hook', 'vB03_loop')
KID_H = 4.4


def wt(word, line, k=0):
    word = re.sub(r'[^a-z0-9]', '', word.lower())
    ws = [w for w in WORDS if w['line'] == line and re.sub(r'[^a-z0-9]', '', w['text'].lower()) == word]
    return ws[k]['start']


def c(word, line, k=0, dt=-0.08):
    return round(wt(word, line, k) + dt, 3)


CUTS = [
    # 0: hook frame; the town on New Year's Eve; the giant's hands weigh a house; the lightest gets blown away
    ('va01_hook', 0.0), ('va02_town', c('new', 0)), ('va03_weighs', c('giant', 0)), ('va04_blown', c('and', 0)),
    # 1: he sets them on his scale one by one, like apples at the store; the lightest he blows into the sky; nobody ever sees it
    ('vb01_sets', c('he', 1)), ('vb02_onebyone', c('one', 1)), ('vb03_apples', c('like', 1)), ('vb04_lightest', c('the', 1)),
    ('vb05_blows', c('he', 1, 1)), ('vb06_nobody', c('nobody', 1)),
    # 2: so all December everybody makes their house heavy
    ('vc01_december', c('so', 2)), ('vc02_heavy', c('everybody', 2)),
    # 3: the baker's basement full of bread; old bread; a wall
    ('vd01_baker', c('the', 3)), ('vd02_old', c('old', 3)), ('vd03_wall', c('bread', 3, 2)),
    # 4: Mr. Fig's piano; can't play; sits on it
    ('ve01_fig', c('mr', 4)), ('ve02_cantplay', c('he', 4)), ('ve03_sits', c('he', 4, 1)),
    # 5: the mayor's house; the door sank; he climbs in through the chimney
    ('vf01_mayor', c('the', 5)), ('vf02_door', c('the', 5, 1)), ('vf03_sank', c('sank', 5)), ('vf04_chimney', c('he', 5)),
    # 6: the big night; everybody locks their door; hopes it isn't them
    ('vg01_bignight', c('and', 6)), ('vg02_locks', c('everybody', 6)), ('vg03_hopes', c('and', 6, 1)),
    # 7: our house (the doormat); me and Grandma; two rooms, one couch; Waffles, a sandwich
    ('vh01_ours', c('then', 7)), ('vh02_grandma', c('just', 7)), ('vh03_rooms', c('two', 7)), ('vh04_couch', c('one', 7)),
    ('vh05_waffles', c('and', 7, 1)), ('vh06_sandwich', c('who', 7)),
    # 8: Grandma never worries: "A house is only as heavy as who's inside it."
    ('vi01_never', c('grandma', 8)), ('vi02_says', c('she', 8)), ('vi03_inside', c('house', 8)),
    # 9: everyone says ours is the lightest; kids at school say goodbye, early
    ('vj01_everyone', c('this', 9)), ('vj02_ours', c('ours', 9)), ('vj03_kids', c('kids', 9)), ('vj04_goodbye', c('goodbye', 9)),
    # 10-11: I tried everything: socks of rocks; soup in the bathtub; sitting really hard
    ('vk01_tried', c('so', 10)), ('vk02_socks', c('i', 11)), ('vk03_rocks', c('with', 11)), ('vk04_soup', c('i', 11, 2)),
    ('vk05_sitting', c('i', 11, 3)), ('vk06_hard', c('really', 11)),
    # 12: Milo gave me his bowling ball: "It's all I've got."
    ('vl01_milo', c('my', 12)), ('vl02_ball', c('gave', 12)), ('vl03_allgot', c('he', 12)),
    # 13-15: ten to midnight, the ground shook; Boom x3; the giant was walking
    ('vm01_ten', c('then', 13)), ('vm02_shook', c('and', 13)), ('vn01_boom', c('boom', 14)), ('vn02_walking', c('the', 15)),
    # 16-17: the bakery (clunk), Mr. Fig's house (clonk), the mayor's house bent the scale; his hand came down for ours
    ('vo01_bakery', c('he', 16)), ('vo02_fig', c('mr', 16)), ('vo03_mayor', c('the', 16, 1)), ('vp01_hand', c('then', 17)),
    # 18: Grandma grabbed my hand; Waffles hid in the soup
    ('vp02_grab', c('grandma', 18)), ('vp03_soup', c('waffles', 18)),
    # 19-20: our house on the scale, the needle barely moved; LIGHTEST
    ('vq01_onscale', c('our', 19)), ('vq02_barely', c('and', 19)), ('vq03_lightest', c('lightest', 20, 0, -0.14)),
    # 21: the giant's deep breath; the curtains pull toward the window
    ('vr01_breath', c('the', 21)), ('vr02_curtains', c('and', 21)), ('vr03_window', c('toward', 21)),
    # 22: the only thing I could think of; I threw the window open; "Everybody! Get in our house!"
    ('vs01_only', c('and', 22)), ('vs02_threw', c('i', 22, 2)), ('vs03_scream', c('everybody', 22)),
    # 23: nobody moved; every door stayed locked
    ('vt01_nobody', c('nobody', 23)), ('vt02_locked', c('every', 23)),
    # 24: Milo's door opened; he ran in; his mom; the baker with a loaf; Mr. Fig pushing his piano; the whole street; the mayor down the chimney
    ('vu01_milodoor', c('then', 24)), ('vu02_ranin', c('he', 24)), ('vu03_mom', c('then', 24, 1)), ('vu04_baker', c('then', 24, 2)),
    ('vu05_fig', c('then', 24, 3)), ('vu06_street', c('then', 24, 4)), ('vu07_mayor', c('the', 24, 2)), ('vu08_chimney', c('down', 24)),
    # 25-26: squished so tight; heartbeats; Grandma: "Told you. Only as heavy as who's inside."
    ('vv01_squished', c('we', 25)), ('vv02_heartbeat', c('i', 25)), ('vw01_whisper', c('grandma', 26)), ('vw02_inside', c('only', 26)),
    # 27: the needle dropped, and dropped, and slammed to the bottom
    ('vx01_dropped', c('the', 27)), ('vx02_dropped2', c('and', 27)), ('vx03_slam', c('and', 27, 1)),
    # 28: the heaviest house in town; every other house empty
    ('vy01_ours', c('our', 28)), ('vy02_heaviest', c('heaviest', 28)), ('vy03_empty', c('and', 28)),
    # 29: the giant blew; Mr. Fig's empty house sailed off into the fireworks; nobody was in it
    ('vz01_blew', c('the', 29)), ('vz02_sailed', c('mr', 29)), ('vz03_fireworks', c('sailed', 29)), ('vz04_nobody', c('nobody', 29)),
    # 30: the giant leaned down to our window and smiled; waited a hundred years for somebody to open their door
    ('vA01_leaned', c('then', 30)), ('vA02_smiled', c('and', 30)), ('vA03_waited', c('like', 30)), ('vA04_door', c('for', 30)),
    # 31: now every New Year's Eve the whole town squeezes into one house. Because (-> the hook frame)
    ('vB01_now', c('now', 31)), ('vB02_squeezes', c('the', 31)), ('vB03_loop', c('into', 31, 0, -0.16)),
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


def MS(who, T, yaw, **kw):
    kw.setdefault('dist', 9.0)
    kw.setdefault('dy', -0.7)
    kw.setdefault('fov', 42)
    kw.setdefault('push_', 0.9)
    return on(who, T, yaw, **kw)


def face_to(a, b, off=0.0):
    return round(math.degrees(math.atan2(b[0] - a[0], b[2] - a[2])) + off, 1)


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
TOWN = 'lightest/town'
LIV, BASE, FIGR, SCH = 'house/living', 'ggd/room', 'p1v4/room_kai', 'king/square'
NIGHT, DAY = 'xmas_night', 'snow_day'
SC = (104.0, 0.0, -6.0)            # the giant's kitchen scale (front faces +z)
TRAY = 13.2                        # the tray top (houses stand here)
NEEDLE = (104.0, 6.4, 2.5)         # needle pivot on the dial
REST, OURS, EDGE, BAKERY_A, FIG_A, MAYOR_A, FULL = -135, -121, -86, 62, -18, 168, 180
LOT = {'bakery': (-38.0, 0.0, -3.0), 'fig': (-19.0, 0.0, -2.5), 'ours': (0.0, 0.0, -2.5), 'milo': (19.0, 0.0, -2.5), 'mayor': (38.0, 0.0, -3.5)}
HOUSE = {'bakery': 'lightest/bakery', 'fig': 'lightest/fig_house', 'ours': 'lightest/tiny_house', 'milo': 'lightest/milo_house', 'mayor': 'lightest/mayor_house'}
HALF = {'bakery': 6.0, 'fig': 5.0, 'ours': 5.5, 'milo': 5.0, 'mayor': 7.0, 'old': 5.0}
DOOR_OURS = (-3.0, 0.0, 4.6)       # in front of our door (outside, on the step)
WIN_OURS = (2.8, 0.0, 2.0)         # our window (x centre, front face z)
IN_WIN = (2.8, 0.2, 0.15)          # a kid standing inside, face at our window
KAI_IN_LOCAL = (2.8, 0.2, 2.6)     # the same, in the house's own space (parented)
CHIM_OURS = (-3.2, 13.0, -3.7)
CHIM_MAYOR = (42.0, 16.5, -5.0)

ST_NIGHT = [dict(pos=[-9.5, 8.6, 10.6], color='#ffd08a', intensity=30, dist=20), dict(pos=[9.5, 8.6, 10.6], color='#ffd08a', intensity=30, dist=20),
            dict(pos=[0.0, 4.2, -2.5], color='#ffb860', intensity=26, dist=12), dict(pos=[-28.5, 8.6, 10.6], color='#ffd08a', intensity=30, dist=20),
            dict(pos=[28.5, 8.6, 10.6], color='#ffd08a', intensity=30, dist=20), dict(pos=[0, 14, 30], color='#7a8aff', intensity=26, dist=60)]
ST_DAY = [dict(pos=[0.0, 4.2, -2.5], color='#ffb860', intensity=14, dist=10)]
FIELD = [dict(pos=[104, 22, 22], color='#ffe2b8', intensity=70, dist=48), dict(pos=[104, 30, -40], color='#9a8aff', intensity=40, dist=70),
         dict(pos=[96, 6, 12], color='#ffd08a', intensity=24, dist=18)]
LIV_L = [dict(pos=[0.0, 9.0, 2.0], color='#ffc878', intensity=30, dist=24), dict(pos=[-5.0, 2.5, -7.8], color='#ff9a40', intensity=26, dist=12),
         dict(pos=[5.0, 7.0, -8.0], color='#7a9aff', intensity=20, dist=16), dict(pos=[10.0, 6.0, -4.5], color='#ffd070', intensity=18, dist=12)]
BASE_L = [dict(pos=[0.0, 8.0, 2.0], color='#ffc070', intensity=30, dist=20), dict(pos=[-3.0, 4.0, -4.0], color='#ffd8a0', intensity=18, dist=12)]
FIG_L = [dict(pos=[-2.0, 8.0, 0.0], color='#fff0c8', intensity=24, dist=20)]
LIV_PROPS = [P('fire', 'house/fire', (-5.0, 0.3, -9.0)), P('tree', 'house/tree_on_a', (10.5, 0.0, -5.5)), P('lamp', 'house/lampshade', (-12.8, 7.1, -4.2)),
             P('couch', 'house/couch', (5.0, 0.0, -7.6))]
SEAT_Y = 0.55                      # sit pose root height on the couch
COUCH_L, COUCH_R = (1.9, SEAT_Y, -6.9), (6.6, SEAT_Y, -6.9)
FW_COLS = ['#ff4a6a', '#ffd34d', '#4ad0ff', '#7aff7a', '#ff9a3a', '#d48aff', '#ffffff']


def fireworks(T, centre, seed=0, n=4, span=(24, 10), big=1.0, t0=0.0):
    """Bursts high over the town: n firework pops spread over the shot."""
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        t = t0 + (k + rnd.uniform(0.0, 0.7)) * max(0.2, (T - t0)) / n - 0.2
        pos = [centre[0] + rnd.uniform(-span[0], span[0]), centre[1] + rnd.uniform(-span[1], span[1]), centre[2] + rnd.uniform(-6, 6)]
        col = FW_COLS[(seed + k) % len(FW_COLS)]
        out.append(dict(t=round(max(-0.3, t), 3), pos=[round(v, 2) for v in pos], color=col, n=46, size=1.3 * big, spread=10 * big, life=1.5))
        out.append(dict(t=round(max(-0.3, t) + 0.05, 3), pos=[round(v, 2) for v in pos], color='#ffffff', n=12, size=0.7 * big, spread=4 * big, life=0.9))
    return out


def street(night=True, skip=(), doors=None, locks=(), extra_props=()):
    """The story houses on their lots (props), our door + window leaves, padlocks."""
    out = [P('h_' + k, HOUSE[k], LOT[k]) for k in LOT if k not in skip]
    doors = doors or {}
    if 'ours' not in skip:
        out.append(P('d_ours', 'lightest/door_leaf', (-4.2, 0.2, 2.05), (0, doors.get('ours', 0), 0)))
        if 'winl' in doors:
            out.append(P('wl', 'lightest/win_leaf', (1.2, 2.6, 2.05), (0, doors['winl'], 0)))
            out.append(P('wr', 'lightest/win_leaf', (4.4, 2.6, 2.05), (0, doors.get('winr', 180), 0)))
        out.append(P('mat', 'lightest/doormat', (-3.0, 0.03, 3.7)))
    if 'milo' not in skip:
        out.append(P('d_milo', 'lightest/door_leaf', (15.2, 0.2, 2.05), (0, doors.get('milo', 0), 0)))
    for nm in locks:
        out.append(LOCKS[nm])
    out.append(P('sign', 'lightest/bread_sign', (-33.0, 0.0, 10.4), (0, -12, 0)))
    out.extend(extra_props)
    return out


LOCKS = {'bakery': P('lk_b', 'lightest/padlock', (-40.8, 2.7, 2.35)), 'fig': P('lk_f', 'lightest/padlock', (-20.6, 2.7, 2.35)),
         'milo': P('lk_m', 'lightest/padlock', (17.0, 2.7, 2.4)), 'mayor': P('lk_y', 'lightest/padlock', (38.9, 0.75, 2.4))}
for _k, _x in enumerate((-38.0, -19.0, 0.0, 19.0)):
    LOCKS[f's{_k}'] = P(f'lk_s{_k}', 'lightest/padlock', (_x - 0.8, 2.7, 32.6), (0, 180, 0))


def carry(hid, asset, half, keys, release=None, size=0.62, up=16.0, hy=4.2, tilt=6):
    """A house moved through keys [(t, pos)] held between the giant's two hands (giant_arm props at its sides);
    after `release` the hands lift away."""
    props = [keyed(hid, asset, [(t, p, (0, 0, 0)) for t, p in keys])]
    off = half + 4.5 * size + 0.2
    for s, nm in ((-1, 'gl'), (1, 'gr')):
        ak = [(t, (p[0] + s * off, p[1] + hy, p[2]), (0, 0, -s * tilt)) for t, p in keys if release is None or t <= release + 1e-6]
        if release is not None:
            p = keys[-1][1]
            ak.append((release + 0.75, (p[0] + s * (off + 4.0), p[1] + hy + up, p[2] - 2.0), (0, 0, -s * 16)))
            ak.append((release + 6.0, (p[0] + s * (off + 4.0), p[1] + hy + up, p[2] - 2.0), (0, 0, -s * 16)))
        props.append(keyed(nm, 'lightest/giant_arm', ak, size=size))
    return props


def scale_set(needle, tray=None):
    """The scale, its tray and the needle: needle = [(t, clockwise angle)], tray = [(t, dy, tilt z)]."""
    out = [P('sc', 'lightest/scale', SC)]
    if tray:
        out.append(keyed('st', 'lightest/scale_top', [(t, (SC[0], TRAY + dy, SC[2]), (0, 0, tz)) for t, dy, tz in tray]))
    else:
        out.append(P('st', 'lightest/scale_top', (SC[0], TRAY, SC[2])))
    out.append(keyed('nd', 'lightest/needle', [(t, NEEDLE, (0, 0, -a)) for t, a in needle]))
    return out


def tremble(t0, t1, a, amp=3.0, hz=7.0):
    ks, t, s = [], t0, 1
    while t <= t1 + 1e-6:
        ks.append((round(t, 3), a + s * amp))
        s = -s
        t += 1.0 / hz
    return ks


def swing(t0, a0, a1, dur=0.5, over=0.12):
    """Needle swing from a0 to a1 with an overshoot + settle."""
    d = a1 - a0
    return [(t0, a0), (t0 + dur * 0.7, a1 + d * over), (t0 + dur, a1 - d * over * 0.4), (t0 + dur * 1.5, a1)]


# ------------------------------------------------------------------ cast
def kai(pos, rotY=0, **kw):
    return actor('kai', pos, rotY, **kw)


def gran(pos, rotY=0, **kw):
    a = actor('grandma_ines', pos, rotY, id='gran', **kw)
    a['scale'] = AD
    return a


def milo(pos, rotY=0, ball=False, **kw):
    a = actor('milo', pos, rotY, **kw)
    if ball:
        a['props'] = a.get('props', []) + [dict(asset='lightest/bowling_ball', on='RightArm', offset=[0, -2.0, 0.35], rot=[0, 0, 0])]
    return a


def mom(pos, rotY=0, **kw):
    a = actor('mia_mom', pos, rotY, id='mom', **kw)
    a['scale'] = AD
    return a


def baker(pos, rotY=0, loaf=False, **kw):
    a = actor('gus', pos, rotY, id='baker', **kw)
    a['scale'] = AD
    a['wear'] = dict(a['wear'], top=dict(a['wear']['top'], color='#f6f2ea', shirt='#f6f2ea'), pants=dict(a['wear']['pants'], color='#e8e2d6'))
    a['props'] = a.get('props', []) + [dict(asset='lightest/chef_hat', on='Head', offset=[0, 0.75, 0], rot=[0, 0, 0], size=0.55)]
    if loaf:
        a['props'].append(dict(asset='lightest/bread_loaf', on='RightArm', offset=[0, -2.0, 0.3], rot=[0, 90, 0]))
    return a


def fig(pos, rotY=0, **kw):
    a = actor('grandpa', pos, rotY, id='fig', **kw)
    a['scale'] = AD
    return a


def mayor(pos, rotY=0, **kw):
    a = actor('booed_man', pos, rotY, id='mayor', **kw)
    a['scale'] = AD
    a['wear'] = dict(a['wear'], top=dict(a['wear']['top'], color='#2a3a6a', cuff='#1f2c52', collar='#1f2c52'))
    a['props'] = a.get('props', []) + [dict(asset='lightest/mayor_chain', on='Torso', offset=[0, 0.35, 0.55], rot=[0, 0, 0])]
    return a


def giant(pos, rotY=0, **kw):
    a = actor('otto', pos, rotY, id='giant', **kw)
    a['scale'] = GS
    a['wear'] = dict(a['wear'], skin='#c68b62', hair='#2a2230',
                     top=dict(a['wear']['top'], color='#33417a', cuff='#28335f', string='#e6e8ec'),
                     pants=dict(a['wear']['pants'], color='#2a2a36'))
    a['hairMotion'] = False
    return a


def fry(pos, rotY=0, i=3, **kw):
    """The look-alike extra (fan-art homage: the dancing fry), no logos."""
    a = extra(i, pos, rotY, pose='happy_bounce', face='squint_laugh', seed=91, id='fry', **kw)
    a['asset'] = 'cast/crowd_04'
    a['wear'] = dict(skin='#d9a07a', hair='#3a2418', top=dict(style='tee', color='#d8302a'), pants=dict(style='jeans', color='#3a3f4a'),
                     shoes=dict(color='#f0b030', sole='#ffffff', toe='#f0b030', stripe='#d8302a', lace='#ffffff'))
    a['props'] = [dict(asset='lightest/fry_suit', on='Torso', offset=[0, 0.0, 0.0], rot=[0, 0, 0])]
    return a


WAFFLES = lambda pos, rot=(0, 0, 0), id_='waf': P(id_, 'forget/dog', pos, rot, size=0.45)  # noqa: E731
CAT = lambda pos, rot=(0, 0, 0): P('cat', 'lightest/cat', pos, rot)  # noqa: E731


# ------------------------------------------------------------------ the shots
HOOK_EYE, HOOK_TGT = (104.0, 13.0, 33.0), (104.0, 14.2, -4.0)
HOOK_PUSH = 2.2
HOOK_Y0 = 17.4                      # our house height above the tray in the hook's first frame (= the loop's last)
HOOK_LIGHT = dict(pos=[104.0, 17.6, -5.0], color='#ffb860', intensity=22, dist=9)


def puff(t, pos, n=26, size=2.2, spread=5.0, life=1.1):
    return dict(t=round(t, 3), pos=[round(v, 2) for v in pos], color='#e6f2ff', n=n, size=size, spread=spread, life=life)


def breath(t0, a, b, k=5, dt=0.12, **kw):
    """Puffs along the line a -> b (the giant's breath)."""
    return [puff(t0 + i * dt, [a[j] + (b[j] - a[j]) * i / (k - 1) for j in range(3)], **kw) for i in range(k)]


def gold(t, pos, n=26, spread=1.6, size=0.18, life=1.0):
    return sparkle(t, pos, '#ffd34d', n, size, spread, life)


def dust(t, pos, n=22, spread=2.2, size=0.45, life=1.1):
    return sparkle(t, pos, '#eef4fb', n, size, spread, life)


def kai_in(hid='hs', face_up=10, **kw):
    """Kai at our window, inside the (moving) house."""
    return kai(KAI_IN_LOCAL, 0, parent=hid, look=[dict(t=0, yaw=0, pitch=face_up)], **kw)


def tray_house(hid, asset, y=TRAY, x=SC[0]):
    return P(hid, asset, (x, y, SC[2]))


def build():
    SHOTS.clear()
    S0 = (SC[0], TRAY, SC[2])

    # ================= 0: HOOK FRAME: the giant's hands lower our tiny lit house onto the scale; the needle at the edge of LIGHTEST
    d = shot('va01_hook', TOWN, NIGHT, lights=FIELD + [HOOK_LIGHT], pitch_ok=True)
    T = d['T']
    d['props'] = carry('hs', HOUSE['ours'], HALF['ours'], [(0.0, (SC[0], HOOK_Y0, SC[2])), (0.62, (SC[0], TRAY, SC[2])), (T + 2, (SC[0], TRAY, SC[2]))]) + \
        scale_set([(0, REST), (0.55, REST)] + swing(0.6, REST, EDGE - 3, 0.3)[1:] + tremble(1.08, T + 1, EDGE - 3, 2.5))
    d['actors'] = [kai_in(face_up=-12)]
    d['bursts'] = fireworks(T, (SC[0], 46, -70), seed=1, n=3, span=(14, 6), big=1.4, t0=-0.4)
    d['camera'] = dict(keys=push(T, HOOK_EYE, HOOK_TGT, 50, d=HOOK_PUSH), handheld=0.05)
    d['dirs'] = {'kai': '0>sweat_nervous'}

    # the town on New Year's Eve
    d = shot('va02_town', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = street(locks=('bakery', 'fig', 'mayor'))
    d['bursts'] = fireworks(T, (0, 40, -40), seed=2, n=3, span=(24, 6), big=1.6, t0=-0.3)
    d['camera'] = dict(keys=push(T, (0.0, 2.8, 26.4), (-0.2, 5.4, 10.0), 52, d=1.6, side=-0.8), handheld=0.35)
    d['actors'] = [extra(0, (-0.9, 0, 16.0), 8, pose='look_up', face='awe', seed=3, look=[dict(t=0, yaw=0, pitch=-8)]),
                   extra(1, (4.4, 0, 13.0), -15, pose='cheer', face='yell_happy', seed=3),
                   extra(2, (-5.4, 0, 12.8), 22, pose='clap', face='grin', seed=3)]

    # the giant's hands weigh a house (the legend: an old grey house)
    d = shot('va03_weighs', TOWN, NIGHT, lights=FIELD, pitch_ok=True)
    T = d['T']
    d['props'] = carry('ho', 'lightest/old_house', HALF['old'], [(0.0, (SC[0], 24.0, SC[2])), (0.8, S0), (T + 2, S0)]) + \
        scale_set([(0, REST), (0.75, REST)] + swing(0.8, REST, -112, 0.4)[1:])
    d['bursts'] = fireworks(T, (SC[0] - 10, 44, -70), seed=3, n=2, span=(16, 5), big=1.4)
    d['camera'] = dict(keys=push(T, (122.0, 12.0, 22.0), (104.0, 16.5, -6.0), 52, d=2.0), handheld=0.06)

    # the lightest one gets blown away (the breath comes in from the left, the house tumbles off into the sky)
    d = shot('va04_blown', TOWN, NIGHT, lights=FIELD, pitch_ok=True)
    T = d['T']
    d['props'] = [keyed('ho', 'lightest/old_house', [(0, S0, (0, 0, 0)), (0.25, S0, (0, 0, 0)), (0.6, (SC[0] + 4, 18.0, SC[2] - 2), (0, 20, -14)),
                                                    (T, (SC[0] + 22, 44.0, SC[2] - 30), (20, 140, -80))])] + scale_set(swing(0.3, -112, REST, 0.4))
    d['bursts'] = breath(-0.1, (SC[0] - 30, 26, SC[2] - 6), (SC[0] - 4, 18, SC[2]), k=5, dt=0.07) + fireworks(T, (SC[0] + 18, 48, -60), seed=4, n=3, span=(10, 6), big=1.5)
    d['camera'] = dict(keys=push(T, (96.0, 8.0, 32.0), (106.0, 22.0, -10.0), 54, d=1.6), handheld=0.08)

    # ================= 1: he sets them on his scale, one by one (houses swap); like apples at the store; the lightest; blows; nobody ever sees it
    d = shot('vb01_sets', TOWN, NIGHT, lights=FIELD, pitch_ok=True)
    T = d['T']
    d['props'] = carry('hm', HOUSE['milo'], HALF['milo'], [(0.0, (SC[0], 22.0, SC[2])), (0.75, S0), (T + 2, S0)]) + \
        scale_set([(0, REST), (0.7, REST)] + swing(0.75, REST, -55, 0.4)[1:])
    d['camera'] = dict(keys=push(T, (88.0, 10.0, 19.0), (104.0, 16.0, -6.0), 50, d=1.6), handheld=0.06)

    d = shot('vb02_onebyone', TOWN, NIGHT, lights=FIELD, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = scale_set([(0, -55), (0.12, -55)] + swing(0.15, -55, REST, 0.25)[1:] + swing(0.45, REST, 25, 0.3)[1:])
    d['camera'] = dict(keys=roll_(push(T, (102.9, 8.0, 14.8), (103.4, 6.8, 2.5), 46, d=1.8), -7, 4), handheld=0.3)

    d = shot('vb03_apples', TOWN, NIGHT, lights=FIELD, pitch_ok=True)
    T = d['T']
    S1 = (SC[0], TRAY, SC[2])
    d['props'] = carry('hf', HOUSE['bakery'], HALF['bakery'], [(0.0, S1), (0.3, (S1[0], S1[1] + 1.2, S1[2])), (0.5, S1), (0.75, (S1[0], S1[1] + 0.8, S1[2])),
                                                               (0.95, S1), (T + 2, S1)]) + scale_set(tremble(0, T + 1, 40, 12, 4.5))
    d['camera'] = dict(keys=push(T, (124.0, 12.0, 16.0), (104.0, 15.5, -6.0), 50, d=1.4), handheld=0.05)

    d = shot('vb04_lightest', TOWN, NIGHT, lights=FIELD, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = [tray_house('ho', 'lightest/old_house')] + scale_set([(0, REST)] + swing(0.05, REST, -112, 0.35)[1:] + tremble(0.6, T + 1, -112, 1.5))
    d['camera'] = dict(keys=push(T, (102.4, 8.0, 14.5), (102.8, 7.2, 2.4), 42, d=1.6), handheld=0.04)

    d = shot('vb05_blows', TOWN, NIGHT, lights=FIELD, pitch_ok=True)
    T = d['T']
    d['props'] = [keyed('ho', 'lightest/old_house', [(0, S0, (0, 0, 0)), (0.2, S0, (0, 0, 0)), (0.55, (SC[0] - 3, 20, SC[2] - 6), (-10, -30, 18)),
                                                    (T, (SC[0] - 14, 46, SC[2] - 40), (-40, -160, 70))])] + scale_set([(0, -112)] + swing(0.25, -112, REST, 0.4)[1:])
    d['bursts'] = breath(-0.1, (SC[0] + 28, 28, SC[2] - 4), (SC[0] + 4, 18, SC[2]), k=5, dt=0.07) + fireworks(T, (SC[0] - 14, 52, -70), seed=5, n=3, span=(12, 6), big=1.6)
    d['camera'] = dict(keys=push(T, (110.0, 9.0, 30.0), (100.0, 26.0, -18.0), 54, d=1.4), handheld=0.08)

    d = shot('vb06_nobody', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = street(locks=('bakery', 'fig', 'mayor'))
    d['actors'] = [extra(i, p, r, pose=po, face=f, seed=6, look=[dict(t=0, yaw=0, pitch=-10)])
                   for i, (p, r, po, f) in enumerate((((-1.3, 0, 17.4), 10, 'look_up', 'scared'), ((3.4, 0, 14.6), -12, 'hold_hands', 'nervous_sweat'),
                                                      ((-5.2, 0, 13.4), 20, 'stand', 'sad')))]
    d['bursts'] = fireworks(T, (0, 46, -30), seed=6, n=2, span=(20, 6), big=1.5)
    d['camera'] = dict(keys=push(T, (0.2, 3.0, 27.8), (0.7, 4.9, 14.0), 50, d=1.4, side=0.6), handheld=0.35)

    # ================= 2: all December everybody makes their house heavy (day, snow)
    d = shot('vc01_december', TOWN, DAY, lights=ST_DAY, pitch_ok=True, cont={'break': True})
    T = d['T']
    BRICK_H = dict(asset='king/brick', on='RightArm', offset=[0.6, -2.0, 0.7], rot=[0, 0, 0], size=2.0)
    d['actors'] = [extra(0, (3.6, 0, 11.6), -40, pose='walk', face='gritted', seed=8, move=walkto((3.6, 0, 11.6), (0.4, 0, 15.4), 0.0, T, -40),
                         props=[dict(BRICK_H, offset=[0.6, -2.0, 0.7])]),
                   extra(3, (-4.8, 0, 12.4), -80, pose='walk', face='determined', seed=8, move=walkto((-4.8, 0, 12.4), (-8.4, 0, 13.0), 0.0, T, -80), props=[dict(BRICK_H)]),
                   extra(2, (8.6, 0, 14.0), -90, pose='walk', face='nervous_sweat', seed=8, move=walkto((8.6, 0, 14.0), (5.2, 0, 14.0), 0.0, T, -90), props=[dict(BRICK_H)])]
    d['props'] = street(night=False)
    d['camera'] = dict(keys=on('x8_0', T, -12, dist=9.4, dy=-0.9, fov=46, push_=1.0, yaw2=6, pitch=-3), handheld=0.4)

    # the bakery: the baker carrying more bread in (the sidewalk sign in front: freeze-frame egg)
    d = shot('vc02_heavy', TOWN, DAY, lights=ST_DAY, pitch_ok=True)
    T = d['T']
    b0, b1 = (-37.6, 0, 5.4), (-36.3, 0, 7.4)
    d['actors'] = [baker(b0, 32, loaf=True, poses=[dict(t=0, pose='walk'), dict(t=0.05, pose='carry')], move=walkto(b0, b1, 0.0, T, 32))]
    d['props'] = street(night=False)
    d['camera'] = dict(keys=push(T, (-34.0, 3.4, 20.4), (-34.7, 3.3, 9.0), 48, d=1.6), handheld=0.35)
    d['dirs'] = {'baker': '0>gritted, 0.6>determined_grin'}

    # ================= 3: the bakery basement: bread, old bread, a wall of bread (lair light)
    BW = (0.0, 0.1, -5.0)
    d = shot('vd01_baker', BASE, 'lair', lights=BASE_L, cont={'break': True}, pitch_ok=True, setStrip='^(Bed|Footboard|Headboard|Mattress|Pillow|Blanket)')
    T = d['T']
    d['props'] = [P('bw', 'lightest/bread_wall', BW)]
    d['actors'] = [baker((3.6, 0.1, -1.8), -40, loaf=True, poses=[dict(t=0, pose='stand'), dict(t=0.4, pose='offer')], look=[dict(t=0, yaw=0, pitch=0)])]
    d['camera'] = dict(keys=push(T, (4.0, 5.0, 11.0), (2.4, 3.6, -2.6), 48, d=1.2), handheld=0.06)
    d['dirs'] = {'baker': '0>happy, bread>grin'}

    d = shot('vd02_old', BASE, 'lair', lights=BASE_L, close=True, setStrip='^(Bed|Footboard|Headboard|Mattress|Pillow|Blanket)')
    T = d['T']
    d['props'] = [P('bw', 'lightest/bread_wall', BW)]
    d['actors'] = [baker((3.6, 0.1, -1.8), -5, loaf=True, poses=[dict(t=0, pose='hold_look')], look=[dict(t=0, yaw=10, pitch=14)])]
    d['camera'] = dict(keys=on('baker', T, -8, dist=7.4, dy=-0.7, push_=0.9, yaw2=6, pitch=-3), handheld=0.35, focus='baker.Head')
    d['dirs'] = {'baker': '0>skeptical, 0.6>cringe'}

    d = shot('vd03_wall', BASE, 'lair', lights=BASE_L, pitch_ok=True, setStrip='^(Bed|Footboard|Headboard|Mattress|Pillow|Blanket)')
    T = d['T']
    d['props'] = [P('bw', 'lightest/bread_wall', BW)]
    d['actors'] = [baker((4.6, 0.1, -1.0), -25, poses=[dict(t=0, pose='hands_hips')])]
    d['camera'] = dict(keys=push(T, (2.6, 3.4, 13.0), (2.6, 3.8, -4.0), 50, d=1.6), handheld=0.05)
    d['dirs'] = {'baker': '0>smirk_cool'}

    # ================= 4: Mr. Fig bought a piano he can't play; he just sits on it
    PN = (-2.0, 0.0, -4.0)
    d = shot('ve01_fig', FIGR, 'sunny_day', lights=FIG_L, cont={'break': True}, pitch_ok=True, setStrip='^(Bed|Footboard|Headboard|Mattress|Pillow|Blanket)')
    T = d['T']
    d['props'] = [P('pn', 'lightest/piano', PN)]
    d['actors'] = [fig((2.8, 0, -2.8), -35, poses=[dict(t=0, pose='hands_hips')])]
    d['camera'] = dict(keys=push(T, (3.5, 5.2, 10.0), (0.0, 3.6, -3.5), 48, d=1.2), handheld=0.05)
    d['dirs'] = {'fig': '0>grin'}

    d = shot('ve02_cantplay', FIGR, 'sunny_day', lights=FIG_L, close=True, pitch_ok=True, setStrip='^(Bed|Footboard|Headboard|Mattress|Pillow|Blanket)')
    T = d['T']
    d['props'] = [P('pn', 'lightest/piano', PN)]
    d['actors'] = [fig((2.4, 0, -2.4), -40, poses=[dict(t=0, pose='stand'), dict(t=0.15, pose='shrug')], look=[dict(t=0, yaw=-30, pitch=10)])]
    d['camera'] = dict(keys=push(T, (5.4, 5.4, 6.0), (2.0, 5.4, -2.6), 44, d=1.0), handheld=0.06, focus='fig.Head')
    d['dirs'] = {'fig': '0>confused, play>cringe'}

    d = shot('ve03_sits', FIGR, 'sunny_day', lights=FIG_L, pitch_ok=True, setStrip='^(Bed|Footboard|Headboard|Mattress|Pillow|Blanket)')
    T = d['T']
    d['props'] = [P('pn', 'lightest/piano', PN)]
    d['actors'] = [fig((PN[0], 4.4 - 1.43 + 0.05, PN[2] + 0.1), 0, poses=[dict(t=0, pose='sit')])]
    d['camera'] = dict(keys=push(T, (1.0, 6.0, 9.0), (-2.0, 5.6, -3.0), 48, d=1.0), handheld=0.05)
    d['dirs'] = {'fig': '0>chill_smirk'}

    # ================= 5: the mayor's house: so heavy the front door sank; he climbs in through the chimney (day)
    MY = (38.0, 0.0, 6.6)
    d = shot('vf01_mayor', TOWN, DAY, lights=ST_DAY, pitch_ok=True, cont={'break': True})
    T = d['T']
    d['props'] = street(night=False) + [P('crown2', 'king/crown', (33.2, 2.3, 2.45), (0, 20, 0), size=1.1)]   # egg 4 again: in the mayor's dark window
    d['actors'] = [mayor(MY, 10, poses=[dict(t=0, pose='hands_hips')])]
    d['camera'] = dict(keys=push(T, (31.0, 4.5, 27.0), (38.0, 8.0, -2.0), 52, d=1.8), handheld=0.05)
    d['dirs'] = {'mayor': '0>smirk_cool'}

    d = shot('vf02_door', TOWN, DAY, lights=ST_DAY, close=True, pitch_ok=True, qc_ignore=['foot_sink'])
    T = d['T']
    d['props'] = street(night=False)
    d['camera'] = dict(keys=push(T, (37.6, 1.9, 15.8), (41.3, 3.1, 3.6), 48, d=1.8), handheld=0.35)
    d['dirs'] = {'mayor': '0>cringe'}
    d['actors'] = [mayor((42.0, 0, 5.6), -25, poses=[dict(t=0, pose='sad')], look=[dict(t=0, yaw=-25, pitch=16)])]

    d = shot('vf03_sank', TOWN, DAY, lights=ST_DAY, pitch_ok=True)
    T = d['T']
    d['props'] = street(night=False)
    d['actors'] = [mayor((41.4, 0, 6.2), -25, poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='shrug')], look=[dict(t=0, yaw=0, pitch=0)])]
    d['camera'] = dict(keys=push(T, (39.4, 4.6, 16.5), (40.6, 3.8, 5.0), 48, d=1.0), handheld=0.05)
    d['dirs'] = {'mayor': '0>side_eye, ground>shrug'.replace('shrug', 'chill_smirk')}

    d = shot('vf04_chimney', TOWN, DAY, lights=ST_DAY, pitch_ok=True, qc_ignore=['foot_float', 'actor_in_geometry', 'walk_through'])
    T = d['T']
    d['props'] = street(night=False)
    m0, m1 = (39.6, 12.2, -5.0), (40.6, 12.9, -5.0)
    d['actors'] = [mayor(m0, 90, poses=[dict(t=0, pose='climb')], move=[dict(t=-1, pos=list(m0), rotY=90), dict(t=0.3, pos=list(m0), rotY=90),
                                                                         dict(t=T, pos=list(m1), rotY=90), dict(t=99, pos=list(m1), rotY=90)])]
    d['actors'][0]['float'] = True
    d['camera'] = dict(keys=push(T, (50.0, 15.0, 12.0), (40.5, 13.4, -4.5), 48, d=1.2), handheld=0.05)
    d['dirs'] = {'mayor': '0>determined'}

    # ================= 6: the big night; everybody locks their door; hopes it isn't them (night)
    d = shot('vg01_bignight', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True, cont={'break': True})
    T = d['T']
    d['props'] = street(locks=('bakery', 'mayor'))
    w0 = [((3.4, 0.2, 10.8), (1.7, 0, 15.8), -19), ((-5.0, 0.2, 11.0), (-3.3, 0, 14.4), 28)]
    d['actors'] = [extra(i, a0, yaw, pose='run', face=('shocked_big', 'nervous_sweat')[i], seed=11, move=walkto(a0, a1, 0.0, T + 0.3, yaw)) for i, (a0, a1, yaw) in enumerate(w0)]
    d['bursts'] = fireworks(T, (-4, 38, -40), seed=7, n=3, span=(22, 6), big=1.5)
    d['camera'] = dict(keys=roll_(push(T, (-0.6, 2.6, 24.6), (-0.6, 4.8, 10.0), 52, d=-1.0), -3, 2), handheld=0.5)

    d = shot('vg02_locks', TOWN, NIGHT, lights=ST_NIGHT + [dict(pos=[0, 5, 28], color='#ffd8a0', intensity=26, dist=16)], close=True)
    T = d['T']
    lk = []
    for k, (nm, tt) in enumerate((('s1', 0.15), ('s2', 0.45), ('s3', 0.75))):
        p0 = LOCKS[nm]['pos']
        lk.append(keyed('lk_' + nm, 'lightest/padlock', [(0, (p0[0], p0[1] + 0.7, p0[2] - 0.6), (0, 180, 0)), (tt, (p0[0], p0[1] + 0.7, p0[2] - 0.6), (0, 180, 0)),
                                                       (tt + 0.12, tuple(p0), (0, 180, 0)), (T + 1, tuple(p0), (0, 180, 0))]))
    d['props'] = street() + lk
    d['camera'] = dict(keys=push(T, (1.4, 3.2, 19.6), (1.1, 3.6, 33.0), 46, d=1.6, side=-0.6), handheld=0.35)
    d['actors'] = [extra(0, (3.3, 0, 29.8), -165, pose='stand', face='nervous_sweat', seed=12, look=[dict(t=0, yaw=25, pitch=0)])]

    d = shot('vg03_hopes', TOWN, NIGHT, lights=ST_NIGHT + [dict(pos=[-19, 5, 28], color='#ffd8a0', intensity=26, dist=16)], pitch_ok=True)
    T = d['T']
    d['props'] = street(locks=('s1',))
    d['actors'] = [extra(0, (-16.7, 0, 27.6), -172, pose='hold_hands', face='scared', seed=12, look=[dict(t=0, yaw=0, pitch=-12)]),
                   extra(1, (-21.3, 0, 29.6), 165, pose='cross_arms', face='nervous_sweat', seed=12, look=[dict(t=0, yaw=0, pitch=-8)])]
    d['bursts'] = fireworks(T, (-19, 30, 70), seed=8, n=2, span=(12, 5), big=1.2)
    d['camera'] = dict(keys=push(T, (-18.6, 3.2, 17.0), (-18.5, 4.3, 30.0), 48, d=1.4), handheld=0.35)

    # ================= 7: our house (WELCOME, EVERYONE: the twist clue); me + Grandma; two rooms, one couch; Waffles; a sandwich
    d = shot('vh01_ours', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = street(locks=('fig', 'milo'))
    d['camera'] = dict(keys=push(T, (-1.2, 5.0, 14.0), (-1.8, 2.4, 2.0), 50, d=0.8), handheld=0.04)

    kp, gp = (-1.8, 0, 6.6), (3.0, 0, 6.2)
    d = shot('vh02_grandma', TOWN, NIGHT, lights=ST_NIGHT + [dict(pos=[0.6, 6, 12], color='#ffe0b0', intensity=24, dist=14)])
    T = d['T']
    kp, gp = (-1.5, 0, 14.0), (3.0, 0, 12.4)
    d['props'] = street(doors={'ours': -95})
    d['actors'] = [kai(kp, 15, poses=[dict(t=0, pose='stand'), dict(t=0.25, pose='wave')]), gran(gp, -15, poses=[dict(t=0, pose='wave')])]
    d['camera'] = dict(keys=push(T, (1.1, 3.4, 26.6), (1.0, 4.0, 12.0), 48, d=1.8, side=-0.6), handheld=0.35)
    d['dirs'] = {'kai': '0>grin, 0.7>wink', 'gran': '0>happy'}

    d = shot('vh03_rooms', LIV, 'night_room', lights=LIV_L, cont={'break': True}, setStrip='^(Gift|TreeSkirt)', pitch_ok=True)
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [kai((1.0, 0, 2.5), 4, poses=[dict(t=0, pose='shrug')])]
    d['camera'] = dict(keys=on('kai', T, -14, dist=9.4, dy=-0.9, fov=46, push_=0.8, yaw2=12, pitch=1), handheld=0.35)
    d['dirs'] = {'kai': '0>squint_doubt, 0.6>cringe'}

    d = shot('vh04_couch', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', pitch_ok=True)
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [gran(COUCH_L, 0, poses=[dict(t=0, pose='sit')])]
    d['camera'] = dict(keys=push(T, (2.6, 4.6, 4.0), (2.6, 3.2, -7.0), 48, d=0.8), handheld=0.04)
    d['dirs'] = {'gran': '0>smile_small'}

    d = shot('vh05_waffles', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', pitch_ok=True)
    T = d['T']
    d['props'] = LIV_PROPS + [keyed('waf', 'forget/dog', [(0, (2.6, 0.0, 2.6), (0, 20, 0)), (T, (2.6, 0.0, 2.6), (0, 40, 0))], size=0.45)]
    d['actors'] = [kai((5.7, 0, 1.4), -35, poses=[dict(t=0, pose='kneel_reach')], look=[dict(t=0, yaw=0, pitch=8)])]
    d['camera'] = dict(keys=push(T, (3.2, 1.9, 11.0), (4.2, 2.3, 1.8), 50, d=1.6), handheld=0.35)
    d['dirs'] = {'kai': '0>happy, 0.6>squint_laugh'}

    d = shot('vh06_sandwich', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', close=True)
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [kai((2.0, 0, 3.0), 5, poses=[dict(t=0, pose='shrug')],
                       props=[dict(asset='forget/dog', on='LeftArm', offset=[0, -2.2, 0.3], rot=[0, 0, 0], size=0.42),
                              dict(asset='lightest/bread_loaf', on='RightArm', offset=[0, -2.2, 0.3], rot=[0, 90, 0])])]
    d['camera'] = dict(keys=MS('kai', T, 4, dist=8.8, push_=1.4, dy=-0.9), handheld=0.35, focus='kai.Head')
    d['dirs'] = {'kai': '0>skeptical, sandwich>squint_laugh'}

    # ================= 8: Grandma never worries: "A house is only as heavy as who's inside it." (mouth moves)
    d = shot('vi01_never', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', pitch_ok=True)
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [gran(COUCH_L, 25, poses=[dict(t=0, pose='sit')]), kai(COUCH_R, 10, poses=[dict(t=0, pose='sit')], look=[dict(t=0, yaw=-12, pitch=0)])]
    d['camera'] = dict(keys=push(T, (8.6, 4.4, 4.0), (4.0, 3.7, -6.9), 48, d=1.4, side=-0.6), handheld=0.35)
    d['dirs'] = {'gran': '0>relieved', 'kai': '0>sweat_nervous'}

    d = shot('vi02_says', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', close=True)
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [gran(COUCH_L, 10, poses=[dict(t=0, pose='sit')], look=[dict(t=0, yaw=15, pitch=0)]), kai(COUCH_R, -10, poses=[dict(t=0, pose='sit')])]
    d['camera'] = dict(keys=on('gran', T, 30, dist=7.8, dy=-0.9, push_=0.9, yaw2=20), handheld=0.35, focus='gran.Head')
    d['dirs'] = {'gran': '0>smile_small', 'kai': '0>confused'}

    d = shot('vi03_inside', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', close=True, talk=True, say=[('gran', 8, 'house', 8, 'it')])
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [gran(COUCH_L, 10, poses=[dict(t=0, pose='sit'), dict(t=0.5, pose='sit_wave')], look=[dict(t=0, yaw=15, pitch=0)]),
                   kai(COUCH_R, -10, poses=[dict(t=0, pose='sit')])]
    d['camera'] = dict(keys=CU('gran', T, 18, dist=5.4, push_=1.0), handheld=0.05, focus='gran.Head')
    d['dirs'] = {'gran': '0>smile_small, heavy>happy', 'kai': '0>confused'}

    # ================= 9: everyone says ours is the lightest (day street); kids at school say goodbye. Early.
    d = shot('vj01_everyone', TOWN, DAY, lights=ST_DAY, pitch_ok=True, cont={'break': True})
    T = d['T']
    d['props'] = street(night=False)
    gos = [((-1.7, 0, 18.2), 40, 'whisper', 'side_eye'), ((2.9, 0, 16.4), -28, 'cross_arms', 'smug_grin')]
    d['actors'] = [extra(i, p, r, pose=po, face=f, seed=14) for i, (p, r, po, f) in enumerate(gos)]
    d['camera'] = dict(keys=push(T, (0.4, 3.0, 28.0), (0.5, 4.2, 15.0), 48, d=1.8, side=0.6), handheld=0.35)

    d = shot('vj02_ours', TOWN, DAY, lights=ST_DAY, pitch_ok=True)
    T = d['T']
    d['props'] = street(night=False)
    d['actors'] = [kai(IN_WIN, 0, look=[dict(t=0, yaw=8, pitch=0)])]
    d['camera'] = dict(keys=push(T, (4.2, 4.3, 10.4), (2.7, 4.3, 0.5), 44, d=1.8), handheld=0.3, focus='kai.Head')
    d['dirs'] = {'kai': '0>sad, 0.6>pout'}

    kids = [((-5.2, 0, 1.0), 25, 'sad_wobble'), ((5.4, 0, 0.6), -25, 'pout'), ((-2.6, 0, -4.0), 10, 'sad'), ((3.0, 0, -4.6), -10, 'teary')]
    d = shot('vj03_kids', SCH, 'sunny_day', cont={'break': True})
    T = d['T']
    kids = [((-4.2, 0, 0.6), 18, 'sad_wobble'), ((4.2, 0, 0.0), -18, 'teary'), ((-6.6, 0, -5.0), 15, 'sad'), ((6.8, 0, -5.4), -15, 'pout')]
    d['actors'] = [kai((0, 0, 5.0), 180, poses=[dict(t=0, pose='stand')])] + \
        [extra(i, p, r, pose='wave', face=f, seed=15, scale=0.95) for i, (p, r, f) in enumerate(kids)]
    d['actors'][0]['rotY'] = 0
    d['camera'] = dict(keys=push(T, (0.9, 3.0, 16.4), (0.2, 4.0, 2.0), 46, d=1.8, side=-0.8), handheld=0.35)
    d['dirs'] = {'kai': '0>side_eye, 0.6>confused'}

    d = shot('vj04_goodbye', SCH, 'sunny_day', close=True)
    T = d['T']
    d['actors'] = [kai((0, 0, 5.0), 0), extra(0, (-5.2, 0, 1.0), 25, pose='wave', face='sad_wobble', seed=15, scale=0.95)]
    d['camera'] = dict(keys=on('kai', T, 16, dist=7.6, dy=-0.6, push_=1.2, yaw2=8), handheld=0.35, focus='kai.Head')
    d['dirs'] = {'kai': '0>side_eye, early>deadpan'}

    # ================= 10-11: I tried everything: socks full of rocks; a bathtub of soup; sitting really, really hard
    socks = [P(f'sk{i}', 'lightest/rock_sock', (x, 0.0, z), (0, r, 0)) for i, (x, z, r) in enumerate(((-1.5, 4.0, 30), (0.2, 5.2, -50), (-1.2, 6.2, 80), (5.8, 3.0, -20),
                                                                                                     (-0.4, 2.6, 110), (6.2, 5.6, 10), (1.8, 6.0, 60)))]
    d = shot('vk01_tried', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', close=True, cont={'break': True})
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [kai((2.0, 0, 2.6), 10, poses=[dict(t=0, pose='hands_hips'), dict(t=0.3, pose='fist_up')])]
    d['camera'] = dict(keys=on('kai', T, -4, dist=8.2, dy=-0.7, push_=1.2, yaw2=18, pitch=-5), handheld=0.4, focus='kai.Head')
    d['dirs'] = {'kai': '0>determined, everything>fired_up'}

    d = shot('vk02_socks', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', pitch_ok=True)
    T = d['T']
    d['props'] = LIV_PROPS + socks
    d['actors'] = [kai((2.6, 0, 3.6), 5, poses=[dict(t=0, pose='fist_up')], props=[dict(asset='lightest/rock_sock', on='RightArm', offset=[0, -2.1, 0.6], rot=[0, 0, 0])])]
    d['camera'] = dict(keys=push(T, (3.4, 2.6, 13.2), (2.6, 3.4, 3.0), 48, d=1.4, side=-0.8), handheld=0.35)
    d['dirs'] = {'kai': '0>determined_grin'}

    d = shot('vk03_rocks', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', close=True, pitch_ok=True)
    T = d['T']
    d['props'] = LIV_PROPS + socks
    d['actors'] = [kai((2.6, 0, 3.6), 5, poses=[dict(t=0, pose='carry'), dict(t=0.3, pose='shrug_sad')],
                       props=[dict(asset='lightest/rock_sock', on='RightArm', offset=[0, -2.1, 0.6], rot=[0, 0, 0])], look=[dict(t=0, yaw=0, pitch=25)])]
    d['camera'] = dict(keys=push(T, (3.0, 2.0, 11.0), (2.8, 2.4, 4.0), 46, d=1.0), handheld=0.05)
    d['dirs'] = {'kai': '0>gritted, rocks>sweat_nervous'}

    TUB = (-1.6, 0.0, 1.5)
    d = shot('vk04_soup', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', pitch_ok=True)
    T = d['T']
    d['props'] = LIV_PROPS + [P('tub', 'lightest/soup_tub', TUB)]
    d['actors'] = [kai((2.6, 0, 2.8), -30, poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='cheer_one')])]
    d['bursts'] = [sparkle(0.2, [TUB[0], 3.2, TUB[2]], '#ffd8a0', 10, 0.18, 0.8, 1.0)]
    d['camera'] = dict(keys=push(T, (2.6, 4.2, 12.4), (0.9, 3.6, 1.8), 48, d=1.8, side=-0.6), handheld=0.35)
    d['dirs'] = {'kai': '0>determined_grin, 0.6>fired_up'}

    d = shot('vk05_sitting', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', pitch_ok=True)
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [kai(COUCH_R, 0, poses=[dict(t=0, pose='sit')])]
    d['camera'] = dict(keys=push(T, (6.6, 4.4, 3.0), (6.6, 3.0, -6.9), 48, d=1.0), handheld=0.05, shake=[dict(t=R(d, 'sitting', 11), amp=0.12, dur=0.4)])
    d['dirs'] = {'kai': '0>determined, sitting>gritted'}

    d = shot('vk06_hard', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', close=True)
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [kai(COUCH_R, 0, poses=[dict(t=0, pose='sit')])]
    d['camera'] = dict(keys=CU('kai', T, 0, dist=5.2, push_=1.4), handheld=0.08, focus='kai.Head',
                       shake=[dict(t=0.1, amp=0.1, dur=0.3), dict(t=R(d, 'really', 11, 1), amp=0.14, dur=0.35), dict(t=R(d, 'hard', 11), amp=0.18, dur=0.4)])
    d['dirs'] = {'kai': '0>gritted, hard>sweat_nervous'}

    # ================= 12: Milo gave me his bowling ball. "It's all I've got." (day, our step; mouth moves)
    km, mm = (-0.4, 0, 6.2), (-5.0, 0, 6.8)
    d = shot('vl01_milo', TOWN, DAY, lights=ST_DAY, cont={'break': True})
    T = d['T']
    d['props'] = street(night=False, doors={'ours': -95})
    d['actors'] = [kai(km, -60), milo(mm, 45, ball=True, poses=[dict(t=0, pose='stand')])]
    d['camera'] = dict(keys=push(T, (-2.8, 3.2, 20.6), (-2.8, 3.9, 6.0), 50, d=1.8), handheld=0.35)
    d['dirs'] = {'kai': '0>confused', 'milo': '0>smile_small'}

    d = shot('vl02_ball', TOWN, DAY, lights=ST_DAY, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = street(night=False, doors={'ours': -95})
    d['actors'] = [kai(km, -100), milo(mm, 55, ball=True, poses=[dict(t=0, pose='stand'), dict(t=0.2, pose='offer')])]
    d['camera'] = dict(keys=push(T, (-1.6, 3.4, 15.0), (-4.2, 3.9, 6.8), 44, d=1.4), handheld=0.35, focus='milo.Head')
    d['dirs'] = {'kai': '0>awe', 'milo': '0>blush_shy'}

    d = shot('vl03_allgot', TOWN, DAY, lights=ST_DAY, close=True, talk=True, say=[('milo', 12, 'its', 12, 'got')])
    T = d['T']
    d['props'] = street(night=False, doors={'ours': -95})
    d['actors'] = [kai(km, -100), milo(mm, 55, ball=True, poses=[dict(t=0, pose='offer')])]
    d['camera'] = dict(keys=on('milo', T, 62, dist=7.0, dy=-0.5, push_=1.2, yaw2=52), handheld=0.35, focus='milo.Head')
    d['dirs'] = {'milo': '0>smile_small, got>teary', 'kai': '0>awe'}

    # ================= 13-15: ten minutes to midnight, the ground shook; BOOM x3; the giant was walking (night)
    d = shot('vm01_ten', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True, cont={'break': True})
    T = d['T']
    d['props'] = street(locks=('fig', 'milo', 'bakery'))
    d['actors'] = [kai(IN_WIN, 0, look=[dict(t=0, yaw=0, pitch=-15)])]
    d['bursts'] = fireworks(T, (0, 36, -40), seed=9, n=2, span=(16, 5), big=1.4)
    d['camera'] = dict(keys=push(T, (5.6, 3.4, 13.6), (2.0, 5.4, 0.0), 48, d=1.8), handheld=0.4)
    d['dirs'] = {'kai': '0>sweat_nervous, 0.6>scared'}

    d = shot('vm02_shook', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', pitch_ok=True, cont={'break': True})
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [gran(COUCH_L, 25, poses=[dict(t=0, pose='sit')]), kai(COUCH_R, 10, poses=[dict(t=0, pose='sit')])]
    sh = R(d, 'shook', 13)
    d['camera'] = dict(keys=push(T, (8.6, 4.4, 3.6), (4.0, 3.7, -6.9), 48, d=0.8, side=-0.6), handheld=0.4, shake=[dict(t=sh, amp=0.3, dur=0.5)])
    d['dirs'] = {'gran': '0>happy, shook>shocked', 'kai': '0>tired, shook>huge_shock'}

    d = shot('vn01_boom', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True, cont={'break': True})
    T = d['T']
    bt = [R(d, 'boom', 14, k) for k in range(3)]
    g0 = (2.0, 0.0, -78.0)
    steps = [(-1, g0), (bt[0] - 0.35, g0)]
    for k, t in enumerate(bt):
        steps.append((t, (g0[0], 0.0, g0[2] + 5.0 * (k + 1))))
    steps.append((99, steps[-1][1]))
    d['props'] = street(locks=('fig', 'milo', 'bakery', 'mayor'))
    d['actors'] = [giant(g0, 0, poses=[dict(t=0, pose='walk')], move=[dict(t=t, pos=list(p), rotY=0) for t, p in steps])]
    d['bursts'] = [dust(t + 0.02, [g0[0] + (-6 if k % 2 else 6), 1.0, g0[2] + 5.0 * (k + 1) + 4], 30, 8.0, 1.8, 1.0) for k, t in enumerate(bt)]
    d['camera'] = dict(keys=push(T, (8.0, 20.0, 30.0), (3.0, 4.0, -58.0), 40, d=0.6), handheld=0.05,
                       shake=[dict(t=t, amp=0.4, dur=0.3) for t in bt])

    d = shot('vn02_walking', TOWN, NIGHT, lights=ST_NIGHT + [dict(pos=[0, 30, -40], color='#9aa8ff', intensity=50, dist=60)], pitch_ok=True)
    T = d['T']
    g0, g1 = (0.0, 0.0, -64.0), (0.0, 0.0, -56.0)
    d['props'] = street(locks=('fig', 'milo', 'bakery', 'mayor'))
    d['actors'] = [giant(g0, 0, poses=[dict(t=0, pose='walk')], move=walkto(g0, g1, 0.0, T + 0.4, 0))]
    d['bursts'] = fireworks(T, (0, 60, 10), seed=10, n=3, span=(30, 8), big=1.8)
    d['camera'] = dict(keys=push(T, (14.0, 18.0, -128.0), (0.0, 22.0, -50.0), 54, d=3.0), handheld=0.06)

    # ================= 16-17: the bakery (clunk), Mr. Fig's house (clonk), the mayor's house bends the scale; his hand comes down for ours
    d = shot('vo01_bakery', TOWN, NIGHT, lights=FIELD, pitch_ok=True, cont={'break': True})
    T = d['T']
    tc = R(d, 'clunk', 16)
    d['props'] = carry('hb', HOUSE['bakery'], HALF['bakery'], [(0.0, (SC[0], 26.0, SC[2])), (tc, S0), (T + 2, S0)], release=tc + 0.05) + \
        scale_set([(0, REST), (tc, REST)] + swing(tc, REST, BAKERY_A, 0.4)[1:])
    d['camera'] = dict(keys=push(T, (90.0, 10.5, 22.0), (104.0, 15.0, -6.0), 52, d=1.4), handheld=0.06, shake=[dict(t=tc, amp=0.3, dur=0.35)])

    d = shot('vo02_fig', TOWN, NIGHT, lights=FIELD, pitch_ok=True)
    T = d['T']
    tc = R(d, 'clonk', 16)
    d['props'] = carry('hf', HOUSE['fig'], HALF['fig'], [(0.0, (SC[0], 24.0, SC[2])), (tc, S0), (T + 2, S0)], release=tc + 0.05) + \
        scale_set([(0, REST), (tc, REST)] + swing(tc, REST, FIG_A, 0.4)[1:])
    d['camera'] = dict(keys=push(T, (117.0, 10.5, 22.0), (104.0, 15.0, -6.0), 52, d=1.4), handheld=0.06, shake=[dict(t=tc, amp=0.25, dur=0.3)])

    d = shot('vo03_mayor', TOWN, NIGHT, lights=FIELD, pitch_ok=True)
    T = d['T']
    tc = R(d, 'house', 16, 1) - 0.05
    tb = R(d, 'bent', 16)
    d['props'] = carry('hy', HOUSE['mayor'], HALF['mayor'], [(0.0, (SC[0], 26.0, SC[2])), (tc, S0), (tb, (SC[0], TRAY - 0.9, SC[2])), (T + 2, (SC[0], TRAY - 0.9, SC[2]))],
                       release=tb + 0.1)
    d['props'][0]['keys'] = [dict(k, rot=[0, 0, (-7 if k['t'] >= tb else 0)]) for k in d['props'][0]['keys']]
    d['props'] += scale_set([(0, REST), (tc, REST)] + swing(tc, REST, 120, 0.3)[1:3] + swing(tb, 120, MAYOR_A, 0.35)[1:],
                            tray=[(0, 0, 0), (tc, 0, 0), (tb, -0.9, -7), (T + 1, -0.9, -7)])
    d['bursts'] = [dust(tb, [SC[0], TRAY, SC[2] + 6], 26, 6.0, 1.2, 0.9)]
    d['camera'] = dict(keys=push(T, (99.0, 6.0, 25.0), (104.0, 13.0, -6.0), 52, d=1.2), handheld=0.06,
                       shake=[dict(t=tc, amp=0.3, dur=0.3), dict(t=tb, amp=0.5, dur=0.5)])

    d = shot('vp01_hand', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    off = HALF['ours'] + 4.5 * 0.62 + 0.2
    arms = [keyed(nm, 'lightest/giant_arm', [(0, (s * off, 34.0, -2.5), (0, 0, -s * 10)), (T, (s * off, 7.0, -2.5), (0, 0, -s * 6))], size=0.62)
            for s, nm in ((-1, 'gl'), (1, 'gr'))]
    d['props'] = street(locks=('fig', 'milo')) + arms
    d['actors'] = [kai(IN_WIN, 0, look=[dict(t=0, yaw=-10, pitch=-35)])]
    d['camera'] = dict(keys=push(T, (4.8, 2.0, 16.0), (3.0, 7.0, -2.5), 54, d=1.6), handheld=0.5)
    d['dirs'] = {'kai': '0>huge_shock'}

    # ================= 18: Grandma grabbed my hand; Waffles hid in the soup (inside)
    d = shot('vp02_grab', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', hug=['gran', 'kai'], cont={'break': True})
    T = d['T']
    d['props'] = LIV_PROPS
    d['actors'] = [gran((0.6, 0, 1.6), 45, poses=[dict(t=0, pose='stand'), dict(t=0.25, pose='take_hand')]),
                   kai((3.6, 0, 2.2), -40, poses=[dict(t=0, pose='stand'), dict(t=0.25, pose='give_hand')], look=[dict(t=0, yaw=15, pitch=-10)])]
    d['camera'] = dict(keys=push(T, (2.4, 3.6, 12.4), (2.2, 4.0, 1.5), 46, d=1.6), handheld=0.5, shake=[dict(t=0.1, amp=0.15, dur=0.4)])
    d['dirs'] = {'gran': '0>determined', 'kai': '0>scared'}

    d = shot('vp03_soup', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', close=True, pitch_ok=True)
    T = d['T']
    d['props'] = LIV_PROPS + [P('tub', 'lightest/soup_tub', TUB), keyed('waf', 'forget/dog', [(0, (TUB[0] + 0.6, 3.0, TUB[2]), (0, 0, 0)), (0.25, (TUB[0] + 0.6, 3.0, TUB[2]), (0, 0, 0)),
                                                                                           (0.5, (TUB[0] + 0.6, 2.3, TUB[2]), (0, 0, 0)), (T + 1, (TUB[0] + 0.6, 2.3, TUB[2]), (0, 0, 0))], size=0.45)]
    d['bursts'] = [sparkle(0.45, [TUB[0] + 0.6, 2.7, TUB[2]], '#e0883a', 16, 0.22, 1.0, 0.7)]
    d['camera'] = dict(keys=push(T, (TUB[0] + 0.6, 4.4, TUB[2] + 6.2), (TUB[0] + 0.6, 2.6, TUB[2]), 44, d=1.0), handheld=0.05)

    # ================= 19-20: our house on the scale; the needle barely moved; LIGHTEST
    d = shot('vq01_onscale', TOWN, NIGHT, lights=FIELD + [HOOK_LIGHT], pitch_ok=True, cont={'break': True})
    T = d['T']
    tp = R(d, 'scale', 19)
    d['props'] = carry('hs', HOUSE['ours'], HALF['ours'], [(0.0, (SC[0], 24.0, SC[2])), (tp, S0), (T + 2, S0)]) + scale_set([(0, REST)])
    d['actors'] = [kai_in(face_up=-15)]
    d['camera'] = dict(keys=roll_(push(T, (114.0, 14.0, 13.0), (105.4, 17.6, -4.0), 48, d=2.0), 4, -2), handheld=0.4)
    d['dirs'] = {'kai': '0>scared'}

    d = shot('vq02_barely', TOWN, NIGHT, lights=FIELD, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = [tray_house('hs', HOUSE['ours'])] + scale_set([(0, REST), (0.15, REST)] + swing(0.2, REST, OURS, 0.3)[1:] + tremble(0.7, T + 1, OURS, 1.2, 6))
    d['camera'] = dict(keys=push(T, (104.0, 8.0, 14.0), (104.0, 6.6, 2.5), 46, d=2.0), handheld=0.04)

    d = shot('vq03_lightest', TOWN, NIGHT, lights=FIELD + [dict(pos=[101.0, 8.0, 6.0], color='#ff3030', intensity=30, dist=8,
                                                               keys=[dict(t=0, v=0), dict(t=0.06, v=1), dict(t=0.4, v=0.4)])], close=True, pitch_ok=True)
    T = d['T']
    d['props'] = [tray_house('hs', HOUSE['ours'])] + scale_set(tremble(0, T + 1, OURS, 1.2, 6))
    d['camera'] = dict(keys=push(T, (102.4, 8.2, 12.6), (102.9, 7.6, 2.4), 40, d=1.0), handheld=0.04, shake=[dict(t=0.04, amp=0.12, dur=0.3)])

    # ================= 21: the giant takes a deep breath (his mouth over our house); our curtains pull toward the window
    GZ = (104.0, -16.0, -36.0)
    d = shot('vr01_breath', TOWN, NIGHT, lights=FIELD + [dict(pos=[104, 30, -14], color='#ffe2b8', intensity=40, dist=30)], pitch_ok=True,
             qc_ignore=['actor_in_geometry', 'foot_float', 'foot_sink'])
    T = d['T']
    d['props'] = [tray_house('hs', HOUSE['ours'])] + scale_set(tremble(0, T + 1, OURS, 1.0, 6))
    d['actors'] = [giant(GZ, 0, look=[dict(t=0, yaw=0, pitch=18)])]
    d['actors'][0]['float'] = True
    pts = [(104 + dx, 18 + 1.5 * k, -4 - 6 * k) for k, dx in enumerate((-2, 2, -1, 1, 0))]
    d['bursts'] = [puff(0.1 + 0.16 * k, p, n=18, size=1.4, spread=2.5, life=0.8) for k, p in enumerate(pts)]
    d['camera'] = dict(keys=push(T, (121.0, 16.6, 13.0), (107.6, 22.6, -18.0), 48, d=2.4), handheld=0.4)
    d['dirs'] = {'giant': '0>gasp'}

    CURT = [(3.95, 9.6, -9.3), (6.05, 9.6, -9.3)]

    def curtains(t0, T, amp=55):
        ks = []
        for i, p in enumerate(CURT):
            seq = [(0, p, (0, 0, 0)), (t0, p, (0, 0, 0))]
            t, k = t0 + 0.25, 0
            while t < T + 1:
                seq.append((t, p, (amp + (8 if k % 2 else -6), (-12 if i == 0 else 12), 0)))
                t += 0.2
                k += 1
            ks.append(keyed(f'cu{i}', 'lightest/curtain', seq, size=0.95))
        return ks
    LIV_CURT = '^(Gift|TreeSkirt|Curtain|WinSwag)'
    d = shot('vr02_curtains', LIV, 'night_room', lights=LIV_L, setStrip=LIV_CURT, pitch_ok=True, cont={'break': True})
    T = d['T']
    tcu = R(d, 'curtains', 21)
    d['props'] = LIV_PROPS + curtains(tcu - 0.1, T)
    d['actors'] = [gran(COUCH_L, 10, poses=[dict(t=0, pose='sit')], look=[dict(t=0, yaw=-30, pitch=-20)]),
                   kai(COUCH_R, -10, poses=[dict(t=0, pose='sit')], look=[dict(t=0, yaw=30, pitch=-20)])]
    d['bursts'] = [sparkle(tcu + 0.2 + 0.2 * k, [5.0, 6.5, -8.0], '#e6f2ff', 14, 0.25, 1.4, 0.7) for k in range(4)]
    d['camera'] = dict(keys=push(T, (5.0, 5.4, 7.0), (5.0, 6.2, -9.0), 50, d=1.0), handheld=0.06)
    d['dirs'] = {'gran': '0>shocked', 'kai': '0>huge_shock'}

    d = shot('vr03_window', LIV, 'night_room', lights=LIV_L, setStrip=LIV_CURT, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = LIV_PROPS + curtains(0.0, T, amp=70)
    d['actors'] = [kai(COUCH_R, -10, poses=[dict(t=0, pose='sit'), dict(t=0.2, pose='sit_hug')], look=[dict(t=0, yaw=30, pitch=-20)])]
    d['bursts'] = [sparkle(0.1 + 0.15 * k, [5.0, 6.8, -8.6], '#e6f2ff', 14, 0.25, 1.6, 0.7) for k in range(4)]
    d['camera'] = dict(keys=push(T, (3.2, 5.2, 2.4), (5.6, 5.2, -8.0), 48, d=1.4), handheld=0.5)
    d['dirs'] = {'kai': '0>huge_shock'}

    # ================= 22: the only thing I could think of; I threw the window open; "Everybody! Get in our house!" (mouth)
    d = shot('vs01_only', LIV, 'night_room', lights=LIV_L, setStrip=LIV_CURT, close=True)
    T = d['T']
    d['props'] = LIV_PROPS + curtains(0.0, T, amp=50)
    d['actors'] = [kai((3.6, 0, 0.6), 15, poses=[dict(t=0, pose='stand'), dict(t=R(d, 'think', 22), pose='fist_up')])]
    d['camera'] = dict(keys=CU('kai', T, 15, dist=5.4, push_=1.0), handheld=0.06, focus='kai.Head')
    d['dirs'] = {'kai': '0>sweat_nervous, think>fired_up'}

    d = shot('vs02_threw', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True, cont={'break': True})
    T = d['T']
    to = R(d, 'threw', 22) + 0.1
    win = [keyed('wl', 'lightest/win_leaf', [(0, (1.2, 2.6, 2.05), (0, 0, 0)), (to, (1.2, 2.6, 2.05), (0, 0, 0)), (to + 0.2, (1.2, 2.6, 2.05), (0, -105, 0)),
                                              (T + 1, (1.2, 2.6, 2.05), (0, -100, 0))]),
           keyed('wr', 'lightest/win_leaf', [(0, (4.4, 2.6, 2.05), (0, 180, 0)), (to, (4.4, 2.6, 2.05), (0, 180, 0)), (to + 0.2, (4.4, 2.6, 2.05), (0, 285, 0)),
                                              (T + 1, (4.4, 2.6, 2.05), (0, 280, 0))])]
    d['props'] = street(locks=('fig', 'milo')) + win
    d['actors'] = [kai(IN_WIN, 0, poses=[dict(t=0, pose='stand'), dict(t=to, pose='cheer')])]
    d['bursts'] = fireworks(T, (2, 30, 60), seed=12, n=2, span=(14, 5), big=1.2)
    d['camera'] = dict(keys=push(T, (4.8, 4.2, 10.6), (2.9, 4.4, 1.0), 46, d=1.8), handheld=0.45)
    d['dirs'] = {'kai': '0>determined, open>fired_up'}

    d = shot('vs03_scream', TOWN, NIGHT, lights=ST_NIGHT + [dict(pos=[2.8, 5.0, 5.0], color='#ffd8a0', intensity=20, dist=8)], close=True,
             talk=True, say=[('kai', 22, 'everybody', 22, 'house')])
    T = d['T']
    d['props'] = [p for p in street(locks=('fig', 'milo'), doors={'winl': -100, 'winr': 280})]
    d['actors'] = [kai(IN_WIN, 0, poses=[dict(t=0, pose='shout')])]
    d['camera'] = dict(keys=CU('kai', T, 12, dist=5.6, push_=1.2), handheld=0.08, focus='kai.Head')
    d['dirs'] = {'kai': '0>shouting'}

    # ================= 23: nobody moved; every door stayed locked (Milo's: the crown in his window = crossover egg)
    d = shot('vt01_nobody', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = street(locks=('bakery', 'fig', 'milo', 'mayor'), doors={'winl': -100, 'winr': 280})
    d['actors'] = [kai(IN_WIN, 0, poses=[dict(t=0, pose='stand')], look=[dict(t=0, yaw=10, pitch=0)])]
    d['camera'] = dict(keys=push(T, (6.8, 4.6, 10.4), (1.2, 4.6, 0.0), 50, d=0.9, side=-0.8), handheld=0.35)
    d['dirs'] = {'kai': '0>awe, 0.6>sad_wobble'}

    CROWN = P('crown', 'king/crown', (21.0, 2.78, 2.9), (0, -15, 0), size=1.3)
    d = shot('vt02_locked', TOWN, NIGHT, lights=ST_NIGHT + [dict(pos=[16.0, 4.0, 8.0], color='#ffd8a0', intensity=10, dist=8)], close=True, pitch_ok=True)
    T = d['T']
    d['props'] = street(locks=('milo',)) + [CROWN]
    d['camera'] = dict(keys=push(T, (19.8, 4.6, 15.5), (19.8, 3.4, 2.2), 44, d=1.0), handheld=0.04)

    # ================= 24: Milo's door opened. He ran in. His mom. The baker with a loaf. Mr. Fig pushing his piano. The whole street. The mayor last, down our chimney
    d = shot('vu01_milodoor', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    to = R(d, 'opened', 24) - 0.1
    dm = keyed('d_milo', 'lightest/door_leaf', [(0, (15.2, 0.2, 2.05), (0, 0, 0)), (to, (15.2, 0.2, 2.05), (0, 0, 0)), (to + 0.18, (15.2, 0.2, 2.05), (0, -110, 0)),
                                               (T + 1, (15.2, 0.2, 2.05), (0, -100, 0))])
    lock = keyed('lk_m', 'lightest/padlock', [(0, (17.0, 2.7, 2.4), (0, 0, 0)), (to, (17.0, 2.7, 2.4), (0, 0, 0)), (to + 0.3, (18.4, 0.3, 4.4), (80, 30, 0)), (T + 1, (18.4, 0.3, 4.4), (90, 30, 0))])
    m0, m1 = (16.4, 0, 3.6), (16.4, 0, 11.0)
    d['props'] = [p for p in street() if p['id'] != 'd_milo'] + [dm, lock, CROWN]
    d['actors'] = [milo(m0, 0, poses=[dict(t=0, pose='run')], move=popout(m0, m1, to + 0.12, T + 0.6, 0))]
    d['qc_ignore'] = ['foot_float', 'foot_sink', 'foot_slide']
    d['camera'] = dict(keys=push(T, (10.8, 3.2, 17.0), (15.8, 4.0, 4.0), 48, d=-0.8), handheld=0.5)
    d['dirs'] = {'milo': '0>determined_grin'}

    m0, m1 = (-3.0, 0, 13.0), (-3.0, 0, 4.2)
    d = shot('vu02_ranin', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    m0, m1 = (-3.0, 0, 20.4), (-3.0, 0, 11.6)
    d['props'] = street(doors={'ours': -100, 'winl': -100, 'winr': 280})
    d['actors'] = [milo(m0, 180, poses=[dict(t=0, pose='run')], move=walkto(m0, m1, 0.0, T + 0.2, 180))]
    d['camera'] = dict(keys=on('milo', T, 168, dist=8.6, dy=-0.8, fov=46, push_=0.6, pitch=-5), handheld=0.6)
    d['dirs'] = {'milo': '0>fired_up'}

    a0, a1 = (16.4, 0, 3.6), (16.4, 0, 11.4)
    d = shot('vu03_mom', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True, qc_ignore=['foot_float', 'foot_sink', 'foot_slide'])
    T = d['T']
    d['props'] = [p for p in street(doors={'milo': -100}) if p['id'] != 'lk_m'] + [CROWN]
    d['actors'] = [mom(a0, 0, poses=[dict(t=0, pose='run')], move=walkto(a0, a1, 0.0, T + 0.3, 0))]
    d['camera'] = dict(keys=push(T, (8.0, 5.0, 21.0), (16.0, 3.8, 6.0), 50, d=0.8), handheld=0.06)
    d['dirs'] = {'mom': '0>determined'}

    b0, b1 = (-26.0, 0, 13.6), (-13.0, 0, 13.6)
    d = shot('vu04_baker', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = street(doors={'ours': -100})
    d['actors'] = [baker(b0, 90, loaf=True, poses=[dict(t=0, pose='run')], move=walkto(b0, b1, 0.0, T, 90))]
    d['camera'] = dict(keys=on('baker', T, 42, dist=9.2, dy=-0.8, fov=46, push_=0.5, yaw2=58, pitch=-4), handheld=0.6, focus='baker.Head')
    d['dirs'] = {'baker': '0>yell_happy'}

    p0, p1 = (-24.0, 0, 15.0), (-14.5, 0, 15.0)
    d = shot('vu05_fig', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = street(doors={'ours': -100}) + [keyed('pn', 'lightest/piano', [(0, p0, (0, 90, 0)), (T, p1, (0, 90, 0))])]
    f0, f1 = (p0[0] - 3.4, 0, p0[2]), (p1[0] - 3.4, 0, p1[2])
    d['actors'] = [fig(f0, 90, poses=[dict(t=0, pose='walk'), dict(t=0.05, pose='carry')], move=walkto(f0, f1, 0.0, T, 90))]
    d['camera'] = dict(keys=on('fig', T, 34, dist=9.4, dy=-0.7, fov=46, push_=0.6, yaw2=26, pitch=0, ox=1.2), handheld=0.5)
    d['dirs'] = {'fig': '0>gritted'}

    d = shot('vu06_street', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = [p for p in street(doors={'ours': -100, 'milo': -100}) if not p['id'].startswith('lk')]
    runs = []
    for i, (a0, yaw) in enumerate((((-9.0, 0, 13.0), 95), ((11.0, 0, 13.6), -95), ((-6.0, 0, 20.4), 135), ((8.4, 0, 20.4), -135))):
        a1 = (a0[0] + 5.0 * math.sin(math.radians(yaw)), 0, a0[2] + 5.0 * math.cos(math.radians(yaw)))
        runs.append(extra(i, a0, yaw, pose='run', face=['yell_happy', 'determined_grin', 'cheering'][i % 3], seed=21, move=walkto(a0, a1, 0.0, T + 0.4, yaw)))
    d['actors'] = runs + [fry((1.2, 0.24, 11.0), 8, poses=[dict(t=0, pose='happy_bounce')])]
    d['bursts'] = fireworks(T, (0, 34, -40), seed=13, n=2, span=(20, 5), big=1.4)
    d['camera'] = dict(keys=push(T, (2.4, 2.8, 24.6), (0.8, 4.4, 8.0), 50, d=1.8, side=-0.8), handheld=0.5)

    d = shot('vu07_mayor', TOWN, NIGHT, lights=ST_NIGHT + [dict(pos=[0, 14, 4], color='#ffd8a0', intensity=26, dist=14)], pitch_ok=True,
             qc_ignore=['foot_float'])
    T = d['T']
    mp = (CHIM_OURS[0], CHIM_OURS[1] + 0.2, CHIM_OURS[2])
    d['props'] = [p for p in street(doors={'ours': -100, 'milo': -100}) if not p['id'].startswith('lk')]
    d['actors'] = [mayor(mp, 20, poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='cheer_one')])]
    d['actors'][0]['float'] = True
    d['camera'] = dict(keys=push(T, (2.2, 12.6, 9.6), (-2.9, 15.0, -3.6), 46, d=1.4), handheld=0.4)
    d['dirs'] = {'mayor': '0>determined_grin, 0.6>yell_happy'}

    d = shot('vu08_chimney', TOWN, NIGHT, lights=ST_NIGHT + [dict(pos=[0, 14, 4], color='#ffd8a0', intensity=26, dist=14)], pitch_ok=True,
             qc_ignore=['foot_float', 'actor_in_geometry', 'foot_sink', 'prop_in_body'])
    T = d['T']
    d['props'] = [p for p in street(doors={'ours': -100, 'milo': -100}) if not p['id'].startswith('lk')]
    d['actors'] = [mayor(mp, 20, poses=[dict(t=0, pose='cheer')], move=[dict(t=-1, pos=list(mp)), dict(t=0.15, pos=list(mp)),
                                                                        dict(t=0.75, pos=[mp[0], mp[1] - 6.5, mp[2]]), dict(t=99, pos=[mp[0], mp[1] - 6.5, mp[2]])])]
    d['actors'][0]['float'] = True
    d['bursts'] = [dust(0.3, [mp[0], mp[1] + 0.3, mp[2]], 18, 1.4, 0.35, 0.8)]
    d['camera'] = dict(keys=push(T, (3.0, 12.6, 9.0), (-3.0, 12.8, -3.6), 48, d=0.8), handheld=0.05)
    d['dirs'] = {'mayor': '0>squint_laugh'}

    # ================= 25-26: squished so tight (the cat hides on the couch arm); heartbeats; Grandma: "Told you." (mouth)
    SQ = dict(kai=(2.2, 0, 3.4), gran=(-0.2, 0, 2.8), milo=(4.6, 0, 3.0), mom=(-2.6, 0, 1.4), baker=(6.8, 0, 1.4), mayor=(-5.4, 0, -6.2), fry=(0.8, 0, -1.2))
    PNI = (-6.0, 0.0, -1.0)

    def squish(d, cat=False):
        acts = [kai(SQ['kai'], 0), gran(SQ['gran'], 12), milo(SQ['milo'], -12), mom(SQ['mom'], 20), baker(SQ['baker'], -25, loaf=True),
                mayor(SQ['mayor'], 25, poses=[dict(t=0, pose='shrug')]), fig((PNI[0], 4.4 - 1.43 + 0.05, PNI[2] + 0.1), 30, poses=[dict(t=0, pose='sit')]),
                fry(SQ['fry'], 0)]
        bg = [extra(i, p, r, pose='stand', face=f, seed=31) for i, (p, r, f) in enumerate((((-2.2, 0, -3.4), 15, 'happy'), ((3.4, 0, -1.4), -10, 'grin'),
                                                                                          ((4.8, 0, -3.6), -20, 'smile_small'), ((-1.2, 0, -4.4), 5, 'starry_eyes')))]
        props = LIV_PROPS + [P('pn', 'lightest/piano', PNI, (0, 30, 0)), WAFFLES((5.6, 4.0, -7.2), (0, -20, 0))]
        if cat:
            props.append(CAT((7.4, 4.0, -9.0), (0, -20, 0)))
        d['props'] = props
        d['actors'] = acts + bg
        d['hug'] = [a['id'] for a in d['actors']]
        return d

    d = squish(shot('vv01_squished', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', pitch_ok=True, cont={'break': True}), cat=True)
    T = d['T']
    d['camera'] = dict(keys=push(T, (3.4, 7.2, 16.8), (2.6, 4.3, -2.0), 54, d=1.6), handheld=0.35)
    d['dirs'] = {'kai': '0>sweat_nervous', 'gran': '0>smile_small', 'milo': '0>squint_laugh', 'mom': '0>happy', 'baker': '0>grin',
                 'mayor': '0>cringe', 'fig': '0>chill_smirk', 'fry': '0>squint_laugh'}

    d = squish(shot('vv02_heartbeat', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', close=True))
    T = d['T']
    hb = [dict(t=0, look='kai.Head', off=[0, 0.1, 0], orbit=[5, 0, 6.4], fov=40)]
    t, k = 0.2, 0
    while t < T:
        hb.append(dict(t=round(t, 3), look='kai.Head', off=[0, 0.1, 0], orbit=[5, 0, 6.4 - 0.25 * (k + 1) - (0.25 if k % 2 == 0 else 0)], fov=40))
        t += 0.32
        k += 1
    d['camera'] = dict(keys=hb, handheld=0.03, focus='kai.Head')
    d['dirs'] = {'kai': '0>relieved', 'gran': '0>smile_small', 'milo': '0>happy'}

    d = squish(shot('vw01_whisper', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', close=True, talk=True, say=[('gran', 26, 'told', 26, 'you')]))
    T = d['T']
    d['actors'][1]['look'] = [dict(t=0, yaw=25, pitch=10)]
    d['camera'] = dict(keys=CU('gran', T, 30, dist=5.4, push_=0.8), handheld=0.04, focus='gran.Head')
    d['dirs'] = {'gran': '0>whisper, you>smile_small', 'kai': '0>relieved'}

    d = squish(shot('vw02_inside', LIV, 'night_room', lights=LIV_L, setStrip='^(Gift|TreeSkirt)', close=True))
    T = d['T']
    d['actors'][0]['look'] = [dict(t=0, yaw=-25, pitch=8)]
    d['camera'] = dict(keys=CU('kai', T, -20, dist=6.4, push_=0.9), handheld=0.04, focus='kai.Head')
    d['dirs'] = {'kai': '0>teary, inside>happy', 'gran': '0>smile_small'}

    # ================= 27: the needle dropped. And dropped. And slammed to the bottom (HEAVIEST)
    FULL_IN = [kai(KAI_IN_LOCAL, 0, parent='hs', look=[dict(t=0, yaw=0, pitch=0)]),
               milo((-3.0, 0.2, 3.2), 0, parent='hs', look=[dict(t=0, yaw=0, pitch=0)])]
    d = shot('vx01_dropped', TOWN, NIGHT, lights=FIELD, close=True, pitch_ok=True, cont={'break': True})
    T = d['T']
    d['props'] = [tray_house('hs', HOUSE['ours'])] + scale_set([(0, OURS), (0.1, OURS), (0.5, -60), (T + 1, -55)])
    d['camera'] = dict(keys=push(T, (104.0, 8.2, 13.0), (104.0, 6.6, 2.5), 46, d=1.0), handheld=0.04, shake=[dict(t=0.15, amp=0.1, dur=0.3)])

    d = shot('vx02_dropped2', TOWN, NIGHT, lights=FIELD + [HOOK_LIGHT], pitch_ok=True, hug=['kai', 'milo'])
    T = d['T']
    d['props'] = [keyed('hs', HOUSE['ours'], [(0, S0, (0, 0, 0)), (0.1, S0, (0, 0, 0)), (0.45, (SC[0], TRAY - 0.5, SC[2]), (0, 0, 0)), (T + 1, (SC[0], TRAY - 0.5, SC[2]), (0, 0, 0))])] + \
        scale_set([(0, -55), (0.1, -55), (0.5, 40), (T + 1, 45)], tray=[(0, 0, 0), (0.1, 0, 0), (0.45, -0.5, 0), (T + 1, -0.5, 0)])
    d['actors'] = copy.deepcopy(FULL_IN)
    d['camera'] = dict(keys=push(T, (104.0, 10.5, 24.0), (104.0, 13.5, -6.0), 52, d=1.0), handheld=0.05, shake=[dict(t=0.15, amp=0.2, dur=0.3)])
    d['dirs'] = {'kai': '0>gasp', 'milo': '0>gasp'}

    d = shot('vx03_slam', TOWN, NIGHT, lights=FIELD + [HOOK_LIGHT], pitch_ok=True, hug=['kai', 'milo'])
    T = d['T']
    ts = R(d, 'slammed', 27)
    Y2 = TRAY - 0.5
    d['props'] = [keyed('hs', HOUSE['ours'], [(0, (SC[0], Y2, SC[2]), (0, 0, 0)), (ts, (SC[0], Y2, SC[2]), (0, 0, 0)), (ts + 0.12, (SC[0], TRAY - 1.4, SC[2]), (0, 0, 0)),
                                             (T + 1, (SC[0], TRAY - 1.4, SC[2]), (0, 0, 0))])] + \
        scale_set([(0, 45), (ts, 60), (ts + 0.12, FULL + 4), (ts + 0.3, FULL - 2), (T + 1, FULL)], tray=[(0, -0.5, 0), (ts, -0.5, 0), (ts + 0.12, -1.4, 0), (T + 1, -1.4, 0)])
    d['actors'] = copy.deepcopy(FULL_IN)
    d['bursts'] = [gold(ts + 0.1, [SC[0], 4.0, 3.0], 40, 3.0, 0.22, 1.0), dust(ts + 0.1, [SC[0], 1.0, 4.0], 30, 6.0, 1.2, 1.0)]
    d['camera'] = dict(keys=push(T, (104.0, 6.5, 20.0), (104.0, 9.5, -2.0), 52, d=1.6), handheld=0.05, shake=[dict(t=ts + 0.1, amp=0.6, dur=0.6)])
    d['dirs'] = {'kai': '0>gasp, slammed>huge_shock', 'milo': '0>gasp, slammed>starry_eyes'}

    # ================= 28: the heaviest house in town; every other house empty (the cat on our doormat, on the empty lot)
    d = shot('vy01_ours', TOWN, NIGHT, lights=FIELD + [HOOK_LIGHT], pitch_ok=True, hug=['kai', 'milo'])
    T = d['T']
    Y3 = TRAY - 1.4
    d['props'] = [tray_house('hs', HOUSE['ours'], y=Y3)] + scale_set([(0, FULL)], tray=[(0, -1.4, 0)])
    d['actors'] = [kai(KAI_IN_LOCAL, 0, parent='hs', poses=[dict(t=0, pose='cheer')]), milo((-3.0, 0.2, 3.2), 0, parent='hs', poses=[dict(t=0, pose='cheer_one')])]
    d['bursts'] = fireworks(T, (SC[0], 44, -60), seed=14, n=3, span=(16, 6), big=1.6) + [gold(0.1, [SC[0] + 2.8, Y3 + 4.0, SC[2] + 5.0], 22, 1.6)]
    d['camera'] = dict(keys=push(T, (98.0, 13.0, 16.0), (104.0, 16.0, -5.0), 50, d=1.4), handheld=0.05)
    d['dirs'] = {'kai': '0>yell_happy', 'milo': '0>big_laugh'}

    d = shot('vy02_heaviest', TOWN, NIGHT, lights=FIELD, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = [tray_house('hs', HOUSE['ours'], y=Y3)] + scale_set(tremble(0, T + 1, FULL - 1, 1.0, 5), tray=[(0, -1.4, 0)])
    d['bursts'] = [gold(0.15, [SC[0] + 1.2, 4.0, 2.8], 22, 1.6, 0.16, 0.9)]
    d['camera'] = dict(keys=push(T, (104.6, 5.6, 13.6), (104.6, 4.8, 2.4), 44, d=1.2), handheld=0.04)

    d = shot('vy03_empty', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = [p for p in street(skip=('ours',), doors={'milo': -100}) if not p['id'].startswith('lk')] + \
        [P('mat', 'lightest/doormat', (-3.0, 0.03, 3.7)), CAT((-2.4, 0.11, 3.6), (0, 20, 0))]
    d['camera'] = dict(keys=push(T, (1.5, 4.6, 15.0), (-1.5, 2.2, 1.0), 50, d=1.2), handheld=0.04)

    # ================= 29: the giant blew; Mr. Fig's empty house sailed off into the fireworks; nobody was in it
    d = shot('vz01_blew', TOWN, NIGHT, lights=FIELD + [dict(pos=[104, 30, -14], color='#ffe2b8', intensity=40, dist=30)], pitch_ok=True,
             qc_ignore=['actor_in_geometry', 'foot_float', 'foot_sink'], cont={'break': True})
    T = d['T']
    d['props'] = [tray_house('hf', HOUSE['fig'])] + scale_set(tremble(0, T + 1, FIG_A - 30, 2.0, 5))
    d['actors'] = [giant(GZ, 0, look=[dict(t=0, yaw=0, pitch=18)])]
    d['actors'][0]['float'] = True
    tb = R(d, 'blew', 29)
    d['bursts'] = breath(tb, (104, 30, -20), (104, 19, -6), k=5, dt=0.08, n=28, size=2.4, spread=5.0)
    d['camera'] = dict(keys=push(T, (121.0, 17.0, 12.0), (106.6, 23.0, -18.0), 48, d=2.0), handheld=0.4)
    d['dirs'] = {'giant': '0>happy, blew>whisper'}

    d = shot('vz02_sailed', TOWN, NIGHT, lights=FIELD, pitch_ok=True)
    T = d['T']
    d['props'] = [keyed('hf', HOUSE['fig'], [(0, S0, (0, 0, 0)), (0.1, (SC[0], TRAY + 1.5, SC[2] + 1), (6, 0, 4)), (0.6, (SC[0] + 2, 24.0, SC[2] + 3), (20, 20, -10)),
                                             (T + 0.5, (SC[0] + 6, 40.0, SC[2] - 2), (40, 60, -30))])] + scale_set([(0, FIG_A - 30)] + swing(0.1, FIG_A - 30, REST, 0.35)[1:])
    d['bursts'] = breath(-0.2, (104, 28, -22), (104, 20, -6), k=4, dt=0.08, n=24, size=2.2) + fireworks(T, (SC[0], 52, -60), seed=15, n=2, span=(14, 6), big=1.6)
    d['camera'] = dict(keys=push(T, (104.0, 8.0, 26.0), (104.0, 22.0, -8.0), 54, d=1.0), handheld=0.06)

    d = shot('vz03_fireworks', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True)
    T = d['T']
    hp0, hp1 = (40.0, 34.0, -60.0), (62.0, 62.0, -90.0)
    d['props'] = [p for p in street(skip=('ours', 'fig'), doors={'milo': -100}) if not p['id'].startswith('lk')] + \
        [keyed('hf', HOUSE['fig'], [(0, hp0, (20, 40, -20)), (T, hp1, (50, 140, -60))])]
    d['bursts'] = fireworks(T, (52, 52, -84), seed=16, n=5, span=(18, 12), big=2.2, t0=-0.3)
    d['camera'] = dict(keys=push(T, (-6.0, 3.0, 24.0), (40.0, 40.0, -70.0), 54, d=2.0), handheld=0.05)

    d = shot('vz04_nobody', TOWN, NIGHT, lights=ST_NIGHT + [dict(pos=[90, 66, -10], color='#ffe0c0', intensity=40, dist=24)], close=True, pitch_ok=True)
    T = d['T']
    hp = (88.0, 58.0, -24.0)
    d['props'] = [keyed('hf', HOUSE['fig'], [(0, hp, (0, -12, 4)), (T, (hp[0] + 1.0, hp[1] + 1.6, hp[2]), (0, 8, -6))])]
    d['bursts'] = fireworks(T, (hp[0], hp[1] + 4, hp[2] - 30), seed=17, n=3, span=(10, 8), big=1.4)
    d['camera'] = dict(keys=push(T, (hp[0] + 2.0, hp[1] + 4.2, hp[2] + 13.0), (hp[0] + 2.4, hp[1] + 3.9, hp[2] + 4.0), 42, d=1.2), handheld=0.05)

    # ================= 30: the giant leaned down to our window and smiled; waited a hundred years for somebody to open their door
    GH = 42.7 * 0 + 4.75 * GS     # his head centre above his feet
    WIN_W = (SC[0] + 2.8, TRAY + 4.0, SC[2] + 4.6)  # our window, on the tray

    def giant_at(head):
        return (head[0], head[1] - GH, head[2])
    head1 = (SC[0] + 15.0, WIN_W[1] + 1.0, SC[2] + 12.5)
    ry = face_to(head1, WIN_W)
    d = shot('vA01_leaned', TOWN, NIGHT, lights=FIELD + [HOOK_LIGHT, dict(pos=[112, 22, 10], color='#ffe2b8', intensity=40, dist=24)], pitch_ok=True,
             qc_ignore=['actor_in_geometry', 'foot_float', 'foot_sink', 'face_back', 'walk_through'], cont={'break': True})   # his legs stand in the field below the frame
    T = d['T']
    h0 = (SC[0] + 26.0, WIN_W[1] + 16.0, SC[2] - 2.0)
    d['props'] = [tray_house('hs', HOUSE['ours'], y=Y3)] + scale_set([(0, FULL)], tray=[(0, -1.4, 0)])
    d['actors'] = [giant(giant_at(h0), ry, move=[dict(t=-1, pos=list(giant_at(h0)), rotY=ry), dict(t=0.1, pos=list(giant_at(h0)), rotY=ry),
                                                  dict(t=T, pos=list(giant_at(head1)), rotY=ry), dict(t=99, pos=list(giant_at(head1)), rotY=ry)],
                         look=[dict(t=0, yaw=0, pitch=10)]),
                   kai((KAI_IN_LOCAL[0], 0.2, KAI_IN_LOCAL[2]), 30, parent='hs', look=[dict(t=0, yaw=0, pitch=-20)])]
    d['actors'][0]['float'] = True
    d['camera'] = dict(keys=push(T, (83.0, 17.0, 13.0), (111.0, 20.4, 0.0), 48, d=2.2), handheld=0.35)
    d['dirs'] = {'giant': '0>smile_small', 'kai': '0>awe'}

    d = shot('vA02_smiled', TOWN, NIGHT, lights=FIELD + [HOOK_LIGHT, dict(pos=[112, 22, 10], color='#ffe2b8', intensity=40, dist=24)], pitch_ok=True,
             qc_ignore=['actor_in_geometry', 'foot_float', 'foot_sink'])
    T = d['T']
    d['props'] = [tray_house('hs', HOUSE['ours'], y=Y3)] + scale_set([(0, FULL)], tray=[(0, -1.4, 0)])
    d['actors'] = [giant(giant_at(head1), ry, look=[dict(t=0, yaw=0, pitch=10)]), kai((KAI_IN_LOCAL[0], 0.2, KAI_IN_LOCAL[2]), 30, parent='hs')]
    d['actors'][0]['float'] = True
    d['camera'] = dict(keys=push(T, (84.0, 20.0, 14.0), (114.0, 18.6, 2.0), 46, d=1.6), handheld=0.04)
    d['dirs'] = {'giant': '0>smile_small, smiled>happy', 'kai': '0>awe'}

    d = shot('vA03_waited', TOWN, NIGHT, lights=FIELD + [HOOK_LIGHT, dict(pos=[106, 18, 6], color='#ffe2b8', intensity=26, dist=12)], close=True,
             qc_ignore=['actor_in_geometry', 'foot_float', 'foot_sink'])
    T = d['T']
    d['props'] = [tray_house('hs', HOUSE['ours'], y=Y3)] + scale_set([(0, FULL)], tray=[(0, -1.4, 0)])
    d['actors'] = [kai((KAI_IN_LOCAL[0], 0.2, KAI_IN_LOCAL[2]), 30, parent='hs', look=[dict(t=0, yaw=0, pitch=-10)]),
                   giant(giant_at(head1), ry, look=[dict(t=0, yaw=0, pitch=10)])]
    d['actors'][1]['float'] = True
    d['camera'] = dict(keys=CU('kai', T, -10, dist=6.0, push_=0.8), handheld=0.04, focus='kai.Head')
    d['dirs'] = {'kai': '0>awe, hundred>sparkle_eyes', 'giant': '0>happy'}

    d = shot('vA04_door', TOWN, NIGHT, lights=FIELD + [HOOK_LIGHT, dict(pos=[100, 17, 2], color='#ffd8a0', intensity=26, dist=10)], pitch_ok=True,
             hug=['kai', 'milo', 'gran'])
    T = d['T']
    to = 0.2
    dr = keyed('d_ours', 'lightest/door_leaf', [(0, (SC[0] - 4.2, Y3 + 0.2, SC[2] + 4.55), (0, 0, 0)), (to, (SC[0] - 4.2, Y3 + 0.2, SC[2] + 4.55), (0, 0, 0)),
                                                (to + 0.3, (SC[0] - 4.2, Y3 + 0.2, SC[2] + 4.55), (0, -100, 0)), (T + 1, (SC[0] - 4.2, Y3 + 0.2, SC[2] + 4.55), (0, -100, 0))])
    d['props'] = [tray_house('hs', HOUSE['ours'], y=Y3), dr] + scale_set([(0, FULL)], tray=[(0, -1.4, 0)])
    d['actors'] = [kai((-3.0, 0.2, 3.4), 0, parent='hs', poses=[dict(t=0, pose='stand'), dict(t=0.5, pose='wave')]),
                   milo((2.8, 0.2, 2.6), -10, parent='hs', poses=[dict(t=0, pose='wave')]), gran((-0.6, 0.2, 0.6), 0, parent='hs')]
    d['bursts'] = fireworks(T, (SC[0], 46, -60), seed=18, n=3, span=(16, 6), big=1.6)
    d['camera'] = dict(keys=push(T, (99.5, 13.0, 18.0), (102.0, 16.0, -3.0), 50, d=1.4), handheld=0.05)
    d['dirs'] = {'kai': '0>happy', 'milo': '0>grin', 'gran': '0>smile_small'}

    # ================= 31: every New Year's Eve the whole town squeezes into one house (the fry, again); the loop shot
    d = shot('vB01_now', TOWN, NIGHT, lights=ST_NIGHT, pitch_ok=True, cont={'break': True})
    T = d['T']
    d['props'] = [p for p in street(doors={'ours': -100, 'winl': -100, 'winr': 280, 'milo': -100}) if not p['id'].startswith('lk')]
    q = []
    for i, (a0, yaw) in enumerate((((-9.6, 0, 14.4), 90), ((11.0, 0, 13.6), -90), ((9.4, 0, 18.4), -90))):
        a1 = (a0[0] + 3.4 * math.sin(math.radians(yaw)), 0, a0[2])
        q.append(extra(i, a0, yaw, pose='walk', face=['happy', 'grin', 'cheering'][i % 3], seed=41, move=walkto(a0, a1, 0.0, T + 0.4, yaw)))
    d['actors'] = q + [kai(DOOR_OURS, 5, poses=[dict(t=0, pose='wave')]), fry((1.6, 0.31, 11.6), 0)]
    d['bursts'] = fireworks(T, (0, 34, -40), seed=19, n=4, span=(22, 6), big=1.6)
    d['camera'] = dict(keys=push(T, (-0.8, 3.2, 23.6), (-0.7, 4.4, 5.0), 48, d=2.0), handheld=0.4)
    d['dirs'] = {'kai': '0>big_laugh'}

    d = shot('vB02_squeezes', TOWN, NIGHT, lights=ST_NIGHT + [dict(pos=[0, 4.2, 6], color='#ffd8a0', intensity=26, dist=12)], pitch_ok=True,
             hug=['kai', 'milo', 'gran'])
    T = d['T']
    d['props'] = [p for p in street(doors={'ours': -100, 'winl': -100, 'winr': 280, 'milo': -100}) if not p['id'].startswith('lk')] + [WAFFLES((-1.0, 0.03, 3.9), (0, 20, 0))]
    d['actors'] = [kai(IN_WIN, 0, look=[dict(t=0, yaw=0, pitch=0)]), gran((-3.0, 0.2, -0.2), 0), milo((0.0, 0.2, -1.2), 10),
                   extra(0, (-8.6, 0, 6.0), 120, pose='walk', face='squint_laugh', seed=51, move=walkto((-8.6, 0, 6.0), (-6.4, 0, 5.0), 0.0, T + 0.4, 120))]
    d['qc_ignore'] = ['prop_in_body']
    d['bursts'] = fireworks(T, (0, 30, -30), seed=20, n=3, span=(14, 5), big=1.4)
    d['camera'] = dict(keys=push(T, (2.0, 4.0, 13.4), (0.8, 4.2, 0.5), 48, d=1.6), handheld=0.35)
    d['dirs'] = {'kai': '0>happy', 'milo': '0>big_laugh', 'gran': '0>smile_small'}

    # the loop: the hands bring our house in again; the camera lands on the hook's first frame
    d = shot('vB03_loop', TOWN, NIGHT, lights=FIELD + [HOOK_LIGHT], pitch_ok=True)
    T = d['T']
    dur = d['dur']
    d['props'] = carry('hs', HOUSE['ours'], HALF['ours'], [(0.0, (SC[0], 26.0, SC[2])), (dur, (SC[0], HOOK_Y0, SC[2])), (T + 2, (SC[0], HOOK_Y0 - 1.0, SC[2]))]) + \
        scale_set([(0, REST)])
    d['actors'] = [kai_in(face_up=-12)]
    d['bursts'] = fireworks(T, (SC[0], 46, -70), seed=1, n=3, span=(14, 6), big=1.4, t0=-0.2)
    h0 = cam(0, HOOK_EYE, HOOK_TGT, 50)
    d['camera'] = dict(keys=[cam(0, (HOOK_EYE[0] - 6.0, HOOK_EYE[1] + 3.0, HOOK_EYE[2] + 10.0), (HOOK_TGT[0], HOOK_TGT[1] + 4.0, HOOK_TGT[2]), 50),
                             dict(h0, t=round(dur, 3), ease='inOutSine'), dict(h0, t=round(T, 3))], handheld=0.05)
    d['dirs'] = {'kai': '0>sweat_nervous'}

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
    if d['name'] not in CAM_LOCKED:   # owner, Dec 23: the camera is alive (slight handheld) in every shot but the hook + its loop twin
        s['camera']['handheld'] = max(HAND_MIN, s['camera'].get('handheld', 0))
    if d.get('cont'):
        s['cont'] = d['cont']
    hug = d.get('hug') or []
    if hug:
        ids = [a['id'] for a in s.get('actors', [])]
        s['qc'] = dict(hug=[[x, y] for i, x in enumerate(hug) for y in hug[i + 1:] if x in ids and y in ids])
    if any(p['id'] == 'td' for p in s.get('props', [])) and any(a.get('parent') for a in s.get('actors', [])):
        d.setdefault('qc_ignore', []).append('prop_not_held')   # a giant in the tiny door: the door is beside his hands, not held
    if any(p['asset'] in HOUSE.values() or p['asset'] == 'lightest/old_house' for p in s.get('props', [])):
        d.setdefault('qc_ignore', []).append('prop_not_held')   # a whole house next to a kid in its window: a building, never held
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


KEYWORDS = {'GIANT': '#ffcd40', 'LIGHTEST': '#ff5a5a', 'HEAVY': '#7affc8', 'HEAVY,': '#7affc8', 'HEAVIEST': '#7affc8', 'BLOWN': '#8fd8ff',
            'BLOWS': '#8fd8ff', 'BLEW,': '#8fd8ff', 'SCALE,': '#ffcd40', 'SCALE.': '#ffcd40', 'SCALE': '#ffcd40', 'BREAD.': '#ff9a3a', 'BREAD': '#ff9a3a',
            'PIANO': '#c8b8ff', 'CHIMNEY.': '#ff9a3a', 'LOCKS': '#ff6a5a', 'LOCKED.': '#ff6a5a', 'WAFFLES': '#ffcd40', 'GRANDMA': '#ff9ad0',
            'MILO': '#8fd8ff', "MILO'S": '#8fd8ff', 'ROCKS.': '#ff9a3a', 'SOUP.': '#ff9a3a', 'BOOM.': '#ff6a5a', 'CLUNK.': '#ffcd40', 'CLONK.': '#ffcd40',
            'EVERYBODY!': '#7affc8', 'OPEN': '#7affc8', 'OPEN.': '#7affc8', 'INSIDE': '#ff9ad0', 'INSIDE.': '#ff9ad0', 'FIREWORKS.': '#ffcd40',
            'MIDNIGHT,': '#c8b8ff', 'EMPTY.': '#ff6a5a', 'SMILED,': '#ffcd40', 'DOOR': '#7affc8', 'DOOR.': '#7affc8'}


def write_edit(rows, sets):
    fr = lambda t: round(round(t * FPS) / FPS, 4)  # noqa: E731
    shots = []
    for i, (name, t0, t1, *_) in enumerate(rows):
        s = dict(file=f'{name}.mp4', dur=round(fr(t1) - fr(t0), 4))
        if i and sets[i] != sets[i - 1]:
            s['in'], s['frames'] = 'dissolve', 6     # location / time change: a short cross-fade (owner: smooth transitions)
        else:
            s['in'] = 'cut'
        shots.append(s)
    sfx = [dict(kind='ting', t=ws_('giant', 0), vol=0.4), dict(kind='chime', t=ws_('lightest', 0, dt=0.05), vol=0.4),
           dict(kind='click', t=ws_('scale', 1), vol=0.4), dict(kind='ting', t=ws_('lightest', 1), vol=0.4),
           dict(kind='click', t=ws_('heavy', 2), vol=0.4),
           dict(kind='ting', t=ws_('wall', 3), vol=0.35),
           dict(kind='ting', t=ws_('piano', 4), vol=0.35), dict(kind='click', t=ws_('sits', 4), vol=0.45),
           dict(kind='click', t=ws_('sank', 5), vol=0.5),
           *[dict(kind='click', t=round(ws_('locks', 6) + 0.3 * k + 0.05, 3), vol=0.45) for k in range(3)],
           dict(kind='ting', t=ws_('waffles', 7), vol=0.35),
           dict(kind='chime', t=ws_('inside', 8), vol=0.35),
           dict(kind='click', t=ws_('rocks', 11), vol=0.4), dict(kind='click', t=ws_('hard', 11), vol=0.45),
           dict(kind='ting', t=ws_('got', 12), vol=0.35),
           dict(kind='chime', t=ws_('ten', 13), vol=0.4),
           *[dict(kind='click', t=ws_('boom', 14, k), vol=0.8) for k in range(3)],
           dict(kind='click', t=ws_('clunk', 16), vol=0.75), dict(kind='click', t=ws_('clonk', 16), vol=0.75),
           dict(kind='click', t=ws_('bent', 16), vol=0.8),
           dict(kind='click', t=ws_('scale', 19), vol=0.5),
           dict(kind='chime', t=ws_('lightest', 20), vol=0.5),
           dict(kind='click', t=ws_('threw', 22, dt=0.1), vol=0.6),
           dict(kind='click', t=ws_('opened', 24), vol=0.5),
           dict(kind='ting', t=ws_('heartbeat', 25), vol=0.35),
           dict(kind='click', t=ws_('dropped', 27), vol=0.5), dict(kind='click', t=ws_('dropped', 27, 1), vol=0.6),
           dict(kind='click', t=ws_('slammed', 27, dt=0.08), vol=0.85), dict(kind='chime', t=ws_('heaviest', 28), vol=0.55),
           dict(kind='chime', t=ws_('fireworks', 29), vol=0.45),
           dict(kind='ting', t=ws_('smiled', 30), vol=0.45),
           dict(kind='chime', t=ws_('house', 31), vol=0.45)]
    lab = lambda t0, t1, txt, col='#ffffff', size=92: dict(t0=round(t0, 2), t1=round(t1, 2), y=0.16, lines=[dict(text=txt, size=size, color=col)])  # noqa: E731
    cards = [lab(0.0, 0.86, 'LIGHTEST?', '#ff5a5a', 110),   # the hook frame card
             lab(ws_('ten', 13, dt=-0.05), ws_('shook', 13, dt=0.2), '11:50 PM'),
             lab(ws_('lightest', 20, dt=-0.05), ws_('giant', 21, dt=0.1), 'LIGHTEST', '#ff5a5a', 110),
             lab(ws_('heaviest', 28, dt=-0.05), ws_('and', 28, dt=-0.1), 'HEAVIEST', '#7affc8', 110),
             lab(ws_('like', 30, dt=-0.05), ws_('now', 31, dt=-0.12), '\U0001F6AA or \U0001F512?', '#ffffff', 110)]   # owner: the either/or beat
    E = dict(name='lightest', fps=FPS, size=[1080, 1920], lines=[L['text'] for _, L in sorted(LINES.items())],
             voice=dict(segments=[[0.0, END]]), shots=shots, tail=TAIL, sfx=sfx,
             music=dict(volume=0.16, start=0), captions=dict(y=0.6, size=104, colors=KEYWORDS), cards=cards)
    json.dump(E, open(f'{RENDER}/shots/edit_lightest.json', 'w'), indent=1)
    print('edit: total', round(sum(s['dur'] for s in shots) + TAIL, 3), 's,', len(shots), 'shots,', len(sfx), 'sfx,',
          sum(1 for s in shots if s['in'] == 'dissolve'), 'dissolves')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith('.json'):
            os.remove(os.path.join(OUT, f))
    rows, sets, tot, NCH = [], [], 0, 0
    for d in build():
        s, nch = finish(d)
        NCH += nch
        json.dump(s, open(f"{OUT}/{s['name']}.json", 'w'), indent=1)
        tot += d['dur']
        rows.append((s['name'], d['t0'], d['t1'], d['dur'], d['set'] or '-', d['light'], 'CU' if d['close'] else ''))
        sets.append((d['set'], d['light']))
    for r in rows:
        print(f'{r[0]:18s} {r[1]:7.2f}-{r[2]:7.2f} {r[3]:5.2f}s {r[4]:16s} {r[5]:11s} {r[6]}')
        if r[3] < 0.5 or r[3] > 2.6:
            print('   ! shot length', r[3])
    assert all(abs(a[2] - b[1]) < 1e-6 for a, b in zip(rows, rows[1:])), 'gap/overlap between shots'
    print('shots', len(rows), 'span', round(tot, 2), 'frames', sum(round((r[3] + HANDLE) * FPS) for r in rows) + round(TAIL * FPS), 'lead face changes', NCH)
    print('mouth moves in', len(set(n for n, _ in TALKED)), 'shots:', sorted(set(TALKED)))
    if '--no-edit' not in sys.argv:
        write_edit(rows, sets)
