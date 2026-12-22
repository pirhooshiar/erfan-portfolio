"""Short King (In This Town, Eleven Makes You a GIANT): shot generator -> roblox-shorts/render/shots/king/*.json + shots/edit_king.json.

Regenerate (from roblox-shorts/render): python3 shots/king_src/make_king.py && python3 continuity.py shots/king --write
(then python3 qc_check.py shots/king). kw.json here = words_v5 aligned to the v4 script lines.

Built like Biscuit Got Big (scratchpad/biscuit/gen_shots.py: same faces / feet / camera / edit code). Approved inputs:
studio/scripts/2026-12-22/short_king_v4.txt, narration_v5.mp3 (132.3 s, the real HUSS HUSS HUSS after both "I locked
in."), words_v5 aligned to the script lines (kw.json). Cast v2: the hero is Leo (never named), Ava = cast/v2/nova
re-dressed (honey-gold tips, the girl he likes), Mia, Theo, Kai, Rex, Zack. Everybody eleven and up is a giant (scale
1.5-1.7); Leo and Theo are kid size until midnight.
Owner rules: a hook frame (0-0.94 s: tiny Leo at belt height, ringed by giants looking down, low angle, push-in) and the
last shot ends on the same framing so the loop cut is seamless; mouths move only on 6 shots; a body width of air
between characters (scale aware); a spectacle every 15-20 s (roof burst, bell bonks, brick rain, gold wave, crown glow);
smooth: cut on action, screen direction kept, a 6-frame dissolve at every location change (edit.py "in": "dissolve").
Shot names start with 'k' + a letter (ka01..): no clash with the old k01..k08 names.
Usage: python3 gen_shots.py   (writes shots + edit, prints the shot table)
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
OUT = f'{RENDER}/shots/king'
W = json.load(open(f'{HERE}/kw.json'))
WORDS = [w for w in W['words'] if w.get('type', 'word') == 'word']
LINES = {l['line']: l for l in W['lines']}
IDX = {**json.load(open(f'{RENDER}/assets/cast/index.json')), **json.load(open(f'{RENDER}/assets/cast/v2/index.json'))}
BODIES = [f'cast/crowd_{i:02d}' for i in range(1, 13) if i not in (1, 11)]  # no headphones (owner)
FPS = 30
HANDLE = 0.3
END = 132.284
TAIL = 0.0           # the last line runs straight back into "In this town" (loop)
G = 1.6              # giant scale (eleven and up)
GA = 1.5             # Ava / Mia
KID_H = 4.4

SQ, ST, RM, TW = 'king/square', 'king/street', 'ggd/room', 'king/tower_in'
BELL = (0.0, 9.5, -22.0)
TINY = (-6.25, 0.0, -17.95)
BIGD = (6.25, 0.0, -17.9)
MB = (12.0, 0.0, 2.0)          # the monkey bars on the square (rungs y 6.25)
DK = 0.6                       # porch deck
JAMB = (1.95, DK, -4.62)       # the door frame the chalk marks are on (street)
CR = (30.0, 0.0, 0.2)          # Kai in his cottage (roof burst)
HOOP = (-16.0, 0.0, 1.0)
CRANK = (34.6, 2.9, -7.2)
WORK = (34.6, 0.0, -2.9)       # Leo at the crank (faces -z)
SLOT = (30.45, 3.3, 4.8)       # the empty crown slot
GEAR = (40.0, 7.6, -8.0)
HOOK_LEO = (0.0, 0.0, 4.0)     # Leo in the hook frame and in the last shot (the loop match)

CROWN_HEAD = dict(asset='king/crown', on='Head', offset=[0, 1.0, 0.05], rot=[-8, 0, 0], size=0.8)
MILK_HELD = dict(asset='king/milk', on='RightArm', offset=[0, -1.85, 0.25], rot=[0, 0, 0], size=1.0)
JUICE_HELD = dict(asset='king/juice', on='RightArm', offset=[0, -1.95, 0.0], rot=[0, 0, 0], size=1.0)
BRICK_HEAD = dict(asset='king/brick', on='Head', offset=[0.1, 1.45, 0.0], rot=[0, 18, 6], size=1.0)
BUMP_HEAD = dict(asset='king/bump', on='Head', offset=[0.25, 1.25, 0.2], rot=[0, 0, 0], size=1.0)
LONG_L = dict(asset='king/long_arm', on='LeftArm', offset=[0, -0.85, 0], rot=[0, 0, 0], size=1.8)
LONG_R = dict(asset='king/long_arm', on='RightArm', offset=[0, -0.85, 0], rot=[0, 0, 0], size=1.8)


def wt(word, line, k=0):
    word = re.sub(r'[^a-z0-9]', '', word.lower())
    ws = [w for w in WORDS if w['line'] == line and re.sub(r'[^a-z0-9]', '', w['text'].lower()) == word]
    return ws[k]['start']


def c(word, line, k=0, dt=-0.08):
    return round(wt(word, line, k) + dt, 3)


CUTS = [
    # 0: the hook frame; the rule (Kai wakes up a giant); I woke up four foot two
    ('ka01_hook', 0.0), ('ka02_bed', c('eleventh', 0)), ('ka03_giant', c('wake', 0)), ('ka04_me', c('i', 0)),
    # 1: Short King; Ava; only guys over six feet; so I locked in (+ HUSS x3 push-ups)
    ('kb01_shortking', c('now', 1)), ('kb02_ava', c('ava', 1)), ('kb03_six', c('only', 1)),
    ('kb04_could', c('so', 1)), ('kb05_locked', c('i', 1, 3)), ('kb06_huss', c('in', 1, 0, 0.12)),
    # 2: Day 1, monkey bars, long arms
    ('kc01_day1', c('day', 2)), ('kc02_hours', c('hanging', 2)), ('kc03_longer', c('my', 2)), ('kc04_justarms', c('just', 2)),
    # 3: Day 2, nine milks, zero inches, every bathroom
    ('kd01_day2', c('day', 3)), ('kd02_milks', c('nine', 3)), ('kd03_zero', c('grew', 3)), ('kd04_bathroom', c('learned', 3)),
    # 4: Day 3, slept standing, woke on the floor, bump
    ('ke01_day3', c('day', 4)), ('ke02_floor', c('woke', 4)), ('ke03_bump', c('with', 4)),
    # 5: tiptoe photos, fall over, Ava -1000 aura
    ('kf01_tiptoe', c('in', 5)), ('kf02_fall', c('in', 5, 1)), ('kf03_ava', c('ava', 5)), ('kf04_aura', c('minus', 5)),
    # 6: Mom's chalk marks going down
    ('kg01_mom', c('mom', 6)), ('kg02_mark', c('every', 6)), ('kg03_down', c('the', 6, 1)),
    # 7: Kai hit six foot seven (roof burst); don't say it; the hands
    ('kh01_kai', c('meanwhile', 7)), ('kh02_dontsay', c('dont', 7)), ('kh03_hands', c('he', 7)),
    # 8: the growth bell over the school gate; Rex bonks it; DONG
    ('ki01_bell', c('the', 8)), ('ki02_rex', c('rex', 8)), ('ki03_dong', c('to', 8)),
    # 9: the tiny door; the sign; only a short kid
    ('kj01_tiny', c('under', 9)), ('kj02_sign', c('the', 9, 1)), ('kj03_reach', c('only', 9)),
    # 10-12: Theo, eye level, turns eleven tonight; "fine by me"; the dunk
    ('kk01_theo', c('theos', 10)), ('kk02_eye', c('the', 10)), ('kk03_tonight', c('he', 10)),
    ('kk04_said', c('he', 11)), ('kk05_fine', c('fine', 11)), ('kk06_dunk', c('hes', 12)), ('kk07_notfine', c('not', 12)),
    # 13: bench-pressed a juice box
    ('kl01_workout', c('last', 13)), ('kl02_juice', c('i', 13)), ('kl03_spotted', c('theo', 13)),
    # 14-15: 11:50, the whole town; Rex under the bell one last time, DONG
    ('km01_clock', c('eleven', 14)), ('km02_town', c('the', 14)), ('kn01_rex', c('rex', 15)), ('kn02_dong', c('one', 15)),
    # 16-17: the crack, bricks rain, the bell jams; nobody grows
    ('ko01_crack', c('the', 16)), ('ko02_bricks', c('bricks', 16)), ('ko03_jammed', c('the', 16, 1)),
    ('kp01_noring', c('no', 17)), ('kp02_nobody', c('nobody', 17)), ('kp03_theo', c('not', 17)), ('kp04_ever', c('not', 17, 1)),
    # 18-20: Kai with a brick on his head; "good"; Theo's face
    ('kq01_cooked', c('were', 18)), ('kq02_brick', c('with', 18)), ('kr01_good', c('for', 19)), ('kr02_mysize', c('now', 19)),
    ('kr03_face', c('then', 20)),
    # 21-23: the big door buried; the tiny door; Rex stuck; Zack, Kai, Mia backwards
    ('ks01_buried', c('the', 21)), ('ks02_tinydoor', c('only', 21)),
    ('kt01_rexfirst', c('rex', 22)), ('kt02_stuck', c('stuck', 22)), ('kt03_kicking', c('legs', 22)),
    ('ku01_zack', c('zack', 23)), ('ku02_kai', c('kai', 23)), ('ku03_mia', c('mia', 23)), ('ku04_worse', c('somehow', 23)),
    # 24: the whole town turned around and looked down at me (the hook, answered)
    ('kv01_turned', c('then', 24)), ('kv02_lookdown', c('and', 24)),
    # 25-26: the top: the gear, the crank; the crown wall; one empty spot
    ('kw01_top', c('at', 25)), ('kw02_crank', c('and', 25)), ('kw03_height', c('exactly', 25)),
    ('kx01_crowns', c('on', 26)), ('kx02_sign', c('a', 26)), ('kx03_hundred', c('one', 26)), ('kx04_empty', c('one', 26, 1)),
    # 27-28: 11:59, the crank won't move; monkey bars made him strong
    ('ky01_1159', c('eleven', 27)), ('ky02_grab', c('i', 27)), ('ky03_wontmove', c('it', 27)),
    ('kz01_bars', c('but', 28)), ('kz02_tall', c('doesnt', 28)), ('kz03_strong', c('it', 28)),
    # 29: I locked in (HUSS x3), it turned, the bell swung straight, midnight, DONG
    ('kA01_locked', c('i', 29)), ('kA02_turned', c('it', 29)), ('kA03_swung', c('the', 29)), ('kA04_dong', c('midnight', 29)),
    # 30: gold sparkles roll over town; Theo stretches 5 ft, 6 ft, 6'3"
    ('kB01_wave', c('gold', 30)), ('kB02_stretch', c('theo', 30)), ('kB03_five', c('five', 30)), ('kB04_six', c('six', 30)),
    ('kB05_63', c('six', 30, 1)),
    # 31: the empty spot lit up, Short King, a crown floated onto my head
    ('kC01_lit', c('the', 31)), ('kC02_name', c('short', 31)), ('kC03_crown', c('a', 31)),
    # 32: Theo the tallest; knelt down; still eye level
    ('kD01_tallest', c('theo', 32)), ('kD02_knelt', c('first', 32)), ('kD03_eye', c('still', 32)),
    # 33: Rex, still stuck, saw my crown, "Short King", bowed, kind of
    ('kE01_rex', c('rex', 33)), ('kE02_shortking', c('saw', 33)), ('kE03_bowed', c('and', 33)),
    # 34: Ava walked over, looked at the crown, "kind of cool", +1000 aura
    ('kF01_ava', c('then', 34)), ('kF02_crown', c('looked', 34)), ('kF03_okay', c('okay', 34)), ('kF04_plus', c('plus', 34)),
    # 35: Mom checked the doorframe; the chalk mark went up; it was the crown
    ('kG01_mom', c('that', 35)), ('kG02_up', c('the', 35, 1)), ('kG03_crown', c('it', 35)),
    # 36-37: somebody has to stay short; new kids ask about the crown; "I just tell them" (-> the hook frame)
    ('kH01_stay', c('because', 36)), ('kH02_grows', c('or', 36)), ('kI01_newkids', c('so', 37)), ('kI02_tell', c('i', 37)),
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



def extra(i, pos, rotY=0, pose='stand', face='happy', seed=0, kid_=False, **kw):
    a = dict(id=kw.pop('id', f'x{seed}_{i}'), asset=BODIES[(i * 7 + seed) % len(BODIES)], pos=list(pos), rotY=rotY,
             poses=[dict(t=0, pose=pose)], faces=[dict(t=0, face=face)], blink=True, idle=1.0, phase=((i * 0.37 + seed * 0.11) % 1))
    if kid_:
        a['scale'] = 0.84
    a.update(kw)
    return a


def crowd(seed, n, area, face, poses, faces, avoid=(), pitch=-4, giants=True, **kw):
    """Townsfolk. giants=True: everybody eleven and up (scale 1.45-1.7, spaced for it); False: the little new kids."""
    cr = dict(seed=seed, n=n, area=list(area), face=list(face), poses=list(poses), faces=list(faces), pitch=pitch, bodies=BODIES,
              spacing=6.6 if giants else 3.4, avoid=[list(a) for a in avoid], scale=[1.45, 1.7] if giants else [0.72, 0.8])
    cr.update(kw)
    return cr


# ------------------------------------------------------------------ camera
def cam(t, eye, tgt, fov=42, **kw):
    k = dict(t=round(t, 3), pos=[round(v, 2) for v in eye], target=[round(v, 2) for v in tgt], fov=fov, roll=0)
    k.update(kw)
    return k


def push(T, eye, tgt, fov=42, d=1.0, side=0.0, rise=0.0, ease='inOutSine'):
    """Smooth push-in along the view line by d studs (+ optional sideways drift / rise)."""
    v = [tgt[i] - eye[i] for i in range(3)]
    L = math.sqrt(sum(x * x for x in v)) or 1
    u = [x / L for x in v]
    sx, sz = -u[2], u[0]
    e2 = [eye[0] + u[0] * d + sx * side, eye[1] + u[1] * d + rise, eye[2] + u[2] * d + sz * side]
    t2 = [tgt[0] + sx * side, tgt[1] + rise, tgt[2] + sz * side]
    return [cam(0, eye, tgt, fov), cam(T, e2, t2, fov, ease=ease)]


def on(who, T, yaw, dist=5.6, fov=40, dy=-0.6, push_=0.6, yaw2=None, pitch=None, ox=0.0):
    """Framed on an actor's head (follows them): camera at world yaw `yaw`, eye level (head height), target dy below the
    head (dy -0.6 puts a close-up's eyes on the upper third). push_: studs the camera pushes in over the shot."""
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


def two(T, a, b, yaw, dist=16.0, h=KID_H - 1.0, fov=50, push_=1.0, side=0.0, ey=None):
    """Two-shot at eye level on the midpoint of two (x, y, z) positions (y = their floor). Wider than the Gold Door's
    (fov 50, dist 16): the owner wants a body width of air between the two, and the frame is portrait."""
    mx, my, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2
    tgt = [mx, my + h, mz]
    eye = [mx + dist * math.sin(math.radians(yaw)), my + (ey if ey is not None else h + 0.9), mz + dist * math.cos(math.radians(yaw))]
    return push(T, eye, tgt, fov, d=push_, side=side)


def face_to(a, b, off=0.0):
    """rotY that makes a character at a (x, y, z) face b (x, y, z)."""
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


# ------------------------------------------------------------------ set dressing helpers
def sparkle(t, pos, color='#ffffff', n=16, size=0.14, spread=0.8, life=0.8):
    return dict(t=round(t, 3), pos=[round(v, 3) for v in pos], color=color, n=n, size=size, spread=spread, life=life)


def P(id_, asset, pos, rot=(0, 0, 0), size=None, **kw):
    d = dict(id=id_, asset=asset, pos=[round(v, 3) for v in pos], rot=list(rot))
    if size:
        d['size'] = size
    d.update(kw)
    return d


def keyed(id_, asset, keys, size=None, **kw):
    """A prop moved through keys [(t, pos, rot)] (rot may be None = keep)."""
    ks = []
    for t, pos, rot in keys:
        k = dict(t=round(t, 3), pos=[round(v, 3) for v in pos])
        k['rot'] = list(rot if rot is not None else (ks[-1]['rot'] if ks else [0, 0, 0]))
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






# ------------------------------------------------------------------ cast
AVA_WEAR = copy.deepcopy(IDX['nova']['wear'])
AVA_WEAR.update(hair='#3a2216', hairTip='#ffb63a')
AVA_WEAR['top'] = dict(AVA_WEAR['top'], color='#fff4e0', trim='#f0e2c8')
AVA_WEAR['face'] = dict(AVA_WEAR['face'], iris='#2f8f6a', lashes=True)
AVA_WEAR['shoes'] = dict(AVA_WEAR['shoes'], color='#ffffff', sole='#f2f2f2', toe='#ffffff', stripe='#ffb63a', lace='#ffb63a')
SCALE = {'leo': 1.0, 'theo': 1.0, 'kai': G, 'rex': G, 'zack': G, 'ava': GA, 'mia': GA, 'mom': 1.5}


def leo(pos, rotY=0, crown=False, **kw):
    a = actor('leo', pos, rotY, **kw)
    if crown:
        a['props'] = a.get('props', []) + [dict(CROWN_HEAD)]
    return a


def kid(cid, pos, rotY=0, s=None, **kw):
    """theo / kai / rex / zack / mia / mom at their story scale (giants 1.6, Ava + Mia 1.5)."""
    a = actor(cid, pos, rotY, **kw)
    sc = SCALE.get(cid, 1.0) if s is None else s
    if sc != 1.0:
        a['scale'] = sc
    return a


def ava(pos, rotY=0, s=GA, **kw):
    a = actor('nova', pos, rotY, id='ava', **kw)
    a['wear'] = copy.deepcopy(AVA_WEAR)
    a['scale'] = s
    return a


def pivot(id_, keys):
    """An invisible prop an actor is parented to (lying, prone, leaning, falling over): keys [(t, pos, rot)]."""
    return keyed(id_, 'king/brick', keys, size=0.001)


def bell(keys=None, rot=(0, 0, 0)):
    """The town bell (honey/bell 1.4, hangs from BELL). keys [(t, rot)] swing it (rot x: toward -z, z: sideways)."""
    if not keys:
        return P('bell', 'honey/bell', BELL, rot, size=1.4)
    return keyed('bell', 'honey/bell', [(t, BELL, r) for t, r in keys], size=1.4)


def bell_pt(lp, rz=0.0, rx=0.0):
    """World point of a bell-local point lp (relative to the hanging point) for the bell rotated rx (about x), rz (about z)."""
    x, y, z = lp
    a = math.radians(rx)
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    b = math.radians(rz)
    x, y = x * math.cos(b) - y * math.sin(b), x * math.sin(b) + y * math.cos(b)
    return (BELL[0] + x, BELL[1] + y, BELL[2] + z)


def bonk(t, amp=20.0, axis=0):
    """Bell keys for a hit at t: swings and settles (rot on axis 0 = x, 2 = z)."""
    def r(v):
        q = [0.0, 0.0, 0.0]
        q[axis] = v
        return tuple(q)
    ks = [(0.0, r(0)), (max(0.01, t), r(0))]
    for dt, v in ((0.16, amp), (0.55, -0.6 * amp), (0.95, 0.35 * amp), (1.35, -0.18 * amp), (1.8, 0.0)):
        ks.append((t + dt, r(v)))
    return ks


def clock(mins):
    """The gate tower clock hands at 11:mins (rot z: + is counter-clockwise from 12)."""
    m = (60 - mins) * 6.0 % 360
    hr = (60 - mins) * 0.5
    return [P('cmin', 'king/clock_min', (0, 19.0, -18.25), (0, 0, m)), P('chr', 'king/clock_hr', (0, 19.0, -18.2), (0, 0, hr))]


def gold(t, pos, n=26, spread=1.6, size=0.18, life=1.0):
    return sparkle(t, pos, '#ffd34d', n, size, spread, life)


def dust(t, pos, n=22, spread=2.2, size=0.45, life=1.1):
    return sparkle(t, pos, '#cdbfa8', n, size, spread, life)


# ------------------------------------------------------------------ lights (one rig per place; continuity.py locks them)
ROOM_DAY = [dict(pos=[-4.0, 7.5, -6.0], color='#fff0c8', intensity=24, dist=20)]
ROOM_NIGHT = [dict(pos=[7.0, 3.6, -6.5], color='#ffb040', intensity=22, dist=14), dict(pos=[-4.0, 8.0, -7.0], color='#7a9aff', intensity=18, dist=20)]
SQ_NIGHT = [dict(pos=[-14, 8.4, -2], color='#ffc070', intensity=40, dist=24), dict(pos=[14, 8.4, -2], color='#ffc070', intensity=40, dist=24),
            dict(pos=[0, 6, 6], color='#5ad8e8', intensity=18, dist=26), dict(pos=[0, 8.6, -16.5], color='#ffd080', intensity=30, dist=18)]
ST_NIGHT = [dict(pos=[0, 9.5, 1], color='#ffd8a0', intensity=26, dist=14), dict(pos=[0, 6, 10], color='#6a8aff', intensity=16, dist=24)]
TW_A = [dict(pos=[0, 7.5, 0], color='#ffb860', intensity=30, dist=18)]
TW_B = [dict(pos=[40, 10, 0], color='#ffc070', intensity=40, dist=26), dict(pos=[32, 6, 0], color='#ffd34d', intensity=22, dist=12)]

FLASH = lambda t, pos: dict(pos=list(pos), color='#ffffff', intensity=60, dist=30, keys=[dict(t=0, v=0), dict(t=max(0.01, t - 0.03), v=0),   # noqa: E731
                                                                                         dict(t=t, v=1), dict(t=t + 0.18, v=0)])


def hook_ring(lp, crown=False, giants=True, kids=False, look_up=25):
    """The hook framing: Leo at lp, giants round him (two in front at the frame edges = the wall of bodies)."""
    acts = [leo(lp, 0, crown=crown, look=[dict(t=0, yaw=0, pitch=look_up)])]
    if giants:
        for cid, off in (('rex', (0, -5.5)), ('ava', (-3.2, -3.2)), ('mia', (3.2, -3.2)), ('kai', (-3.4, 4.6)), ('zack', (3.4, 4.6))):
            p = (lp[0] + off[0], 0, lp[2] + off[1])
            a = ava(p, face_to(p, lp)) if cid == 'ava' else kid(cid, p, face_to(p, lp))
            a['look'] = [dict(t=0, yaw=0, pitch=-40)]
            acts.append(a)
    return acts


HOOK_CAM = lambda T, lp, d=2.2: push(T, (lp[0], 1.4, lp[2] + 19.0), (lp[0], 7.2, lp[2] + 1.0), 52, d=d)   # noqa: E731


def build():
    SHOTS.clear()
    lp = (0.0, 0.0, 2.0)

    # ================= 0: HOOK FRAME: tiny Leo at belt height in a ring of giants looking down (low angle, slow push)
    d = shot('ka01_hook', SQ, 'sunny_day', pitch_ok=True, hug=['leo', 'kai', 'zack', 'ava', 'mia', 'rex'])
    d['actors'] = hook_ring(lp)
    d['props'] = [bell()]
    d['camera'] = dict(keys=HOOK_CAM(d['T'], lp), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>sweat_nervous', 'kai': '0>squint_laugh', 'zack': '0>smug_grin', 'rex': '0>smirk_cool', 'ava': '0>skeptical', 'mia': '0>side_eye'}

    # the rule: Kai asleep at kid size; wakes up a giant (gold burst)
    d = shot('ka02_bed', RM, 'sunny_day', lights=ROOM_DAY, pitch_ok=True)
    d['props'] = [pivot('pv', [(0, (6.0, 3.0, -2.6), (-90, 0, 0)), (d['T'], (6.0, 3.0, -2.6), (-90, 0, 0))])]
    d['actors'] = [kid('kai', (0, 0, 0), 0, s=1.0, parent='pv', poses=[dict(t=0, pose='stand')])]
    d['bursts'] = [gold(0.35, [6.0, 3.8, -5.0], 30, 2.2, 0.16, 1.2)]
    d['camera'] = dict(keys=push(d['T'], (4.5, 7.2, 1.8), (6.0, 3.4, -6.0), 46, d=0.9), handheld=0.08)
    d['dirs'] = {'kai': '0>sleepy'}

    d = shot('ka03_giant', RM, 'sunny_day', lights=ROOM_DAY, pitch_ok=True)
    d['actors'] = [kid('kai', (-1.0, 0, -2.0), 10, s=1.7, poses=[dict(t=0, pose='stand'), dict(t=0.35, pose='power_up')], look=[dict(t=0, yaw=0, pitch=-15)])]
    d['bursts'] = [gold(0.05, [-1.0, 5.0, -1.5], 40, 3.2, 0.2, 1.3), gold(0.5, [-1.0, 8.5, -1.5], 22, 2.0, 0.14, 1.0)]
    d['camera'] = dict(keys=push(d['T'], (-0.5, 2.2, 12.5), (-1.0, 6.0, -2.0), 52, d=1.4), handheld=0.12, shake=[dict(t=0.05, amp=0.35, dur=0.5)])
    d['dirs'] = {'kai': '0>huge_shock, six>starry'}

    d = shot('ka04_me', RM, 'sunny_day', lights=ROOM_DAY, close=True)
    d['actors'] = [leo((-3.0, 0, 0.0), 15, poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='shrug')], look=[dict(t=0, yaw=0, pitch=-22)])]
    d['camera'] = dict(keys=MS('leo', d['T'], 15, dist=8.5, push_=1.4), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>huge_shock, four>teary'}

    # ================= 1: everybody calls me Short King; Ava; only guys over six feet
    d = shot('kb01_shortking', SQ, 'sunny_day', pitch_ok=True)
    d['actors'] = [leo((0, 0, -1.0), 0, poses=[dict(t=0, pose='walk')], move=walkto((0, 0, -1.0), (0, 0, 3.0), 0.0, d['T'], 0)),
                   kid('rex', (-6.4, 0, 1.5), 70, poses=[dict(t=0, pose='point')], look=[dict(t=0, yaw=-10, pitch=-30)]),
                   kid('zack', (6.4, 0, 1.0), -70, poses=[dict(t=0, pose='cross_arms'), dict(t=0.6, pose='point')], look=[dict(t=0, yaw=10, pitch=-30)])]
    d['props'] = [bell()]
    d['crowd'] = [crowd(7, 6, (-16, -10, 16, -4), (0, 2), ['cross_arms', 'stand', 'point'], ['smug', 'happy'], avoid=[(0, -4, 5)])]
    d['_crowd'] = 'king>cheer'
    d['camera'] = dict(keys=[cam(0, (0, 3.0, 15.0), (0, 5.2, 0.0), 50), cam(d['T'], (0, 3.0, 18.5), (0, 5.2, 3.0), 50, ease='linear')], handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>pout, king>side_eye', 'rex': '0>squint_laugh', 'zack': '0>smug_grin, king>squint_laugh'}

    a0, a1 = (-7.0, 0, -3.0), (-1.0, 0, -3.0)
    d = shot('kb02_ava', SQ, 'sunny_day', pitch_ok=True)
    d['actors'] = [ava(a0, 90, poses=[dict(t=0, pose='walk')], move=walkto(a0, a1, 0.0, d['T'], 90), sparkle=[dict(t=0, v=0.6)], sparkleColor='#ffd34d'),
                   leo((-2.5, 0, 6.0), 160, look=[dict(t=0, yaw=0, pitch=28)])]
    d['props'] = [bell()]
    d['camera'] = dict(keys=push(d['T'], (-0.5, 2.0, 14.5), (-3.0, 6.4, -2.0), 52, d=1.0, side=1.2), handheld=0.08, focus='ava.Head')
    d['dirs'] = {'ava': '0>chill_smirk', 'leo': '0>heart_eyes'}

    d = shot('kb03_six', SQ, 'sunny_day', pitch_ok=True)
    d['actors'] = [ava((-1.0, 0, -3.0), 60, look=[dict(t=0, yaw=0, pitch=18)], poses=[dict(t=0, pose='stand'), dict(t=0.4, pose='happy_bounce')]),
                   kid('kai', (5.8, 0, -3.6), -110, poses=[dict(t=0, pose='cool_stand')]),
                   leo((-2.5, 0, 6.0), 160, look=[dict(t=0, yaw=0, pitch=28)])]
    d['props'] = [bell()]
    d['camera'] = dict(keys=push(d['T'], (1.5, 2.2, 15.5), (1.5, 6.4, -3.0), 52, d=0.9), handheld=0.08)
    d['dirs'] = {'ava': '0>blush_shy, feet>sparkle_eyes', 'kai': '0>chill_smirk', 'leo': '0>sad_wobble, feet>pout'}

    # so I did the only thing I could. I locked in. (bedroom) HUSS x3 push-ups
    d = shot('kb04_could', RM, 'sunny_day', lights=ROOM_DAY, close=True)
    d['actors'] = [leo((-3.0, 0, 0.0), 10, poses=[dict(t=0, pose='hands_hips'), dict(t=0.7, pose='fist_up')])]
    d['camera'] = dict(keys=CU('leo', d['T'], 18, dist=6.4, push_=1.0), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>determined, could>fired_up'}

    d = shot('kb05_locked', RM, 'sunny_day', lights=ROOM_DAY, close=True)
    d['actors'] = [leo((-3.0, 0, 0.0), 10, poses=[dict(t=0, pose='fist_up')])]
    d['bursts'] = [sparkle(0.2, [-3.0, 4.6, 0.8], '#ff9a3a', 18, 0.1, 0.9, 0.7)]
    d['camera'] = dict(keys=CU('leo', d['T'], 4, dist=4.0, push_=1.2), handheld=0.12, focus='leo.Head')
    d['dirs'] = {'leo': '0>fired_up'}

    T = d['T']
    d = shot('kb06_huss', RM, 'sunny_day', lights=ROOM_DAY, pitch_ok=True)
    T = d['T']
    ks, t, up = [], 0.0, False
    while t <= T + 0.01:   # three fast push-ups (the HUSS HUSS HUSS), pivot at the feet
        ks.append((round(t, 3), (0.0, 0.95, 4.0), ((76 if up else 90), 0, 180)))
        t += 0.14 if up else 0.2
        up = not up
    d['props'] = [pivot('pv', ks)]
    d['actors'] = [leo((0, 0, 0), 0, parent='pv', poses=[dict(t=0, pose='carry')])]
    d['bursts'] = [sparkle(0.1, [0.0, 1.8, -0.6], '#9ad8ff', 10, 0.08, 0.6, 0.5), sparkle(0.5, [0.0, 1.8, -0.6], '#9ad8ff', 10, 0.08, 0.6, 0.5)]
    d['camera'] = dict(keys=push(T, (-9.0, 3.4, 8.5), (0.0, 1.4, 1.6), 50, d=0.8), handheld=0.15, shake=[dict(t=0.15, amp=0.2, dur=0.3), dict(t=0.5, amp=0.2, dur=0.3)])
    d['dirs'] = {'leo': '0>gritted'}

    # ================= 2: DAY 1: monkey bars, long arms
    mb_l = (MB[0], 0.85, MB[2])
    d = shot('kc01_day1', SQ, 'sunny_day')
    d['props'] = [P('mb', 'king/monkey_bars', MB), bell()]
    d['actors'] = [leo(mb_l, 0, poses=[dict(t=0, pose='hang_two')])]
    d['camera'] = dict(keys=push(d['T'], (12.0, 4.6, 19.0), (12.0, 4.2, 2.0), 50, d=1.6), handheld=0.08)
    d['dirs'] = {'leo': '0>determined'}

    d = shot('kc02_hours', SQ, 'sunny_day', close=True)
    d['props'] = [P('mb', 'king/monkey_bars', MB), bell()]
    d['actors'] = [leo(mb_l, 0, poses=[dict(t=0, pose='hang_two')])]
    d['bursts'] = [sparkle(0.5, [12.4, 5.0, 3.0], '#9ad8ff', 8, 0.08, 0.4, 0.6), sparkle(1.1, [11.6, 5.0, 3.0], '#9ad8ff', 8, 0.08, 0.4, 0.6)]
    d['camera'] = dict(keys=CU('leo', d['T'], 12, dist=6.0, push_=1.0), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>gritted, bars>sweat_nervous'}

    d = shot('kc03_longer', SQ, 'sunny_day', pitch_ok=True)
    d['props'] = [P('mb', 'king/monkey_bars', MB), bell()]
    d['actors'] = [leo((MB[0] - 2.5, 0, MB[2] + 3.0), 20, props=[LONG_L, LONG_R], look=[dict(t=0, yaw=-25, pitch=-30)])]
    d['camera'] = dict(keys=push(d['T'], (9.5, 3.2, 14.5), (9.5, 2.8, 5.0), 50, d=1.4), handheld=0.1)
    d['dirs'] = {'leo': '0>huge_shock'}

    d = shot('kc04_justarms', SQ, 'sunny_day', close=True)
    d['props'] = [P('mb', 'king/monkey_bars', MB), bell()]
    d['actors'] = [leo((MB[0] - 2.5, 0, MB[2] + 3.0), 20, props=[LONG_L, LONG_R], look=[dict(t=0, yaw=0, pitch=0)])]
    d['camera'] = dict(keys=MS('leo', d['T'], 20, dist=9.5, push_=1.2), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>skeptical'}

    # ================= 3: DAY 2: nine milks (bedroom); every bathroom in town (street run)
    milks = [P(f'm{i}', 'king/milk', (-6.0 + i * 0.75, 0, 2.6), (0, (i * 23) % 40 - 20, 0)) for i in range(9)]
    d = shot('kd01_day2', RM, 'sunny_day', lights=ROOM_DAY, pitch_ok=True)
    d['props'] = milks
    d['actors'] = [leo((-3.0, 0, -0.4), 0, poses=[dict(t=0, pose='hands_hips')])]
    d['camera'] = dict(keys=push(d['T'], (-3.0, 4.0, 14.0), (-3.0, 2.6, 0.0), 48, d=1.4), handheld=0.08)
    d['dirs'] = {'leo': '0>fired_up'}

    d = shot('kd02_milks', RM, 'sunny_day', lights=ROOM_DAY, close=True)
    d['props'] = [P(f'm{i}', 'king/milk', (-6.0 + i * 0.75, 0, 2.6), (90 if i < 6 else 0, (i * 23) % 40, 0)) for i in range(9)]
    d['actors'] = [leo((-3.0, 0, -0.4), 0, poses=[dict(t=0, pose='hold_look')], props=[MILK_HELD], look=[dict(t=0, yaw=0, pitch=14)])]
    d['bursts'] = [sparkle(0.2, [-2.6, 4.8, 0.6], '#ffffff', 14, 0.12, 0.6, 0.6)]
    d['camera'] = dict(keys=CU('leo', d['T'], -14, dist=6.0, push_=0.8), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>determined_grin'}

    d = shot('kd03_zero', RM, 'sunny_day', lights=ROOM_DAY, close=True)
    d['props'] = [P(f'm{i}', 'king/milk', (-6.0 + i * 0.75, 0, 2.6), (90, (i * 23) % 40, 0)) for i in range(9)]
    d['actors'] = [leo((-3.0, 0, -0.4), 0, poses=[dict(t=0, pose='shrug')], look=[dict(t=0, yaw=0, pitch=-25)])]
    d['camera'] = dict(keys=MS('leo', d['T'], 8, dist=9.0, push_=1.6), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>confused, inches>sweat_nervous'}

    r0, r1 = (-14.0, 0, 14.4), (2.5, 0, 14.4)
    d = shot('kd04_bathroom', ST, 'sunny_day')
    T = d['T']
    d['actors'] = [leo(r0, 90, poses=[dict(t=0, pose='run')], move=walkto(r0, r1, 0.0, T, 90))]
    d['camera'] = dict(keys=[cam(0, (-13.0, 3.6, 25.0), (-12.0, 3.0, 14.4), 50), cam(T, (1.5, 3.6, 25.0), (2.5, 3.0, 14.4), 50, ease='linear')],
                       handheld=0.12, focus='leo.Head')
    d['dirs'] = {'leo': '0>sweat_nervous'}

    # ================= 4: DAY 3: slept standing up (night); woke up on the floor; the bump
    d = shot('ke01_day3', RM, 'night_town', lights=ROOM_NIGHT, cont={'break': True})
    d['actors'] = [leo((-3.5, 0, -6.3), 5, poses=[dict(t=0, pose='stand')], look=[dict(t=0, yaw=0, pitch=-28)], idle=1.6)]
    d['bursts'] = [sparkle(0.3, [-2.9, 5.8, -7.0], '#bfe6ff', 6, 0.12, 0.6, 1.2)]
    d['camera'] = dict(keys=push(d['T'], (-2.5, 4.2, 5.5), (-3.5, 3.4, -6.3), 48, d=1.2), handheld=0.06)
    d['dirs'] = {'leo': '0>sleepy_z'}

    d = shot('ke02_floor', RM, 'sunny_day', lights=ROOM_DAY, pitch_ok=True, cont={'break': True})
    d['props'] = [pivot('pv', [(0, (-4.0, 1.0, 1.0), (-90, 0, 0)), (d['T'], (-4.0, 1.0, 1.0), (-90, 0, 0))])]
    d['actors'] = [leo((0, 0, 0), 0, parent='pv', props=[BUMP_HEAD])]
    d['bursts'] = [sparkle(0.1, [-4.0, 1.8, -4.4], '#ffe08a', 12, 0.12, 0.8, 0.8)]
    d['camera'] = dict(keys=push(d['T'], (-4.0, 6.0, 6.0), (-4.0, 1.0, -2.0), 50, d=1.2), handheld=0.08)
    d['dirs'] = {'leo': '0>dizzy'}

    d = shot('ke03_bump', RM, 'sunny_day', lights=ROOM_DAY, close=True, pitch_ok=True)
    d['props'] = [pivot('pv', [(0, (-4.0, 1.0, 1.0), (-90, 0, 0)), (d['T'], (-4.0, 1.0, 1.0), (-90, 0, 0))])]
    d['actors'] = [leo((0, 0, 0), 0, parent='pv', props=[BUMP_HEAD])]
    d['camera'] = dict(keys=push(d['T'], (-3.2, 5.4, -1.2), (-4.0, 1.0, -4.2), 44, d=0.8), handheld=0.08)
    d['dirs'] = {'leo': '0>dizzy'}

    # ================= 5: tiptoe photos; fall over; Ava: -1000 aura (square)
    pa, pl, pz = (-5.8, 0, 0.0), (0.0, 0, 0.6), (5.9, 0, 0.0)
    d = shot('kf01_tiptoe', SQ, 'sunny_day', lights=[FLASH(1.3, (0, 5.5, 12))])
    T = d['T']
    d['actors'] = [ava(pa, 10, poses=[dict(t=0, pose='cool_stand')]), kid('zack', pz, -10, poses=[dict(t=0, pose='pockets')]),
                   leo(pl, 0, poses=[dict(t=0, pose='stand'), dict(t=0.35, pose='cheer_one')],
                       move=[dict(t=-1, pos=list(pl)), dict(t=0.3, pos=list(pl)), dict(t=0.6, pos=[pl[0], 0.45, pl[2]]), dict(t=99, pos=[pl[0], 0.45, pl[2]])])]
    d['props'] = [bell()]
    d['bursts'] = [sparkle(1.3, [0, 5.5, 8.0], '#ffffff', 40, 0.5, 5.0, 0.3)]
    d['camera'] = dict(keys=push(T, (0, 5.0, 17.0), (0, 4.6, 0.0), 50, d=0.6), handheld=0.05)
    d['dirs'] = {'leo': '0>determined_grin', 'ava': '0>chill_smirk', 'zack': '0>smirk_cool'}

    d = shot('kf02_fall', SQ, 'sunny_day', lights=[FLASH(0.75, (0, 5.5, 12))])
    T = d['T']
    d['actors'] = [ava(pa, 10, poses=[dict(t=0, pose='cool_stand')], look=[dict(t=0, yaw=30, pitch=-30)]),
                   kid('zack', pz, -10, poses=[dict(t=0, pose='pockets')], look=[dict(t=0, yaw=-30, pitch=-30)]),
                   leo((0, 0, 0), 0, parent='pv', poses=[dict(t=0, pose='cheer_one'), dict(t=0.45, pose='recoil')])]
    d['props'] = [pivot('pv', [(0, (pl[0], 0.45, pl[2]), (0, 0, 0)), (0.3, (pl[0], 0.45, pl[2]), (-6, 0, 0)), (0.5, (pl[0], 0.45, pl[2]), (5, 0, 0)),
                               (0.95, (pl[0], 0.1, pl[2]), (84, 0, 0)), (T, (pl[0], 0.1, pl[2]), (84, 0, 0))]), bell()]
    d['bursts'] = [sparkle(0.75, [0, 5.5, 8.0], '#ffffff', 40, 0.5, 5.0, 0.3), dust(0.95, [0.0, 0.4, 3.4], 14, 1.4, 0.35, 0.8)]
    d['camera'] = dict(keys=push(T, (0, 5.0, 16.4), (0, 4.6, 0.0), 50, d=0.4), handheld=0.05, shake=[dict(t=0.95, amp=0.25, dur=0.4)])
    d['dirs'] = {'leo': '0>sweat_nervous, fall>huge_shock', 'ava': '0>chill_smirk, over>cringe', 'zack': '0>smirk_cool, over>squint_laugh'}

    d = shot('kf03_ava', SQ, 'sunny_day', close=True, pitch_ok=True)
    d['actors'] = [ava(pa, 30, look=[dict(t=0, yaw=20, pitch=-35)])]
    d['camera'] = dict(keys=CU('ava', d['T'], 40, dist=6.5, dy=-0.4, push_=1.2, pitch=-12), handheld=0.08, focus='ava.Head')
    d['dirs'] = {'ava': '0>skeptical'}

    d = shot('kf04_aura', SQ, 'sunny_day', pitch_ok=True)
    d['actors'] = [ava(pa, 60, poses=[dict(t=0, pose='cross_arms'), dict(t=0.3, pose='point_down')], look=[dict(t=0, yaw=0, pitch=35)]),
                   leo((0, 0, 0), 0, parent='pv', look=[dict(t=0, yaw=-40, pitch=10)])]
    d['props'] = [pivot('pv', [(0, (pl[0], 0.1, pl[2]), (84, 0, 0)), (d['T'], (pl[0], 0.1, pl[2]), (84, 0, 0))]), bell()]
    d['bursts'] = [sparkle(0.35, [-5.0, 9.0, 0.6], '#ff5a5a', 22, 0.14, 1.4, 0.9)]
    d['camera'] = dict(keys=push(d['T'], (4.0, 3.2, 13.0), (-2.0, 3.8, 1.0), 52, d=0.8), handheld=0.08, focus='ava.Head')
    d['dirs'] = {'ava': '0>cringe, aura>skeptical', 'leo': '0>teary'}

    # ================= 6: Mom marks my height on the doorframe; the chalk marks are going down (street porch)
    pm, pL = (4.4, DK, -2.3), (JAMB[0], DK, -4.0)
    chalk = P('chalk', 'king/chalk', (JAMB[0], DK + 1.0, JAMB[2]))
    d = shot('kg01_mom', ST, 'sunny_day', hug=['leo', 'mom'])
    d['props'] = [chalk]
    d['actors'] = [leo(pL, 0, poses=[dict(t=0, pose='stand')], look=[dict(t=0, yaw=0, pitch=10)]),
                   kid('mom', pm, -85, poses=[dict(t=0, pose='stand'), dict(t=0.4, pose='offer')], look=[dict(t=0, yaw=0, pitch=-30)])]
    d['camera'] = dict(keys=push(d['T'], (-4.5, 6.8, 14.5), (2.5, 7.0, -3.8), 50, d=1.2), handheld=0.08)
    d['dirs'] = {'leo': '0>determined', 'mom': '0>smile_small'}

    d = shot('kg02_mark', ST, 'sunny_day', close=True, hug=['leo', 'mom'])
    d['props'] = [chalk]
    d['actors'] = [leo(pL, 0, look=[dict(t=0, yaw=0, pitch=10)]), kid('mom', pm, -85, poses=[dict(t=0, pose='offer')], look=[dict(t=0, yaw=0, pitch=-30)])]
    d['bursts'] = [sparkle(0.25, [JAMB[0], DK + 4.95, JAMB[2] + 0.1], '#ffffff', 10, 0.06, 0.25, 0.6)]
    d['camera'] = dict(keys=push(d['T'], (0.6, 5.6, 1.2), (JAMB[0], 5.5, JAMB[2]), 42, d=0.9), handheld=0.08)
    d['dirs'] = {'leo': '0>sweat_nervous'}

    d = shot('kg03_down', ST, 'sunny_day', close=True, pitch_ok=True, hug=['leo', 'mom'])
    d['props'] = [chalk]
    d['actors'] = [leo(pL, 0, look=[dict(t=0, yaw=10, pitch=20)]), kid('mom', pm, -85, poses=[dict(t=0, pose='stand')], look=[dict(t=0, yaw=0, pitch=-30)])]
    d['camera'] = dict(keys=[cam(0, (2.4, 5.9, 1.5), (JAMB[0], 5.6, JAMB[2]), 42), cam(d['T'], (2.2, 4.8, 2.2), (JAMB[0] - 0.1, 4.3, -4.0), 42)], handheld=0.08)
    d['dirs'] = {'leo': '0>teary, down>sob'}

    # ================= 7: Kai hit six foot seven: his head bursts through his cottage roof; don't say it; the hands
    d = shot('kh01_kai', ST, 'sunny_day', setStrip='^KaiRoofMid', pitch_ok=True, qc_ignore=['actor_in_geometry'])
    T = d['T']
    sh = []
    for i, (dx, dz, vx, vy) in enumerate(((-1.6, -0.5, -4, 6), (1.4, -0.2, 4, 7), (-0.4, 0.8, -1, 8), (0.8, 0.6, 2, 5.5), (-2.2, 0.2, -5, 4.5), (2.0, -0.8, 5, 5))):
        p0 = (CR[0] + dx, 6.4, CR[2] + dz)
        ks = [(0, p0, (0, 0, 0)), (0.3, p0, (0, 0, 0))]
        for k in range(1, 6):
            tt = 0.3 + k * 0.22
            ks.append((tt, (p0[0] + vx * k * 0.22, max(0.1, p0[1] + vy * k * 0.22 - 9.0 * (k * 0.22) ** 2), p0[2] + 1.2 * k * 0.22), (k * 40 * (1 if i % 2 else -1), k * 30, 0)))
        ks.append((T + 1, ks[-1][1], ks[-1][2]))
        sh.append(keyed(f'sh{i}', 'king/shingle', ks))
    d['props'] = sh
    d['actors'] = [kid('kai', CR, 0, s=1.7, poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='power_up'), dict(t=1.0, pose='cheer')],
                       move=[dict(t=-1, pos=[CR[0], -2.6, CR[2]]), dict(t=0.15, pos=[CR[0], -2.6, CR[2]]), dict(t=0.45, pos=list(CR)), dict(t=99, pos=list(CR))])]
    d['actors'][0]['float'] = True
    d['bursts'] = [dust(0.3, [CR[0], 7.0, CR[2]], 30, 3.0, 0.5, 1.2), gold(0.35, [CR[0], 9.0, CR[2]], 24, 2.4, 0.16, 1.0)]
    d['camera'] = dict(keys=push(T, (CR[0], 3.2, 24.0), (CR[0], 6.6, 0.0), 50, d=2.0), handheld=0.1, shake=[dict(t=0.32, amp=0.45, dur=0.6)])
    d['dirs'] = {'kai': '0>fired_up, seven>sparkle_eyes'}

    pl7 = (19.0, 0, 13.9)
    d = shot('kh02_dontsay', ST, 'sunny_day', close=True)
    d['actors'] = [leo(pl7, face_to(pl7, CR), look=[dict(t=0, yaw=0, pitch=10)], poses=[dict(t=0, pose='stand'), dict(t=0.15, pose='facepalm')])]
    d['camera'] = dict(keys=CU('leo', d['T'], face_to(pl7, CR) + 35, dist=6.0, push_=0.8), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>side_eye'}

    pk = (30.0, 0, 9.0)
    seq = [dict(t=0, pose='shrug')]
    for k in range(1, 12):
        seq.append(dict(t=round(k * 0.17, 3), pose='carry' if k % 2 else 'shrug', blend=0.15, fast=True))
    d = shot('kh03_hands', ST, 'sunny_day', pitch_ok=True)
    d['actors'] = [kid('kai', pk, -20, poses=seq, look=[dict(t=0, yaw=0, pitch=-12)]), leo((24.5, 0, 13.9), face_to((24.5, 0, 13.9), pk), look=[dict(t=0, yaw=0, pitch=25)])]
    d['setStrip'] = '^KaiRoofMid'
    d['camera'] = dict(keys=push(d['T'], (24.0, 3.0, 24.0), (29.0, 7.0, 9.0), 50, d=1.6), handheld=0.1, focus='kai.Head')
    d['dirs'] = {'kai': '0>squint_laugh', 'leo': '0>skeptical, hands>cringe'}

    # ================= 8: the growth bell over the school gate; Rex bonks it daily; DONG
    d = shot('ki01_bell', SQ, 'sunny_day', pitch_ok=True)
    d['props'] = [bell(bonk(-5)), *clock(20)]
    d['crowd'] = [crowd(11, 6, (-14, -12, 14, 2), (0, -22), ['stand', 'walk', 'pockets'], ['happy', 'neutral'], avoid=[(0, -16, 4)])]
    d['camera'] = dict(keys=[cam(0, (0, 4.0, 6.0), (0, 6.5, -22), 50), cam(d['T'], (0, 4.4, 3.0), (0, 8.4, -22), 48)], handheld=0.08, focus=[0, 7.5, -22])

    r0, r1 = (0.0, 0, -6.0), (0.0, 0, -14.5)
    d = shot('ki02_rex', SQ, 'sunny_day', pitch_ok=True)
    T = d['T']
    d['actors'] = [kid('rex', r0, 180, poses=[dict(t=0, pose='walk')], move=walkto(r0, r1, 0.0, T + 0.4, 180))]
    d['props'] = [bell(), *clock(20)]
    d['camera'] = dict(keys=push(T, (-6.0, 5.0, 4.0), (0, 6.5, -12.0), 50, d=1.0), handheld=0.08, focus='rex.Head')
    d['dirs'] = {'rex': '0>smirk_cool'}

    r1b, r2 = (0.0, 0, -15.0), (0.0, 0, -19.2)
    d = shot('ki03_dong', SQ, 'sunny_day', pitch_ok=True)
    T = d['T']
    tb = R(d, 'dong', 8) - 0.05
    d['actors'] = [kid('rex', r1b, 180, poses=[dict(t=0, pose='walk'), dict(t=tb, pose='recoil')],
                       move=[dict(t=-1, pos=list(r1b), rotY=180), dict(t=tb, pos=list(r2), rotY=180), dict(t=tb + 0.35, pos=[0, 0, -16.6], rotY=340), dict(t=99, pos=[0, 0, -16.6], rotY=340)])]
    d['props'] = [bell(bonk(tb, 22)), *clock(20)]
    d['bursts'] = [gold(tb, [0, 7.4, -20.6], 34, 2.0, 0.2, 1.0)]
    d['camera'] = dict(keys=push(T, (-4.0, 6.5, -3.5), (0, 7.0, -19.0), 50, d=1.4), handheld=0.08, shake=[dict(t=tb, amp=0.5, dur=0.6)], focus=[0, 7.4, -20.5])
    d['dirs'] = {'rex': '0>smirk_cool, dong>dizzy'}

    # ================= 9: under the bell tower, a tiny door; the sign; only a short kid can reach it
    td = P('td', 'king/tiny_door', TINY)
    sign = P('sign', 'king/sign', (TINY[0], 5.6, TINY[2] + 0.75))
    d = shot('kj01_tiny', SQ, 'sunny_day')
    d['props'] = [td, sign, bell(), *clock(20)]
    d['actors'] = [leo((-4.2, 0, -13.0), face_to((-4.2, 0, -13.0), TINY), look=[dict(t=0, yaw=0, pitch=-5)])]
    d['camera'] = dict(keys=push(d['T'], (-1.2, 3.2, -16.6), (-4.4, 3.4, -13.2), 48, d=0.8), handheld=0.08, focus='leo.Head')
    d['dirs'] = {'leo': '0>awe'}

    d = shot('kj02_sign', SQ, 'sunny_day', close=True)
    d['props'] = [td, sign, bell()]
    d['bursts'] = [gold(0.2, [TINY[0], 5.6, TINY[2] + 1.0], 14, 1.0, 0.1, 0.9)]
    d['camera'] = dict(keys=push(d['T'], (-5.0, 5.4, -11.5), (TINY[0], 5.4, TINY[2] + 0.75), 42, d=1.4), handheld=0.06)

    pl9 = (-6.25, 0, -12.5)
    d = shot('kj03_reach', SQ, 'sunny_day', close=True)
    d['props'] = [td, sign, bell()]
    d['actors'] = [leo(pl9, 20, look=[dict(t=0, yaw=0, pitch=0)]),
                   kid('zack', (0.5, 0, -10.0), -100, poses=[dict(t=0, pose='point')], look=[dict(t=0, yaw=0, pitch=-25)])]
    d['camera'] = dict(keys=CU('leo', d['T'], 15, dist=6.4, push_=1.0), handheld=0.08, focus='leo.Head')
    d['dirs'] = {'leo': '0>skeptical, short>determined', 'zack': '0>squint_laugh'}

    # ================= 10-12: Theo, best friend, eye level (street, golden hour); "fine by me"; the dunk
    pT, pL2 = (-13.0, 1.3, 7.0), (-18.0, 1.3, 7.0)    # sitting on the low garden wall
    d = shot('kk01_theo', ST, 'golden_hour')
    d['actors'] = [leo(pL2, 0, poses=[dict(t=0, pose='sit'), dict(t=0.35, pose='sit_wave')]), kid('theo', pT, 0, poses=[dict(t=0, pose='sit')])]
    d['bursts'] = [sparkle(0.5, [-15.5, 4.4, 7.6], '#ffd34d', 12, 0.1, 0.6, 0.8)]
    d['camera'] = dict(keys=push(d['T'], (-15.5, 3.6, 24.0), (-15.5, 3.2, 7.0), 50, d=1.6), handheld=0.08)
    d['dirs'] = {'leo': '0>grin', 'theo': '0>grin'}

    d = shot('kk02_eye', ST, 'golden_hour')
    d['actors'] = [leo(pL2, 90, poses=[dict(t=0, pose='sit')]), kid('theo', pT, -90, poses=[dict(t=0, pose='sit')])]
    d['camera'] = dict(keys=push(d['T'], (-15.5, 4.4, 23.0), (-15.5, 3.6, 7.0), 46, d=0.8), handheld=0.06)
    d['dirs'] = {'leo': '0>smile_small', 'theo': '0>smile_small'}

    d = shot('kk03_tonight', ST, 'golden_hour', close=True)
    d['actors'] = [kid('theo', pT, -60, poses=[dict(t=0, pose='sit')], look=[dict(t=0, yaw=0, pitch=18)])]
    d['camera'] = dict(keys=CU('theo', d['T'], -30, dist=5.6, push_=1.0), handheld=0.08, focus='theo.Head')
    d['dirs'] = {'theo': '0>sweat_nervous'}

    d = shot('kk04_said', ST, 'golden_hour', close=True, talk=True, say=[('theo', 11, 'if', 11, 'kings')])
    d['actors'] = [kid('theo', pT, -90, poses=[dict(t=0, pose='sit')])]
    d['camera'] = dict(keys=CU('theo', d['T'], -50, dist=5.8, push_=0.8), handheld=0.08, focus='theo.Head')
    d['dirs'] = {'theo': '0>smile_small, kings>grin'}

    d = shot('kk05_fine', ST, 'golden_hour', close=True)
    d['actors'] = [leo(pL2, 90, poses=[dict(t=0, pose='sit'), dict(t=0.1, pose='sit_wave')])]
    d['camera'] = dict(keys=CU('leo', d['T'], 50, dist=5.8, push_=0.8), handheld=0.08, focus='leo.Head')
    d['dirs'] = {'leo': '0>big_laugh'}

    ph = (HOOP[0], 0, HOOP[2] + 3.0)
    d = shot('kk06_dunk', ST, 'golden_hour', pitch_ok=True)
    T = d['T']
    jumps = [dict(t=-1, pos=list(ph))]
    for k, t0 in enumerate((0.15, 0.8)):
        jumps += [dict(t=t0, pos=list(ph)), dict(t=t0 + 0.28, pos=[ph[0], 1.6, ph[2]]), dict(t=t0 + 0.56, pos=list(ph))]
    jumps.append(dict(t=99, pos=list(ph)))
    d['props'] = [P('hoop', 'king/hoop', HOOP)]
    d['actors'] = [kid('theo', ph, 180, poses=[dict(t=0, pose='jump')], move=jumps, gait=False)]
    d['actors'][0]['float'] = True
    d['camera'] = dict(keys=push(T, (HOOP[0] + 6.5, 3.0, HOOP[2] + 13.0), (HOOP[0], 7.0, HOOP[2]), 52, d=1.0), handheld=0.08)
    d['dirs'] = {'theo': '0>fired_up'}

    d = shot('kk07_notfine', ST, 'golden_hour', close=True)
    d['props'] = [P('hoop', 'king/hoop', HOOP)]
    d['actors'] = [kid('theo', ph, 180, look=[dict(t=0, yaw=0, pitch=35)])]
    d['camera'] = dict(keys=CU('theo', d['T'], 150, dist=5.6, push_=0.8), handheld=0.08, focus='theo.Head')
    d['dirs'] = {'theo': '0>teary'}

    # ================= 13: last glow-up workout: bench-pressed a juice box; Theo spotted me (driveway)
    BEN = (-16.0, 0, 0.0)
    bench = P('bench', 'king/bench', BEN)
    lie = pivot('pv', [(0, (BEN[0], 2.55, BEN[2] + 2.8), (-90, 0, 0)), (3.0, (BEN[0], 2.55, BEN[2] + 2.8), (-90, 0, 0))])
    press = [dict(t=0, pose='offer')]
    for k in range(1, 6):
        press.append(dict(t=round(k * 0.32, 2), pose='carry' if k % 2 else 'offer', blend=0.3, fast=True))
    d = shot('kl01_workout', ST, 'golden_hour', pitch_ok=True, hug=['leo', 'theo'])
    d['props'] = [bench, lie, P('hoop', 'king/hoop', HOOP)]
    d['actors'] = [leo((0, 0, 0), 0, parent='pv', poses=press, props=[JUICE_HELD]),
                   kid('theo', (BEN[0], 0, BEN[2] - 4.4), 0, poses=[dict(t=0, pose='reach_down')], look=[dict(t=0, yaw=0, pitch=-30)])]
    d['camera'] = dict(keys=push(d['T'], (BEN[0] - 7.0, 4.4, BEN[2] + 6.5), (BEN[0], 2.4, BEN[2] - 0.5), 48, d=1.0), handheld=0.08)
    d['dirs'] = {'leo': '0>gritted', 'theo': '0>determined'}

    d = shot('kl02_juice', ST, 'golden_hour', close=True, pitch_ok=True, hug=['leo', 'theo'])
    d['props'] = [bench, lie]
    d['actors'] = [leo((0, 0, 0), 0, parent='pv', poses=press, props=[JUICE_HELD]),
                   kid('theo', (BEN[0], 0, BEN[2] - 4.4), 0, poses=[dict(t=0, pose='reach_down')], look=[dict(t=0, yaw=0, pitch=-30)])]
    d['bursts'] = [sparkle(0.4, [BEN[0], 4.0, BEN[2] + 0.5], '#9ad8ff', 10, 0.08, 0.6, 0.6)]
    d['camera'] = dict(keys=push(d['T'], (BEN[0] + 2.6, 6.2, BEN[2] + 3.2), (BEN[0], 3.2, BEN[2] + 0.2), 44, d=0.8), handheld=0.1)
    d['dirs'] = {'leo': '0>gritted, juice>sweat_nervous'}

    d = shot('kl03_spotted', ST, 'golden_hour', close=True, hug=['leo', 'theo'])
    d['props'] = [bench, lie]
    d['actors'] = [kid('theo', (BEN[0], 0, BEN[2] - 4.4), 0, poses=[dict(t=0, pose='reach_down'), dict(t=0.4, pose='fist_up')], look=[dict(t=0, yaw=0, pitch=-20)]),
                   leo((0, 0, 0), 0, parent='pv', poses=[dict(t=0, pose='offer')], props=[JUICE_HELD])]
    d['camera'] = dict(keys=CU('theo', d['T'], 25, dist=6.2, push_=0.8), handheld=0.08, focus='theo.Head')
    d['dirs'] = {'theo': '0>determined, me>determined_grin'}

    # ================= 14-15: 11:50 PM: the whole town at the gate; Rex under the bell one last time: DONG (night)
    TOWN = crowd(21, 16, (-16, -10, 16, 14), (0, -22), ['stand', 'cross_arms', 'pockets', 'look_up'], ['awe', 'happy'], avoid=[(0, -12, 4.5), (0, 2, 5), (-4.2, -7.5, 4.5), (-4.2, -1.5, 3.5), (-6.25, -10, 6), (1.5, -10, 3)])
    THEO_N = (0.0, 0, -9.5)
    d = shot('km01_clock', SQ, 'night_town', lights=SQ_NIGHT, close=True, pitch_ok=True)
    d['props'] = [bell(), *clock(50)]
    d['bursts'] = [sparkle(0.2, [0, 19.0, -18.0], '#ffe2a0', 14, 0.1, 1.6, 0.9)]
    d['camera'] = dict(keys=push(d['T'], (0, 15.0, -4.0), (0, 19.0, -18.4), 40, d=1.6), handheld=0.06)

    d = shot('km02_town', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    d['props'] = [bell(), *clock(50)]
    d['crowd'] = [TOWN]
    d['actors'] = [kid('theo', THEO_N, 180, look=[dict(t=0, yaw=0, pitch=20)]), leo((-4.2, 0, -7.5), 160)]
    d['camera'] = dict(keys=push(d['T'], (6.0, 15.0, 30.0), (0, 6.0, -14.0), 52, d=3.0), handheld=0.06)
    d['dirs'] = {'theo': '0>sweat_nervous', 'leo': '0>smile_small'}

    r0, r1 = (3.0, 0, -6.0), (0.0, 0, -14.8)
    d = shot('kn01_rex', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    T = d['T']
    d['actors'] = [kid('rex', r0, 220, poses=[dict(t=0, pose='walk')], move=walkto(r0, r1, 0.0, T + 0.3, 220, 180)),
                   kid('theo', (-4.5, 0, -7.0), 150, look=[dict(t=0, yaw=0, pitch=15)])]
    d['props'] = [bell(), *clock(51)]
    d['crowd'] = [dict(TOWN, avoid=TOWN['avoid'] + [(3.0, -6.0, 4.5), (2.0, -10.0, 4.0), (-7.0, 4.0, 5.0), (-5.0, 0.0, 4.0)])]
    d['camera'] = dict(keys=push(T, (-7.0, 5.5, 4.0), (0, 6.5, -12.0), 50, d=1.2), handheld=0.08, focus='rex.Head')
    d['dirs'] = {'rex': '0>smirk_cool', 'theo': '0>sweat_nervous'}

    d = shot('kn02_dong', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    T = d['T']
    tb = R(d, 'dong', 15) - 0.05
    d['actors'] = [kid('rex', r1b, 180, poses=[dict(t=0, pose='walk'), dict(t=tb, pose='recoil')],
                       move=[dict(t=-1, pos=list(r1b), rotY=180), dict(t=tb, pos=list(r2), rotY=180), dict(t=tb + 0.35, pos=[0, 0, -16.6], rotY=340), dict(t=99, pos=[0, 0, -16.6], rotY=340)])]
    d['props'] = [bell(bonk(tb, 28)), *clock(51)]
    d['bursts'] = [gold(tb, [0, 7.4, -20.6], 40, 2.4, 0.22, 1.1)]
    d['camera'] = dict(keys=push(T, (-4.0, 6.5, -3.5), (0, 7.0, -19.0), 50, d=1.4), handheld=0.08, shake=[dict(t=tb, amp=0.6, dur=0.7)], focus=[0, 7.4, -20.5])
    d['dirs'] = {'rex': '0>smirk_cool, dong>huge_shock'}

    # ================= 16-17: the bell cracked; bricks rained; the bell jammed sideways; no ring at midnight
    JAM = 32.0
    crack_keys = lambda ks: keyed('crk', 'king/bell_crack', [(t, bell_pt((0.0, -1.5, 1.32), rz=a), (0, 0, a)) for t, a in ks])  # noqa: E731
    d = shot('ko01_crack', SQ, 'night_town', lights=SQ_NIGHT, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = [bell(), keyed('crk', 'king/bell_crack', [(0, (0, -200, 0), (0, 0, 0)), (0.24, (0, -200, 0), (0, 0, 0)), (0.25, bell_pt((0.0, -1.5, 1.32)), (0, 0, 0)), (T, bell_pt((0.0, -1.5, 1.32)), (0, 0, 0))])]
    d['bursts'] = [dust(0.25, [0, 7.8, -20.6], 18, 1.0, 0.3, 0.9), sparkle(0.25, [0, 8.0, -20.5], '#ffe08a', 14, 0.1, 0.8, 0.5)]
    d['camera'] = dict(keys=push(T, (1.5, 6.8, -12.5), (0, 7.8, -21.0), 42, d=1.6), handheld=0.1, shake=[dict(t=0.25, amp=0.5, dur=0.5)])

    bricks = []
    rnd = random.Random(5)
    for i in range(12):
        x, z = rnd.uniform(-8.5, 8.5), rnd.uniform(-17.5, -13.0)
        y0, t0 = rnd.uniform(14, 24), rnd.uniform(0.0, 0.5)
        fall = math.sqrt(2 * (y0 - 0.3) / 30.0)
        bricks.append(keyed(f'br{i}', 'king/brick', [(0, (x, y0 + 30 * t0 * 0.0, z), (0, 0, 0)), (t0, (x, y0, z), (0, 0, 0)),
                                                       (t0 + fall * 0.5, (x, y0 - (y0 - 0.3) * 0.25, z + 0.3), (40, 20, 10)),
                                                       (t0 + fall, (x, 0.3, z + 0.6), (90, 40, 20)), (t0 + fall + 3, (x, 0.3, z + 0.6), (90, 40, 20))]))
    d = shot('ko02_bricks', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = [bell([(0, (0, 0, 0)), (T, (0, 0, 10))]), crack_keys([(0, 0), (T, 10)]), *bricks, *clock(52)]
    d['crowd'] = [dict(TOWN, faces=['huge_shock', 'gasp'], avoid=TOWN['avoid'] + [(2.0, 8.0, 5.0), (1.0, 3.0, 4.0), (0.5, -3.5, 4.5)])]
    d['actors'] = [kid('theo', THEO_N, 10, poses=[dict(t=0, pose='recoil')], look=[dict(t=0, yaw=0, pitch=-12)])]
    d['bursts'] = [dust(0.3, [-4, 12, -17], 26, 3.0, 0.6, 1.2), dust(0.6, [4, 14, -17], 26, 3.0, 0.6, 1.2), dust(0.9, [0, 1.0, -15], 30, 4.0, 0.6, 1.2)]
    d['camera'] = dict(keys=push(T, (3.0, 8.0, 14.0), (0, 11.0, -18.0), 52, d=1.6), handheld=0.12, shake=[dict(t=0.1, amp=0.5, dur=0.9), dict(t=0.8, amp=0.4, dur=0.6)])
    d['dirs'] = {'theo': '0>huge_shock'}

    rubble = [P('rb1', 'king/rubble', (BIGD[0], 0, -15.6), (0, 10, 0), size=1.25), P('rb2', 'king/rubble', (BIGD[0] + 2.6, 0, -15.0), (0, -30, 0), size=0.9),
              P('br_a', 'king/brick', (-2.0, 0.3, -12.6), (90, 30, 0)), P('br_b', 'king/brick', (3.4, 0.3, -11.2), (90, 70, 0))]
    d = shot('ko03_jammed', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = [bell([(0, (0, 0, 10)), (0.5, (0, 0, JAM + 4)), (0.8, (0, 0, JAM - 2)), (1.1, (0, 0, JAM)), (T, (0, 0, JAM))]),
                  crack_keys([(0, 10), (0.5, JAM + 4), (0.8, JAM - 2), (1.1, JAM), (T, JAM)]), *rubble, *clock(52)]
    d['bursts'] = [dust(0.5, [0, 8, -21], 16, 1.6, 0.4, 0.9)]
    d['camera'] = dict(keys=push(T, (2.5, 4.4, -8.0), (0, 8.0, -21.0), 46, d=1.4), handheld=0.1, shake=[dict(t=0.5, amp=0.4, dur=0.5)], focus=[0, 7.5, -21.5])

    JB = [bell(rot=(0, 0, JAM)), P('crk', 'king/bell_crack', bell_pt((0.0, -1.5, 1.32), rz=JAM), (0, 0, JAM))]
    d = shot('kp01_noring', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    d['props'] = JB + rubble + clock(53)
    d['crowd'] = [dict(TOWN, faces=['huge_shock', 'gasp', 'sweat_nervous'])]
    d['camera'] = dict(keys=push(d['T'], (4.0, 10.0, 24.0), (0, 6.0, -10.0), 52, d=2.0), handheld=0.08)

    d = shot('kp02_nobody', SQ, 'night_town', lights=SQ_NIGHT, close=True)
    d['props'] = JB + rubble
    d['actors'] = [kid('zack', (-3.6, 0, -2.0), 60, look=[dict(t=0, yaw=0, pitch=-5)]), kid('kai', (3.6, 0, -2.0), -60, look=[dict(t=0, yaw=0, pitch=-5)])]
    d['camera'] = dict(keys=two(d['T'], (-3.6, 0, -2.0), (3.6, 0, -2.0), 0, dist=20.0, h=7.6, push_=1.6), handheld=0.08)
    d['dirs'] = {'zack': '0>sweat_nervous', 'kai': '0>huge_shock'}

    d = shot('kp03_theo', SQ, 'night_town', lights=SQ_NIGHT, close=True)
    d['props'] = JB
    d['actors'] = [kid('theo', THEO_N, 180, look=[dict(t=0, yaw=0, pitch=20)])]
    d['camera'] = dict(keys=CU('theo', d['T'], 200, dist=5.4, push_=0.9), handheld=0.08, focus='theo.Head')
    d['dirs'] = {'theo': '0>teary'}

    d = shot('kp04_ever', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    d['props'] = JB + rubble + clock(53)
    d['bursts'] = [dust(0.1, [0, 6, -19], 14, 3.0, 0.5, 1.4)]
    d['camera'] = dict(keys=push(d['T'], (0, 3.0, -6.0), (0, 8.4, -22.0), 46, d=2.0), handheld=0.06, focus=[0, 7.5, -21.5])

    # ================= 18-20: "We're so cooked," said Kai, with a brick on his head; "good"; then I saw Theo's face
    pk = (3.6, 0, -4.0)
    d = shot('kq01_cooked', SQ, 'night_town', lights=SQ_NIGHT, close=True, talk=True, say=[('kai', 18, 'were', 18, 'cooked')])
    d['props'] = JB
    d['actors'] = [kid('kai', pk, -20, props=[BRICK_HEAD], look=[dict(t=0, yaw=0, pitch=-8)])]
    d['camera'] = dict(keys=CU('kai', d['T'], 10, dist=7.2, push_=0.8), handheld=0.08, focus='kai.Head')
    d['dirs'] = {'kai': '0>skeptical'}

    d = shot('kq02_brick', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    d['props'] = JB + rubble
    d['actors'] = [kid('kai', pk, -20, props=[BRICK_HEAD], poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='shrug')], look=[dict(t=0, yaw=0, pitch=-8)])]
    d['camera'] = dict(keys=MS('kai', d['T'], 15, dist=15.0, dy=-3.0, push_=-2.0, pitch=4), handheld=0.08, focus='kai.Head')
    d['dirs'] = {'kai': '0>skeptical, head>side_eye'}

    pLn = (-4.2, 0, -7.5)
    d = shot('kr01_good', SQ, 'night_town', lights=SQ_NIGHT, close=True)
    d['props'] = JB
    d['actors'] = [leo(pLn, 160, poses=[dict(t=0, pose='stand'), dict(t=0.5, pose='hands_hips')])]
    d['camera'] = dict(keys=CU('leo', d['T'], 175, dist=5.4, push_=1.0), handheld=0.08, focus='leo.Head')
    d['dirs'] = {'leo': '0>side_eye, good>evil_grin'}

    d = shot('kr02_mysize', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    d['props'] = JB + rubble
    d['actors'] = [leo(pLn, 160, poses=[dict(t=0, pose='hands_hips')], look=[dict(t=0, yaw=0, pitch=15)])]
    d['crowd'] = [dict(TOWN, faces=['teary', 'sob', 'sweat_nervous'], poses=['stand', 'shrug_sad', 'sad'])]
    d['camera'] = dict(keys=push(d['T'], (-4.2, 2.2, -1.0), (-4.2, 5.4, -7.5), 52, d=1.0), handheld=0.08, focus='leo.Head')
    d['dirs'] = {'leo': '0>smirk_cool'}

    d = shot('kr03_face', SQ, 'night_town', lights=SQ_NIGHT, close=True)
    d['props'] = JB
    d['actors'] = [kid('theo', THEO_N, 200, look=[dict(t=0, yaw=0, pitch=-6)], poses=[dict(t=0, pose='sad')])]
    d['bursts'] = [sparkle(0.3, [0.3, 4.5, -8.6], '#7fc8ff', 6, 0.07, 0.3, 0.8)]
    d['camera'] = dict(keys=CU('theo', d['T'], 200, dist=4.6, push_=1.0), handheld=0.08, focus='theo.Head')
    d['dirs'] = {'theo': '0>sob'}

    # ================= 21-23: the big door buried; only the tiny door left; Rex stuck; Zack, Kai, Mia (backwards)
    tdo = P('td', 'king/tiny_door_open', TINY)
    d = shot('ks01_buried', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    d['props'] = JB + rubble + [tdo, sign]
    d['camera'] = dict(keys=push(d['T'], (3.0, 4.4, -6.0), (6.25, 3.0, -17.0), 48, d=1.6), handheld=0.08)

    d = shot('ks02_tinydoor', SQ, 'night_town', lights=SQ_NIGHT + [dict(pos=[TINY[0], 3.0, TINY[2] + 2.5], color='#ffd34d', intensity=14, dist=8, accent=True)])
    d['props'] = JB + [tdo, sign]
    d['bursts'] = [gold(0.3, [TINY[0], 2.5, TINY[2] + 1.0], 18, 1.4, 0.12, 1.0)]
    d['camera'] = dict(keys=push(d['T'], (-1.5, 3.2, -6.5), (TINY[0], 2.6, TINY[2]), 46, d=2.2), handheld=0.06)

    def stuck(cid, t_in, lean_to=90, backwards=False, kick=True, T=2.0, scale=None):
        """A giant going into the tiny door (prone, head first; or backwards, bottom first) and getting stuck."""
        z_out = TINY[2] + 5.4
        if backwards:
            rot0, rot1 = (0, 180, 0), (-80, 180, 0)    # leaning back, bottom first
            p0, p1 = (TINY[0], 0, TINY[2] + 3.2), (TINY[0], 1.6, TINY[2] + 4.2)
        else:
            rot0, rot1 = (0, 180, 0), (lean_to, 0, 180)
            p0, p1 = (TINY[0], 0, z_out), (TINY[0], 1.5, z_out)
        pv = pivot('pv_' + cid, [(0, p0, rot0), (t_in, p0, rot0), (t_in + 0.45, p1, rot1), (T + 1, p1, rot1)])
        a = (ava if cid == 'ava' else kid)(cid, (0, 0, 0), 0, parent='pv_' + cid,
                                          poses=[dict(t=0, pose='reach_down'), dict(t=t_in + 0.45, pose='run' if kick else 'sit')])
        return pv, a

    d = shot('kt01_rexfirst', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    pv, a = stuck('rex', 0.5, 50, kick=False, T=d['T'])
    d['props'] = JB + [tdo, sign, pv]
    d['actors'] = [a]
    d['camera'] = dict(keys=push(d['T'], (4.0, 4.0, -5.0), (TINY[0], 3.0, TINY[2] + 2.0), 50, d=1.0), handheld=0.08)
    d['dirs'] = {'rex': '0>smirk_cool'}

    d = shot('kt02_stuck', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    pv, a = stuck('rex', -0.5, 90, kick=False, T=d['T'])
    d['props'] = JB + [tdo, sign, pv]
    d['actors'] = [a]
    d['bursts'] = [dust(0.05, [TINY[0], 3.6, TINY[2] + 0.8], 14, 1.2, 0.3, 0.8)]
    d['camera'] = dict(keys=push(d['T'], (3.0, 3.6, -9.0), (TINY[0], 2.6, TINY[2] + 3.0), 50, d=1.0), handheld=0.1, shake=[dict(t=0.05, amp=0.3, dur=0.4)])

    d = shot('kt03_kicking', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    pv, a = stuck('rex', -0.5, 90, kick=True, T=d['T'])
    d['props'] = JB + [tdo, sign, pv]
    d['actors'] = [a, kid('zack', (2.5, 0, -12.5), -120, poses=[dict(t=0, pose='facepalm')])]
    d['crowd'] = [dict(TOWN, faces=['squint_laugh', 'big_laugh', 'cringe'], poses=['stand', 'clap'], avoid=TOWN['avoid'] + [(6.0, -3.5, 4.0)])]
    d['camera'] = dict(keys=push(d['T'], (6.5, 4.6, -3.0), (TINY[0], 2.4, TINY[2] + 3.5), 50, d=1.2), handheld=0.1)
    d['dirs'] = {'zack': '0>cringe'}

    for nm, cid, bw in (('ku01_zack', 'zack', False), ('ku02_kai', 'kai', False), ('ku03_mia', 'mia', True)):
        d = shot(nm, SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
        pv, a = stuck(cid, 0.15, 90, backwards=bw, kick=not bw, T=d['T'])
        d['props'] = JB + [tdo, sign, pv]
        d['actors'] = [a]
        d['bursts'] = [dust(0.6, [TINY[0], 3.2, TINY[2] + 1.0], 12, 1.0, 0.3, 0.7)]
        d['camera'] = dict(keys=push(d['T'], (2.0 if bw else 3.5, 4.0, -6.5), (TINY[0], 2.8, TINY[2] + 2.5), 50, d=0.9), handheld=0.1,
                           shake=[dict(t=0.6, amp=0.25, dur=0.4)])
        d['dirs'] = {cid: '0>fired_up, tried>sweat_nervous' if not bw else '0>determined_grin, backwards>huge_shock'}

    d = shot('ku04_worse', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    pv, a = stuck('mia', -0.5, 90, backwards=True, kick=False, T=d['T'])
    d['props'] = JB + [tdo, sign, pv]
    d['actors'] = [a, kid('kai', (-0.2, 0, -12.0), -110, poses=[dict(t=0, pose='facepalm')]), kid('zack', (1.8, 0, -5.2), -130, poses=[dict(t=0, pose='shrug')])]
    d['camera'] = dict(keys=push(d['T'], (-1.0, 6.5, 4.0), (-5.5, 3.0, -14.0), 50, d=1.4), handheld=0.08)
    d['dirs'] = {'mia': '0>sob', 'kai': '0>cringe', 'zack': '0>skeptical'}

    # ================= 24: the whole town turned around and looked down at me (the hook, answered)
    lpv = (0.0, 0, 2.0)
    d = shot('kv01_turned', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    T = d['T']
    gs = []
    for cid, p in (('kai', (-5.0, 0, -4.0)), ('zack', (5.0, 0, -4.0)), ('ava', (-11.4, 0, -0.5)), ('mia', (11.4, 0, -0.5))):
        y0, y1 = 180, face_to(p, lpv)
        a = (ava if cid == 'ava' else kid)(p, y0) if cid == 'ava' else kid(cid, p, y0)
        a['move'] = [dict(t=-1, pos=list(p), rotY=y0), dict(t=0.25 + 0.12 * len(gs), pos=list(p), rotY=y0), dict(t=0.85 + 0.12 * len(gs), pos=list(p), rotY=y1), dict(t=99, pos=list(p), rotY=y1)]
        a['look'] = [dict(t=0, yaw=0, pitch=0), dict(t=1.0, yaw=0, pitch=-35)]
        gs.append(a)
    d['actors'] = [leo(lpv, 180, look=[dict(t=0, yaw=0, pitch=20)])] + gs
    d['props'] = JB + rubble + [tdo]
    d['camera'] = dict(keys=push(T, (2.0, 4.6, 12.0), (0, 6.0, -8.0), 52, d=1.4), handheld=0.08)
    d['dirs'] = {'leo': '0>sweat_nervous', 'kai': '0>sad, around>skeptical', 'zack': '0>sad, around>sparkle_eyes', 'ava': '0>teary, around>sparkle_eyes', 'mia': '0>teary, around>skeptical'}

    d = shot('kv02_lookdown', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True, hug=['leo', 'kai', 'zack', 'ava', 'mia', 'rex'])
    d['actors'] = hook_ring(lpv)
    d['actors'] = [a for a in d['actors'] if a['id'] != 'rex']
    d['props'] = JB
    d['camera'] = dict(keys=HOOK_CAM(d['T'], lpv, 3.0), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>sweat_nervous, me>gasp', 'kai': '0>sparkle_eyes', 'zack': '0>fired_up', 'ava': '0>sparkle_eyes', 'mia': '0>starry'}

    # ================= 25-26: inside, at the top: the gear, the crank, exactly short-kid height; the crown wall
    d = shot('kw01_top', TW, 'lair', lights=TW_B, pitch_ok=True)
    d['props'] = [P('gear', 'king/gear', GEAR), P('crank', 'king/crank', CRANK)]
    d['actors'] = [leo((40.0, 0, 6.0), 200, poses=[dict(t=0, pose='walk')], move=walkto((40.0, 0, 6.0), (37.5, 0, 0.0), 0.0, d['T'] + 0.3, 200), look=[dict(t=0, yaw=0, pitch=25)])]
    d['camera'] = dict(keys=push(d['T'], (42.0, 1.2, 8.5), (40.0, 8.0, -8.0), 54, d=1.6), handheld=0.08)
    d['dirs'] = {'leo': '0>huge_shock'}

    d = shot('kw02_crank', TW, 'lair', lights=TW_B, close=True, pitch_ok=True)
    d['props'] = [P('gear', 'king/gear', GEAR), P('crank', 'king/crank', CRANK)]
    d['bursts'] = [gold(0.2, [CRANK[0], CRANK[1] + 1.0, CRANK[2] + 1.6], 16, 0.8, 0.1, 0.9)]
    d['camera'] = dict(keys=push(d['T'], (CRANK[0] + 2.4, 3.6, CRANK[2] + 6.5), (CRANK[0], 2.9, CRANK[2]), 44, d=1.4), handheld=0.06)

    d = shot('kw03_height', TW, 'lair', lights=TW_B)
    d['props'] = [P('gear', 'king/gear', GEAR), P('crank', 'king/crank', CRANK)]
    d['actors'] = [leo(WORK, 180, look=[dict(t=0, yaw=0, pitch=-10)], poses=[dict(t=0, pose='stand'), dict(t=0.5, pose='hands_hips')])]
    d['camera'] = dict(keys=push(d['T'], (WORK[0] + 8.0, 3.0, WORK[2] + 3.0), (WORK[0], 2.8, WORK[2] - 1.4), 46, d=1.4), handheld=0.06)
    d['dirs'] = {'leo': '0>skeptical, height>determined_grin'}

    WALL = 30.2
    d = shot('kx01_crowns', TW, 'lair', lights=TW_B)
    T = d['T']
    d['props'] = [P('gear', 'king/gear', GEAR)]
    d['bursts'] = [sparkle(0.2 + 0.25 * i, [WALL + 0.5, y, z], '#ffd34d', 10, 0.08, 0.4, 0.6) for i, (y, z) in enumerate(((8.4, -5.4), (6.2, -2.0), (8.4, 1.4), (4.0, -5.4), (6.2, 4.8), (4.0, 1.4)))]
    d['camera'] = dict(keys=[cam(0, (WALL + 7.0, 6.6, -6.0), (WALL, 6.2, -4.0), 46), cam(T, (WALL + 7.0, 6.0, 3.0), (WALL, 5.6, 2.0), 46)], handheld=0.06)

    d = shot('kx02_sign', TW, 'lair', lights=TW_B, pitch_ok=True)
    d['actors'] = [leo((WALL + 6.0, 0, 0.0), -90, look=[dict(t=0, yaw=0, pitch=25)])]
    d['camera'] = dict(keys=push(d['T'], (WALL + 13.0, 3.0, 4.5), (WALL, 6.4, -0.5), 50, d=1.6), handheld=0.06)
    d['dirs'] = {'leo': '0>starry'}

    d = shot('kx03_hundred', TW, 'lair', lights=TW_B, close=True, pitch_ok=True)
    d['bursts'] = [sparkle(0.3, [WALL + 0.5, 8.4, -2.0], '#ffd34d', 14, 0.09, 0.5, 0.7), sparkle(0.8, [WALL + 0.5, 6.2, 1.4], '#ffd34d', 14, 0.09, 0.5, 0.7)]
    d['camera'] = dict(keys=push(d['T'], (WALL + 5.0, 7.6, -1.0), (WALL, 7.0, 0.0), 44, d=1.2, side=1.0), handheld=0.06)

    d = shot('kx04_empty', TW, 'lair', lights=TW_B + [dict(pos=[SLOT[0] + 1.2, SLOT[1], SLOT[2]], color='#ffd34d', intensity=10, dist=5, accent=True)], close=True, pitch_ok=True)
    d['bursts'] = [gold(0.2, [SLOT[0] + 0.4, SLOT[1] + 0.6, SLOT[2]], 14, 0.6, 0.09, 0.9)]
    d['camera'] = dict(keys=push(d['T'], (SLOT[0] + 4.5, 4.0, SLOT[2] - 0.5), SLOT, 40, d=1.6), handheld=0.05)

    # ================= 27-28: 11:59, grabbed the crank, it wouldn't move; monkey bars don't make you tall, they make you strong
    grip = [dict(t=0, pose='offer')]
    d = shot('ky01_1159', TW, 'lair', lights=TW_B)
    d['props'] = [P('gear', 'king/gear', GEAR), P('crank', 'king/crank', CRANK)]
    d['actors'] = [leo((WORK[0] + 3.0, 0, WORK[2] + 3.0), 225, poses=[dict(t=0, pose='walk')], move=walkto((WORK[0] + 3.0, 0, WORK[2] + 3.0), WORK, 0.0, 0.9, 225, 180))]
    d['camera'] = dict(keys=CU('leo', d['T'], 200, dist=5.4, push_=1.0), handheld=0.06, focus='leo.Head')
    d['dirs'] = {'leo': '0>determined'}

    d = shot('ky02_grab', TW, 'lair', lights=TW_B, close=True)
    d['props'] = [P('gear', 'king/gear', GEAR), P('crank', 'king/crank', CRANK)]
    d['actors'] = [leo(WORK, 180, poses=[dict(t=0, pose='stand'), dict(t=0.2, pose='offer')])]
    d['camera'] = dict(keys=CU('leo', d['T'], 200, dist=3.9, push_=0.6), handheld=0.08, focus='leo.Head')
    d['dirs'] = {'leo': '0>fired_up'}

    d = shot('ky03_wontmove', TW, 'lair', lights=TW_B, close=True)
    d['props'] = [P('gear', 'king/gear', GEAR), P('crank', 'king/crank', CRANK)]
    d['actors'] = [leo(WORK, 180, poses=grip)]
    d['camera'] = dict(keys=CU('leo', d['T'], 205, dist=3.9, push_=0.5), handheld=0.14, shake=[dict(t=0.1, amp=0.15, dur=0.5)], focus='leo.Head')
    d['dirs'] = {'leo': '0>gritted'}

    # flashback: the monkey bars (day) ... it makes you strong (back inside, fired up)
    d = shot('kz01_bars', SQ, 'sunny_day', cont={'keep': True})
    d['props'] = [P('mb', 'king/monkey_bars', MB), bell()]
    d['actors'] = [leo(mb_l, 0, poses=[dict(t=0, pose='hang_two')])]
    d['camera'] = dict(keys=push(d['T'], (12.0, 4.6, 17.0), (12.0, 4.6, 2.0), 50, d=2.0), handheld=0.08)
    d['dirs'] = {'leo': '0>gritted'}

    d = shot('kz02_tall', SQ, 'sunny_day', cont={'keep': True}, close=True)
    d['props'] = [P('mb', 'king/monkey_bars', MB), bell()]
    d['actors'] = [leo(mb_l, 0, poses=[dict(t=0, pose='hang_two')])]
    d['bursts'] = [sparkle(0.4, [12.0, 6.6, 2.4], '#ffd34d', 14, 0.1, 0.8, 0.8)]
    d['camera'] = dict(keys=CU('leo', d['T'], -10, dist=5.4, push_=0.8, dy=0.2), handheld=0.08, focus='leo.Head')
    d['dirs'] = {'leo': '0>gritted, tall>fired_up'}

    d = shot('kz03_strong', TW, 'lair', lights=TW_B, close=True)
    d['props'] = [P('gear', 'king/gear', GEAR), P('crank', 'king/crank', CRANK)]
    d['actors'] = [leo(WORK, 180, poses=grip, glow=[dict(t=0, v=0), dict(t=0.4, v=0.35)], glowColor='#ffc23a')]
    d['bursts'] = [gold(0.35, [WORK[0], 4.6, WORK[2] - 0.6], 26, 1.4, 0.12, 0.9)]
    d['camera'] = dict(keys=CU('leo', d['T'], 195, dist=3.9, push_=0.8), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>fired_up'}

    # ================= 29: I locked in (HUSS x3): it turned; the bell swung straight; midnight: DONG
    d = shot('kA01_locked', TW, 'lair', lights=TW_B, close=True)
    T = d['T']
    ts = R(d, 'in', 29) + 0.15   # the HUSS starts here
    d['props'] = [P('gear', 'king/gear', GEAR), keyed('crank', 'king/crank', [(0, CRANK, (0, 0, 0)), (ts, CRANK, (0, 0, 0)), (T, CRANK, (0, 0, -40))])]
    d['actors'] = [leo(WORK, 180, poses=grip, glow=[dict(t=0, v=0.35), dict(t=ts, v=0.7)], glowColor='#ffc23a')]
    d['bursts'] = [gold(ts, [WORK[0], 3.6, WORK[2] - 1.5], 30, 1.4, 0.14, 0.8), gold(ts + 0.25, [WORK[0], 3.6, WORK[2] - 1.5], 30, 1.4, 0.14, 0.8),
                   gold(ts + 0.5, [WORK[0], 3.6, WORK[2] - 1.5], 30, 1.4, 0.14, 0.8)]
    d['camera'] = dict(keys=CU('leo', T, 200, dist=4.0, push_=0.9), handheld=0.15, shake=[dict(t=ts, amp=0.3, dur=0.3), dict(t=ts + 0.25, amp=0.3, dur=0.3), dict(t=ts + 0.5, amp=0.3, dur=0.3)], focus='leo.Head')
    d['dirs'] = {'leo': '0>fired_up, in>rage'}

    d = shot('kA02_turned', TW, 'lair', lights=TW_B, pitch_ok=True)
    T = d['T']
    d['props'] = [keyed('gear', 'king/gear', [(0, GEAR, (0, 0, 0)), (T, GEAR, (0, 0, 30))]), keyed('crank', 'king/crank', [(0, CRANK, (0, 0, -40)), (T, CRANK, (0, 0, -260))])]
    d['actors'] = [leo(WORK, 180, poses=grip, glow=[dict(t=0, v=0.6)], glowColor='#ffc23a')]
    d['bursts'] = [gold(0.1, [GEAR[0], GEAR[1], GEAR[2] + 1.5], 34, 4.0, 0.16, 1.0)]
    d['camera'] = dict(keys=push(T, (WORK[0] + 9.0, 2.6, WORK[2] + 7.0), (37.5, 5.6, -7.0), 52, d=1.2), handheld=0.08)
    d['dirs'] = {'leo': '0>rage, turned>fired_up'}

    d = shot('kA03_swung', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = [bell([(0, (0, 0, JAM)), (0.5, (0, 0, -6)), (0.85, (0, 0, 3)), (T, (0, 0, 0))]),
                  crack_keys([(0, JAM), (0.5, -6), (0.85, 3), (T, 0)]), *rubble, *clock(59)]
    d['crowd'] = [dict(TOWN, faces=['huge_shock', 'sparkle_eyes'])]
    d['camera'] = dict(keys=push(T, (1.5, 5.5, -11.0), (0, 8.0, -21.0), 48, d=1.0), handheld=0.08, focus=[0, 7.5, -21.5])

    d = shot('kA04_dong', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    T = d['T']
    tb = R(d, 'dong', 29)
    d['props'] = [bell(bonk(tb, 26)), keyed('crk', 'king/bell_crack', [(0, (0, -200, 0), (0, 0, 0)), (T, (0, -200, 0), (0, 0, 0))]),
                  keyed('cmin', 'king/clock_min', [(0, (0, 19.0, -18.25), (0, 0, 6)), (tb - 0.1, (0, 19.0, -18.25), (0, 0, 6)), (tb, (0, 19.0, -18.25), (0, 0, 0)), (T, (0, 19.0, -18.25), (0, 0, 0))]),
                  P('chr', 'king/clock_hr', (0, 19.0, -18.2), (0, 0, 0)), *rubble]
    d['bursts'] = [gold(tb, [0, 7.4, -20.6], 60, 4.0, 0.24, 1.3), gold(tb + 0.1, [0, 19.0, -18.0], 40, 3.0, 0.2, 1.2)]
    d['camera'] = dict(keys=push(T, (0, 6.0, 4.0), (0, 13.0, -20.0), 52, d=2.0), handheld=0.1, shake=[dict(t=tb, amp=0.7, dur=0.8)])

    # ================= 30: gold sparkles rolled over town (the wave); Theo stretched: 5 ft, 6 ft, 6'3" (match cuts on the burst)
    FIXED = [P('bell', 'honey/bell', BELL, size=1.4), *rubble, *clock(0)]
    d = shot('kB01_wave', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = FIXED + [keyed('wave', 'king/gold_wave', [(0, (0, 0, -24.0), (0, 0, 0)), (T, (0, 0, 22.0), (0, 0, 0))]),
                          P('rush', 'sbx/gold_rush', (0, 0, 0), size=0.6)]
    d['crowd'] = [dict(TOWN, faces=['sparkle_eyes', 'yell_happy', 'starry'], poses=['cheer', 'cheer_one', 'clap'])]
    d['_crowd'] = 'sparkles>cheer'
    d['camera'] = dict(keys=push(T, (14.0, 16.0, 34.0), (0, 4.0, -6.0), 52, d=3.0, side=2.0), handheld=0.08)

    TG = (0.0, 0, -6.0)
    for nm, sc, pose in (('kB02_stretch', 1.0, 'power_up'), ('kB03_five', 1.2, 'power_up'), ('kB04_six', 1.42, 'power_up'), ('kB05_63', 1.7, 'cheer')):
        d = shot(nm, SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
        d['props'] = FIXED + [P('rush', 'sbx/gold_rush', (0, 0, 0), size=0.6)]
        d['actors'] = [kid('theo', TG, 0, s=sc, poses=[dict(t=0, pose=pose)], glow=[dict(t=0, v=0.5)], glowColor='#ffc23a', sparkle=[dict(t=0, v=1)], halo=[dict(t=0, v=0.8)],
                           look=[dict(t=0, yaw=0, pitch=15)])]
        d['bursts'] = [gold(0.0, [0, 3.0 * sc + 1.0, -5.0], 46, 2.6 * sc, 0.2, 0.9)]
        d['camera'] = dict(keys=push(d['T'], (0, 3.2, 14.0), (0, 6.6, -6.0), 52, d=0.5), handheld=0.08, shake=[dict(t=0.0, amp=0.35, dur=0.4)])
        d['dirs'] = {'theo': {1.0: '0>fired_up', 1.2: '0>huge_shock', 1.42: '0>sparkle_eyes', 1.7: '0>yell_happy'}[sc]}

    # ================= 31: the empty spot lit up: SHORT KING; a crown floated onto my head
    def plate(t):
        on = (SLOT[0] + 0.35, SLOT[1] - 0.25, SLOT[2])
        if t <= 0:
            return keyed('plate', 'king/nameplate', [(0, on, (0, 90, 0)), (9, on, (0, 90, 0))], size=0.6)
        off = (SLOT[0] + 0.15, -200, SLOT[2])
        return keyed('plate', 'king/nameplate', [(0, off, (0, 90, 0)), (t - 0.01, off, (0, 90, 0)), (t, on, (0, 90, 0)), (9, on, (0, 90, 0))], size=0.6)
    d = shot('kC01_lit', TW, 'lair', lights=TW_B, pitch_ok=True)
    tl = R(d, 'lit', 31)
    d['props'] = [plate(tl)]
    d['actors'] = [leo((WALL + 6.5, 0, 3.0), -100, look=[dict(t=0, yaw=0, pitch=12)])]
    d['bursts'] = [gold(tl, [SLOT[0] + 0.5, SLOT[1], SLOT[2]], 46, 1.6, 0.16, 1.1)]
    d['camera'] = dict(keys=push(d['T'], (WALL + 12.0, 3.0, 8.0), (WALL + 0.5, 4.0, 3.6), 50, d=1.4), handheld=0.06)
    d['dirs'] = {'leo': '0>gasp, lit>sparkle_eyes'}

    d = shot('kC02_name', TW, 'lair', lights=TW_B, close=True)
    d['props'] = [plate(0.0)]
    d['bursts'] = [sparkle(0.1, [SLOT[0] + 0.4, SLOT[1], SLOT[2]], '#ffd34d', 22, 0.1, 1.0, 0.8)]
    d['camera'] = dict(keys=push(d['T'], (SLOT[0] + 8.5, SLOT[1] + 0.2, SLOT[2]), (SLOT[0], SLOT[1] - 0.1, SLOT[2]), 40, d=1.2), handheld=0.05)

    LC = (WALL + 6.5, 0, 3.0)
    d = shot('kC03_crown', TW, 'lair', lights=TW_B, pitch_ok=True)
    T = d['T']
    land = T - 0.35
    head = (LC[0], 5.35, LC[2])
    d['props'] = [plate(0.0), keyed('crownf', 'king/crown', [(0, (SLOT[0] + 0.6, SLOT[1] + 1.0, SLOT[2]), (0, 0, 0)), (land * 0.5, (LC[0] - 2.0, 7.2, LC[2] + 0.4), (0, 180, 0)),
                                                              (land, head, (-8, 270, 0)), (T + 1, head, (-8, 270, 0))], size=0.95)]
    d['actors'] = [leo(LC, -100, look=[dict(t=0, yaw=0, pitch=30), dict(t=land, yaw=0, pitch=5)])]
    d['bursts'] = [gold(land, [LC[0], 5.6, LC[2]], 50, 1.8, 0.16, 1.1)]
    d['camera'] = dict(keys=push(T, (WALL + 2.0, 4.6, LC[2] + 3.5), (LC[0], 5.6, LC[2]), 50, d=0.8), handheld=0.06)
    d['dirs'] = {'leo': '0>starry, head>sparkle_eyes'}

    # ================= 32: Theo, the tallest kid in town; knelt down; "Still eye level." (square, after midnight)
    pLe = (0.6, 0, -11.4)   # Leo just came out of the tiny door
    pTh = (-1.5, 0, -3.0)
    d = shot('kD01_tallest', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    d['props'] = FIXED + [tdo]
    d['actors'] = [kid('theo', pTh, 15, s=1.75, poses=[dict(t=0, pose='cheer')], sparkle=[dict(t=0, v=0.6)]),
                   kid('kai', (5.9, 0, -0.5), -120, poses=[dict(t=0, pose='clap')]), kid('zack', (-7.0, 0, 2.5), 140, poses=[dict(t=0, pose='cheer_one')])]
    d['crowd'] = [dict(TOWN, faces=['yell_happy', 'sparkle_eyes'], poses=['cheer', 'clap'], avoid=[(-6, -6, 6), (2, 1, 5), (-1.5, -3.0, 6.5), (5.9, -0.5, 4.5), (-7.0, 2.5, 4.5), (1.5, 10.0, 5.0), (0.5, 4.5, 4.0)])]
    d['camera'] = dict(keys=push(d['T'], (2.0, 9.0, 12.0), (-1.5, 8.0, -3.0), 52, d=1.6), handheld=0.08, focus='theo.Head')
    d['dirs'] = {'theo': '0>yell_happy', 'kai': '0>big_laugh', 'zack': '0>yell_happy'}

    pTk = (-1.5, 0, -5.4)
    d = shot('kD02_knelt', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True, hug=['leo', 'theo'])
    d['props'] = FIXED + [tdo]
    d['actors'] = [kid('theo', pTk, 180, s=1.75, poses=[dict(t=0, pose='stand'), dict(t=0.35, pose='kneel_reach')], look=[dict(t=0, yaw=0, pitch=-30), dict(t=0.9, yaw=0, pitch=-5)]),
                   leo(pLe, 0, crown=True, look=[dict(t=0, yaw=0, pitch=-15)])]
    d['camera'] = dict(keys=push(d['T'], (3.4, 3.0, -16.0), (-1.5, 5.0, -5.4), 50, d=1.2), handheld=0.08)
    d['dirs'] = {'theo': '0>smile_small', 'leo': '0>gasp, knelt>grin'}

    d = shot('kD03_eye', SQ, 'night_town', lights=SQ_NIGHT, close=True, hug=['leo', 'theo'], talk=True, say=[('theo', 32, 'still', 32, 'level')])
    d['props'] = FIXED + [tdo]
    d['actors'] = [kid('theo', pTk, 180, s=1.75, poses=[dict(t=0, pose='kneel_reach')], look=[dict(t=0, yaw=0, pitch=-5)]), leo(pLe, 0, crown=True)]
    d['camera'] = dict(keys=push(d['T'], (7.0, 4.0, -2.0), (0.6, 3.6, -11.4), 46, d=1.2), handheld=0.06)
    d['dirs'] = {'theo': '0>grin', 'leo': '0>big_laugh'}

    # ================= 33: Rex, still stuck in the door (head out), saw my crown: "Short King." He bowed. Kind of.
    def rex_out(bow=None, T=2.0):
        """Rex stuck in the tiny door the other way round: head and shoulders out, belly down, the rest inside the wall."""
        base = (TINY[0], 1.0, TINY[2] - 6.5)
        ks = [(0, base, (72, 0, 0)), (T + 1, base, (72, 0, 0))]
        if bow:
            ks = [(0, base, (72, 0, 0)), (bow, base, (72, 0, 0)), (bow + 0.3, base, (92, 0, 0)), (bow + 0.7, base, (78, 0, 0)), (T + 1, base, (78, 0, 0))]
        return pivot('pv_rex', ks), kid('rex', (0, 0, 0), 0, parent='pv_rex', poses=[dict(t=0, pose='reach_down')], look=[dict(t=0, yaw=0, pitch=-60)])

    d = shot('kE01_rex', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    pv, a = rex_out(T=d['T'])
    d['props'] = FIXED + [tdo, sign, pv]
    d['actors'] = [a]
    d['camera'] = dict(keys=push(d['T'], (-1.0, 2.4, -6.0), (TINY[0], 2.2, TINY[2] + 2.0), 48, d=1.0), handheld=0.08)
    d['dirs'] = {'rex': '0>sob'}

    d = shot('kE02_shortking', SQ, 'night_town', lights=SQ_NIGHT, close=True, pitch_ok=True, talk=True, say=[('rex', 33, 'short', 33, 'king')])
    pv, a = rex_out(T=d['T'])
    d['props'] = FIXED + [tdo, sign, pv]
    d['actors'] = [a]
    d['camera'] = dict(keys=push(d['T'], (TINY[0] + 1.0, 4.6, -10.5), (TINY[0], 3.6, -16.4), 42, d=1.0), handheld=0.08, focus='rex.Head')
    d['dirs'] = {'rex': '0>huge_shock, short>sparkle_eyes'}

    d = shot('kE03_bowed', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    pv, a = rex_out(bow=R(d, 'bowed', 33) - 0.1, T=d['T'])
    d['props'] = FIXED + [tdo, sign, pv]
    d['actors'] = [a, leo((TINY[0] + 1.5, 0, TINY[2] + 11.5), 190, crown=True, look=[dict(t=0, yaw=0, pitch=-15)])]
    d['camera'] = dict(keys=push(d['T'], (3.5, 3.4, -4.0), (TINY[0], 2.4, TINY[2] + 4.0), 50, d=1.0), handheld=0.08)
    d['dirs'] = {'rex': '0>blush_shy', 'leo': '0>smirk_cool'}

    # ================= 34: Then Ava walked over. Looked at the crown. "Okay. Short kings are kind of cool." +1000 aura
    pLa = (-2.0, 0, 3.0)
    av0, av1 = (8.0, 0, -2.0), (3.2, 0, 1.0)
    d = shot('kF01_ava', SQ, 'night_town', lights=SQ_NIGHT, pitch_ok=True)
    T = d['T']
    d['props'] = FIXED
    d['actors'] = [ava(av0, 240, poses=[dict(t=0, pose='walk')], move=walkto(av0, av1, 0.0, T - 0.1, 240, 250)), leo(pLa, 90, crown=True, look=[dict(t=0, yaw=0, pitch=20)])]
    d['crowd'] = [dict(TOWN, avoid=[(0, 1, 9), (8.0, -2.0, 5.0), (6.0, -1.0, 4.0)])]
    d['camera'] = dict(keys=push(T, (-1.0, 3.0, 17.0), (2.0, 5.6, 0.0), 50, d=1.4), handheld=0.08)
    d['dirs'] = {'ava': '0>chill_smirk', 'leo': '0>sweat_nervous'}

    d = shot('kF02_crown', SQ, 'night_town', lights=SQ_NIGHT, close=True, pitch_ok=True)
    d['props'] = FIXED
    d['actors'] = [ava(av1, 250, look=[dict(t=0, yaw=0, pitch=-35)])]
    d['camera'] = dict(keys=CU('ava', d['T'], 220, dist=7.2, push_=1.0, pitch=-10), handheld=0.08, focus='ava.Head')
    d['dirs'] = {'ava': '0>skeptical'}

    d = shot('kF03_okay', SQ, 'night_town', lights=SQ_NIGHT, close=True, pitch_ok=True, talk=True, say=[('ava', 34, 'okay', 34, 'cool')])
    d['props'] = FIXED
    d['actors'] = [ava(av1, 250, look=[dict(t=0, yaw=0, pitch=-30)])]
    d['camera'] = dict(keys=CU('ava', d['T'], 240, dist=6.6, push_=0.9, pitch=-10), handheld=0.08, focus='ava.Head')
    d['dirs'] = {'ava': '0>skeptical, short>blush_shy'}

    d = shot('kF04_plus', SQ, 'night_town', lights=SQ_NIGHT, close=True)
    d['props'] = FIXED
    d['actors'] = [leo(pLa, 90, crown=True, look=[dict(t=0, yaw=0, pitch=22)], poses=[dict(t=0, pose='stand'), dict(t=0.25, pose='fist_up')])]
    d['bursts'] = [gold(0.1, [pLa[0], 5.8, pLa[2]], 40, 1.8, 0.16, 1.0)]
    d['camera'] = dict(keys=CU('leo', d['T'], 60, dist=6.4, push_=1.2), handheld=0.1, focus='leo.Head')
    d['dirs'] = {'leo': '0>sparkle_eyes, aura>yell_happy'}

    # ================= 35: That night, Mom checked the doorframe: the mark went up half an inch. It was the crown.
    chalk2 = P('chalk', 'king/chalk_up', (JAMB[0], DK + 1.0, JAMB[2]))
    d = shot('kG01_mom', ST, 'night_town', lights=ST_NIGHT, hug=['leo', 'mom'])
    d['props'] = [chalk2]
    d['actors'] = [leo(pL, 0, crown=True, look=[dict(t=0, yaw=0, pitch=10)]), kid('mom', pm, -85, poses=[dict(t=0, pose='stand'), dict(t=0.5, pose='offer')], look=[dict(t=0, yaw=0, pitch=-30)])]
    d['camera'] = dict(keys=push(d['T'], (-4.5, 6.8, 14.5), (2.5, 7.0, -3.8), 50, d=1.2), handheld=0.08)
    d['dirs'] = {'leo': '0>grin', 'mom': '0>smile_small'}

    d = shot('kG02_up', ST, 'night_town', lights=ST_NIGHT, close=True, hug=['leo', 'mom'])
    d['props'] = [chalk2]
    d['actors'] = [leo(pL, 0, crown=True), kid('mom', pm, -85, poses=[dict(t=0, pose='offer')], look=[dict(t=0, yaw=0, pitch=-30)])]
    d['bursts'] = [gold(R(d, 'up', 35), [JAMB[0], DK + 4.98, JAMB[2] + 0.1], 18, 0.4, 0.08, 0.8)]
    d['camera'] = dict(keys=push(d['T'], (0.6, 5.6, 1.2), (JAMB[0], 5.5, JAMB[2]), 42, d=0.9), handheld=0.08)
    d['dirs'] = {'leo': '0>sparkle_eyes'}

    d = shot('kG03_crown', ST, 'night_town', lights=ST_NIGHT, close=True, hug=['leo', 'mom'])
    d['props'] = [chalk2]
    d['actors'] = [leo(pL, 0, crown=True, look=[dict(t=0, yaw=0, pitch=10)]), kid('mom', pm, -85, poses=[dict(t=0, pose='facepalm')])]
    d['camera'] = dict(keys=CU('leo', d['T'], -15, dist=5.2, dy=0.6, push_=0.9), handheld=0.08, focus='leo.Head')
    d['dirs'] = {'leo': '0>smirk_cool, crown>squint_laugh'}

    # ================= 36-37: somebody has to stay short; new kids ask about the crown; "I just tell them" -> the hook
    d = shot('kH01_stay', SQ, 'sunny_day', cont={'break': True})
    T = d['T']
    w0, w1 = (-3.0, 0, -6.0), (-1.0, 0, 0.0)
    d['props'] = [bell(), *clock(30)]
    d['actors'] = [leo(w0, 20, crown=True, poses=[dict(t=0, pose='walk')], move=walkto(w0, w1, 0.0, T, 20)),
                   kid('zack', (-8.0, 0, 0.0), 120, look=[dict(t=0, yaw=0, pitch=-25)]), kid('kai', (5.5, 0, -3.0), -110, look=[dict(t=0, yaw=0, pitch=-25)])]
    d['camera'] = dict(keys=[cam(0, (-2.0, 3.4, 9.0), (-3.0, 4.4, -6.0), 50), cam(T, (-0.4, 3.4, 13.5), (-1.0, 4.4, 0.0), 50)], handheld=0.08, focus='leo.Head')
    d['dirs'] = {'leo': '0>smile_small', 'zack': '0>smile_small', 'kai': '0>chill_smirk'}

    d = shot('kH02_grows', SQ, 'sunny_day', pitch_ok=True)
    d['props'] = [bell([(0, (0, 0, 0)), (0.7, (0, 0, 6)), (1.4, (0, 0, -5)), (2.1, (0, 0, 3))]), *clock(30)]
    d['crowd'] = [crowd(31, 14, (-16, -10, 16, 14), (0, -22), ['stand', 'walk', 'cheer_one', 'pockets'], ['happy', 'grin'], avoid=[(0, 2, 5)])]
    d['bursts'] = [gold(0.3, [0, 7.0, -21.0], 20, 2.0, 0.12, 1.2)]
    d['camera'] = dict(keys=push(d['T'], (10.0, 14.0, 34.0), (0, 9.0, -14.0), 52, d=3.0), handheld=0.06)

    # the last shot ends on the hook framing (same place, same camera) so the loop cut back to ka01 is a match cut
    lp = (0.0, 0.0, 2.0)
    kids = []
    for i, (dx, dz) in enumerate(((-3.4, 4.6), (2.9, -3.2), (3.4, 4.6))):
        p = (lp[0] + dx, 0, lp[2] + dz)
        kids.append(dict(id=f'nk{i}', asset=BODIES[(i * 5 + 2) % len(BODIES)], pos=list(p), rotY=face_to(p, lp), scale=0.74,
                         poses=[dict(t=0, pose='look_up' if i != 1 else 'stand')], look=[dict(t=0, yaw=0, pitch=25)], blink=True, idle=1.0, phase=0.2 * i))
    d = shot('kI01_newkids', SQ, 'sunny_day')
    d['props'] = [bell()]
    d['actors'] = [leo(lp, 0, crown=True, poses=[dict(t=0, pose='stand'), dict(t=0.6, pose='hands_hips')], look=[dict(t=0, yaw=0, pitch=-12)])] + kids
    d['camera'] = dict(keys=push(d['T'], (-1.0, 3.6, 18.0), (0, 3.6, 3.0), 48, d=1.2), handheld=0.06, focus='leo.Head')
    d['dirs'] = {'leo': '0>smile_small, why>chill_smirk', 'nk0': '0>starry', 'nk1': '0>sparkle_eyes', 'nk2': '0>gasp'}

    d = shot('kI02_tell', SQ, 'sunny_day', pitch_ok=True, talk='narr')
    T = d['T']
    hc = HOOK_CAM(T, lp)
    d['props'] = [bell()]
    d['actors'] = [leo(lp, 0, crown=True, poses=[dict(t=0, pose='hands_hips')], look=[dict(t=0, yaw=0, pitch=-8), dict(t=T - 0.3, yaw=0, pitch=25)])] + kids
    # ends exactly where ka01 starts: hook camera key 0
    d['camera'] = dict(keys=[cam(0, (0.0, 3.0, 13.0), (0, 4.6, 2.0), 48), cam(d['dur'], hc[0]['pos'], hc[0]['target'], hc[0]['fov'], ease='inOutSine'),
                             cam(T, hc[0]['pos'], hc[0]['target'], hc[0]['fov'])], handheld=0.06, focus='leo.Head')
    d['dirs'] = {'leo': '0>smirk_cool, them>sparkle_eyes', 'nk0': '0>starry', 'nk1': '0>sparkle_eyes', 'nk2': '0>gasp'}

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
    if d.get('cont'):
        s['cont'] = d['cont']
    hug = d.get('hug') or []
    if hug:
        ids = [a['id'] for a in s.get('actors', [])]
        s['qc'] = dict(hug=[[x, y] for i, x in enumerate(hug) for y in hug[i + 1:] if x in ids and y in ids])
    if any(p['id'] == 'td' for p in s.get('props', [])) and any(a.get('parent') for a in s.get('actors', [])):
        d.setdefault('qc_ignore', []).append('prop_not_held')   # a giant in the tiny door: the door is beside his hands, not held
    if d.get('qc_ignore'):
        s.setdefault('qc', {})['ignore'] = list(d['qc_ignore'])
    spacing_check(d, s)
    nch = faces_and_talk(d, s)
    return s, nch





# ------------------------------------------------------------------ edit file
def ws_(word, line, k=0, dt=0.0):
    try:
        return round(wt(word, line, k) + dt, 3)
    except IndexError:
        return round(LINES[line]['start'] + dt, 3)


KEYWORDS = {'SHORT': '#ffcd40', 'KING': '#ffcd40', 'KING.': '#ffcd40', 'KINGS': '#ffcd40', 'AVA': '#ff9ad0', 'THEO': '#8fd8ff', "THEO'S": '#8fd8ff',
            'KAI': '#ff9a3a', 'REX': '#ff6a5a', 'ZACK': '#ff6a5a', 'MIA': '#7affc8', 'BELL': '#ffcd40', 'DONG': '#ffcd40', 'CRANK': '#ffcd40',
            'CROWN': '#ffcd40', 'CROWNS': '#ffcd40', 'GOLD': '#ffcd40', 'SIX': '#7affc8', 'FEET': '#7affc8', 'MIDNIGHT': '#c8b8ff', 'TINY': '#7affc8',
            'DOOR': '#7affc8', 'AURA': '#ff9ad0', 'LOCKED': '#ff6a5a', 'MILKS': '#ffffff', 'BRICKS': '#ff9a3a', 'BRICK': '#ff9a3a', 'COOKED': '#ff6a5a',
            'STRONG': '#ff6a5a', 'GROW': '#7affc8', 'GROWS': '#7affc8', 'TALL': '#7affc8', 'ELEVEN': '#c8b8ff', 'GEAR': '#ffcd40'}
WHIP_IN = {'kz01_bars', 'kz03_strong', 'kA03_swung'}   # the flashback in / out and the cut back to the bell (impacts)
HUSS = [(10.9, 12.05), (98.5, 99.5)]


def write_edit(rows, sets):
    fr = lambda t: round(round(t * FPS) / FPS, 4)  # noqa: E731
    shots = []
    for i, (name, t0, t1, *_) in enumerate(rows):
        s = dict(file=f'{name}.mp4', dur=round(fr(t1) - fr(t0), 4))
        if i and name in WHIP_IN:
            s['in'] = 'whip'
        elif i and sets[i] != sets[i - 1]:
            s['in'], s['frames'] = 'dissolve', 6     # location / time change: a short cross-fade (owner: smooth transitions)
        else:
            s['in'] = 'cut'
        shots.append(s)
    sfx = [dict(kind='chime', t=ws_('six', 0, dt=0.05), vol=0.4),
           dict(kind='ting', t=ws_('king', 1), vol=0.4),
           dict(kind='ting', t=ws_('ava', 1), vol=0.35),
           dict(kind='click', t=ws_('day', 2), vol=0.4), dict(kind='ting', t=ws_('longer', 2), vol=0.4),
           dict(kind='click', t=ws_('day', 3), vol=0.4), dict(kind='ting', t=ws_('zero', 3), vol=0.35),
           dict(kind='click', t=ws_('day', 4), vol=0.4), dict(kind='click', t=ws_('floor', 4), vol=0.6), dict(kind='ting', t=ws_('bump', 4), vol=0.4),
           dict(kind='click', t=ws_('tiptoes', 5, dt=0.2), vol=0.5), dict(kind='click', t=ws_('fall', 5, dt=0.1), vol=0.6),
           dict(kind='ting', t=ws_('minus', 5), vol=0.45),
           dict(kind='click', t=ws_('down', 6), vol=0.4),
           dict(kind='click', t=ws_('kai', 7, dt=-0.05), vol=0.7), dict(kind='chime', t=ws_('seven', 7), vol=0.4),
           dict(kind='chime', t=ws_('dong', 8), vol=0.6),
           dict(kind='ting', t=ws_('tiny', 9), vol=0.4),
           dict(kind='ting', t=ws_('eleven', 14), vol=0.4),
           dict(kind='chime', t=ws_('dong', 15), vol=0.65),
           dict(kind='click', t=ws_('cracked', 16), vol=0.8),
           *[dict(kind='click', t=round(ws_('bricks', 16) + 0.14 * k, 3), vol=0.5) for k in range(5)],
           dict(kind='click', t=ws_('sideways', 16), vol=0.6),
           dict(kind='click', t=ws_('brick', 18), vol=0.5),
           dict(kind='click', t=ws_('stuck', 22), vol=0.55),
           dict(kind='click', t=ws_('worse', 23), vol=0.45),
           dict(kind='ting', t=ws_('me', 24), vol=0.45),
           dict(kind='chime', t=ws_('crowns', 26), vol=0.45), dict(kind='ting', t=ws_('empty', 26), vol=0.4),
           dict(kind='ting', t=ws_('eleven', 27), vol=0.4), dict(kind='click', t=ws_('move', 27), vol=0.5),
           dict(kind='click', t=ws_('straight', 29), vol=0.6),
           dict(kind='chime', t=ws_('dong', 29), vol=0.75),
           dict(kind='chime', t=ws_('sparkles', 30), vol=0.5),
           dict(kind='ting', t=ws_('five', 30), vol=0.4), dict(kind='ting', t=ws_('six', 30), vol=0.45), dict(kind='ting', t=ws_('six', 30, 1), vol=0.5),
           dict(kind='chime', t=ws_('lit', 31), vol=0.55), dict(kind='chime', t=ws_('head', 31), vol=0.6),
           dict(kind='ting', t=ws_('knelt', 32), vol=0.4),
           dict(kind='ting', t=ws_('bowed', 33), vol=0.4),
           dict(kind='chime', t=ws_('plus', 34), vol=0.55),
           dict(kind='ting', t=ws_('up', 35), vol=0.45),
           dict(kind='ting', t=ws_('crown', 37), vol=0.4)]
    for s_ in sfx:
        assert not any(a <= s_['t'] <= b for a, b in HUSS), s_
    lab = lambda t0, t1, txt, col='#ffffff', size=92: dict(t0=round(t0, 2), t1=round(t1, 2), y=0.16, lines=[dict(text=txt, size=size, color=col)])  # noqa: E731
    cards = [lab(11.2, 11.95, 'HUSS x3', '#ff9a3a', 100),
             lab(ws_('day', 2, dt=-0.05), ws_('bars', 2, dt=0.2), 'DAY 1'),
             lab(ws_('day', 3, dt=-0.05), ws_('milks', 3, dt=0.2), 'DAY 2'),
             lab(ws_('day', 4, dt=-0.05), ws_('up', 4, dt=0.2), 'DAY 3'),
             lab(ws_('minus', 5, dt=-0.05), ws_('mom', 6, dt=-0.12), '-1000 AURA', '#ff5a5a', 100),
             lab(ws_('eleven', 14, dt=-0.05), ws_('town', 14, dt=0.2), '11:50 PM'),
             lab(ws_('eleven', 27, dt=-0.05), ws_('crank', 27, dt=0.2), '11:59 PM'),
             lab(98.75, 99.45, 'HUSS x3', '#ff9a3a', 100),
             lab(ws_('plus', 34, dt=-0.05), ws_('that', 35, dt=-0.12), '+1000 AURA', '#ffcd40', 100),
             lab(ws_('ask', 37, dt=-0.1), ws_('ask', 37, dt=0.9), '\U0001F4CF or \U0001F451?', '#ffffff', 110)]   # owner: either/or beat over the crown shot
    E = dict(name='king', fps=FPS, size=[1080, 1920], lines=[L['text'] for _, L in sorted(LINES.items())],
             voice=dict(segments=[[0.0, END]]), shots=shots, tail=TAIL, sfx=sfx,
             music=dict(volume=0.16, start=0), captions=dict(y=0.6, size=104, colors=KEYWORDS), cards=cards)
    json.dump(E, open(f'{RENDER}/shots/edit_king.json', 'w'), indent=1)
    print('edit: total', round(sum(s['dur'] for s in shots) + TAIL, 3), 's,', len(shots), 'shots,', len(sfx), 'sfx,',
          sum(1 for s in shots if s['in'] == 'dissolve'), 'dissolves,', sum(1 for s in shots if s['in'] == 'whip'), 'whips')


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
        sets.append((d['set'], d['light'], (d.get('cont') or {}).get('keep', False)))
    for r in rows:
        print(f'{r[0]:18s} {r[1]:7.2f}-{r[2]:7.2f} {r[3]:5.2f}s {r[4]:16s} {r[5]:11s} {r[6]}')
        if r[3] < 0.5 or r[3] > 2.6:
            print('   ! shot length', r[3])
    assert all(abs(a[2] - b[1]) < 1e-6 for a, b in zip(rows, rows[1:])), 'gap/overlap between shots'
    print('shots', len(rows), 'span', round(tot, 2), 'frames', sum(round((r[3] + HANDLE) * FPS) for r in rows) + round(TAIL * FPS), 'lead face changes', NCH)
    print('mouth moves in', len(set(n for n, _ in TALKED)), 'shots:', sorted(set(TALKED)))
    pass  # (timing.json: scratch only)
    if '--no-edit' not in sys.argv:
        write_edit(rows, sets)
