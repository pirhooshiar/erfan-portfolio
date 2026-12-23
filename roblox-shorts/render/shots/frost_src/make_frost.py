"""In This Town, If You Shiver, the Frost Man Hears You: shot generator -> roblox-shorts/render/shots/frost/*.json + shots/edit_frost.json.

Regenerate (from roblox-shorts/render): python3 shots/frost_src/make_frost.py && python3 continuity.py shots/frost --write
(then python3 qc_check.py shots/frost). fw.json here = the Scribe words of the approved narration (102.9 s) aligned to
the script lines of studio/scripts/2026-12-22/hit_scripts_v1.md, Script B.

Built like Short King (shots/king_src/make_king.py: same faces / feet / camera / edit code). Cast: the narrator "I" is
cast v2 Kai (never named; in his big black puffer with orange stripes, then in his tee after he gives it away), Theo (the
new kid, a thin beach jacket; later in Kai's puffer), Grandpa (no jacket: rolled-up flannel, frost in his eyebrows at the
end), Theo's mom, the mailman in four stacked jackets, Pickles the dog in two puffers, townsfolk in big puffers, and one
fan-art cameo in the background (a kid in an orange parka with the hood pulled shut, doing side quests). The Frost Man is
a gentle snow giant (assets/frost/frost_man, taller than the church, frozen-lake eyes).
Places (reused + re-dressed): house/street (Kai's house at the top, the bus stop at the bottom by the church),
sbx/square (the town square: the big heater, the school yard), ggd/room (Kai's bedroom: the hook window).
Owner rules: hook frame (0-1.3 s: the Frost Man's face at the frosted window, one icy eye, slow push-in, "SHIVER");
the last shot ends on the hook camera (loop); cuts every ~1-1.5 s; mouths move on 4 shots only; a body width of air
between characters; whips / shakes on impacts (Crunch, the blow, the white-out); a dissolve at location changes.
Shot names start with 'w' (no clash with other episodes' bakes).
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
OUT = f'{RENDER}/shots/frost'
W = json.load(open(f'{HERE}/fw.json'))
WORDS = [w for w in W['words'] if w.get('type', 'word') == 'word']
LINES = {l['line']: l for l in W['lines']}
IDX = {**json.load(open(f'{RENDER}/assets/cast/index.json')), **json.load(open(f'{RENDER}/assets/cast/v2/index.json')),
       **json.load(open(f'{RENDER}/assets/frost/cast.json'))}
BODIES = [f'cast/crowd_{i:02d}' for i in range(1, 13) if i not in (1, 11)]  # no headphones (owner)
TOWN = ['town_a', 'town_b', 'town_c', 'theo_mom_puffer']
FPS = 30
HANDLE = 0.3
END = 102.948
TAIL = 0.0           # the last line runs straight back into "In this town" (loop)
KID_H = 4.0

ST, SQ, RM = 'house/street', 'sbx/square', 'ggd/room'
SLOPE, TOP_Z, BOT_Z = 0.16, 14.0, 200.0
BLACK = '^(J_sb_bulb|J_hs_bulb_warm|J_hs_winlit|J_p4_bulb|Over\\d+B|ChBellOpen|PathLampB)'   # the blackout: every bulb gone
IGLOO = (-9.0, 0.0, 2.5)        # Grandpa's igloo in Kai's front yard (entrance toward +z)
BUS = (9.5, 204.0)              # the bus stop (x, z), on the flat plaza at the bottom (faces -x, toward the road)
Y0 = -29.76                     # plaza height
FM_SIZE = 1.5
FM_PLAZA = (0.0, 224.0)         # where the Frost Man stops, between the bus stop and the church
THEO_B = (4.6, 207.0)           # Theo sitting in the snow at the bus stop
KAI_B = (0.4, 202.4)            # Kai beside him
WIN = (-4.0, 6.6, -9.0)         # Kai's bedroom window (ggd/room)
EYE = (-2.75, 7.95)             # the upper-right window pane centre (clear of the mullions)
FH_EYE = (EYE[0] - 2.7, EYE[1] - 0.6, -15.4)   # frost_head centre so one eye (x +2.7) fills that pane
DOMES = [(-10.0, 36.0), (10.0, 58.0), (-11.0, 84.0), (9.0, 110.0), (-10.0, 136.0), (11.0, 160.0), (-9.0, 182.0), (-14.0, 22.0), (14.0, 8.0)]
FLASH_ON = dict(asset='frost/flashlight', on='RightArm', offset=[0, -2.0, 0.35], rot=[0, 0, 0])
BEAM_ON = dict(asset='frost/beam', on='RightArm', offset=[0, -2.0, 1.3], rot=[-90, 0, 0])
LETTER = dict(asset='frost/letter', on='Head', offset=[0, -0.35, 0.95], rot=[0, 0, 0])
BROWS = dict(asset='frost/brow_frost', on='Head', offset=[0, 0.98, 0.9], rot=[0, 0, 0], size=0.7)


def road_y(z):
    return round(-SLOPE * (min(max(z, TOP_Z), BOT_Z) - TOP_Z), 3)


def at(x, z, dy=0.0):
    return (x, round(road_y(z) + dy, 3), z)


def wt(word, line, k=0):
    word = re.sub(r'[^a-z0-9]', '', word.lower())
    ws = [w for w in WORDS if w['line'] == line and re.sub(r'[^a-z0-9]', '', w['text'].lower()) == word]
    return ws[k]['start']


def c(word, line, k=0, dt=-0.08):
    return round(wt(word, line, k) + dt, 3)


CUTS = [
    # 0: the hook frame; Kai in bed holding still
    ('wa01_hook', 0.0), ('wa02_hears', c('the', 0)),
    # 1: taller than the church, made of snow, freezes solid
    ('wa03_church', c("he's", 1)), ('wa04_snow', c("he's", 1, 1)), ('wa05_whoever', c('and', 1)), ('wa06_solid', c('he', 1, 1)),
    # 2: nobody has seen him in fifty years; the biggest jackets
    ('wb01_nobody', c('nobody', 2)), ('wb02_everybody', c('but', 2)), ('wb03_biggest', c('biggest', 2)),
    # 3: the mailman
    ('wb04_mailman', c('the', 3)), ('wb05_arms', c("can't", 3)), ('wb06_teeth', c('he', 3, 1)),
    # 4: babies, dogs, Pickles walking backwards
    ('wb07_babies', c('babies', 4)), ('wb08_dogs', c('dogs', 4)), ('wb09_pickles', c('my', 4)), ('wb10_backwards', c('can', 4)),
    # 5-7: Grandpa, no jacket; the igloo; "Ice is warmer than you think"; nobody believes him
    ('wc01_only', c('the', 5)), ('wc02_grandpa', c('is', 5)), ('wc03_igloo', c('he', 6)), ('wc04_sleeps', c('and', 6)),
    ('wc05_ice', c('he', 6, 1)), ('wc06_nobody', c('nobody', 7)),
    # 8-10: Theo moves in; the thin jacket; Popsicle
    ('wd01_newkid', c('then', 8)), ('wd02_theo', c('theo', 8)), ('wd04_thin', c('he', 9)),
    ('wd05_beach', c('the', 9)), ('we01_popsicle', c('kids', 10)), ('we02_laugh', c('i', 10)), ('we03_stop', c('but', 10)),
    # 11-12: the Long Night; the heater broke; every light went out; the hill
    ('wf01_long', c('then', 11)), ('wf02_coldest', c('the', 11, 1)), ('wf03_sunset', c('and', 11)), ('wf04_broke', c('the', 11, 3)),
    ('wf05_lights', c('every', 12)), ('wf06_hill', c('and', 12)),
    # 13-14: Crunch x3; the Frost Man was walking
    ('wg01_crunch', c('crunch', 13)), ('wg02_crunch', c('crunch', 13, 1)), ('wg03_crunch', c('crunch', 13, 2)), ('wg04_walking', c('the', 14)),
    # 15-16: Theo's mom at the door; the bus stop at the end of the street; the footsteps
    ('wh01_banged', c('then', 15)), ('wh02_mom', c('it', 15)), ('wh03_never', c('theo', 15)),
    ('wh04_busstop', c('the', 16)), ('wh05_footsteps', c('right', 16)),
    # 17-18: flashlight, ran; Theo in the snow, hugging his knees, teeth clicking
    ('wi01_grabbed', c('i', 17)), ('wi02_ran', c('and', 17)), ('wi03_theo', c('theo', 18)), ('wi03b_knees', c('hugging', 18)), ('wi04_teeth', c('teeth', 18)), ('wi05_trying', c('he', 18)),
    # 19-20: Crunch; the shadow; the jacket
    ('wj01_crunch', c('crunch', 19)), ('wj02_shadow', c('shadow', 19)), ('wj03_took', c('i', 20)), ('wj04_wrapped', c('and', 20)), ('wj05_here', c('here', 20)),
    # 21-22: he stopped shaking, I started; big loud shivers
    ('wk01_stopped', c('he', 21)), ('wk02_started', c('and', 21)), ('wk03_shivers', c('big', 22)), ('wk04_hide', c('the', 22)),
    # 23-24: he turned, bent down, two eyes like frozen lakes; a deep breath, he blew, white
    ('wl01_turned', c('the', 23)), ('wl02_bent', c('he', 23)), ('wl03_face', c('his', 23)), ('wl04_eyes', c('two', 23)),
    ('wl05_breath', c('he', 24)), ('wl06_blew', c('he', 24, 1)),
    # 25-26: not cold; inside a dome of ice; warm; Grandpa was right
    ('wm01_frozen', c('i', 25)), ('wm02_notcold', c('but', 25)), ('wm03_inside', c('i', 26)), ('wm04_igloo', c('like', 26)),
    ('wm05_warm', c('and', 26)), ('wm06_right', c('grandpa', 26)), ('wm07_think', c('ice', 26, 1)),
    # 27-28: more domes up and down the street; fifty years; he was saving them
    ('wn01_through', c('through', 27)), ('wn02_domes', c('more', 27)), ('wn03_everyone', c('everyone', 27)),
    ('wn04_fifty', c('fifty', 28)), ('wn05_wasnt', c('and', 28)), ('wn06_saving', c('he', 28, 1)),
    # 29-30: morning, the domes melt, Theo in my jacket; Grandpa in the yard, the wink
    ('wo01_morning', c('in', 29)), ('wo02_theo', c('and', 29)), ('wo03_popsicle', c('nobody', 29)),
    ('wp01_gone', c('the', 30)), ('wp02_yard', c('and', 30)), ('wp03_nojacket', c('no', 30)), ('wp04_brows', c('frost', 30, 1)), ('wp05_wink', c('he', 30)),
    # 31: when the footsteps start, I tell the new kids (-> the hook frame)
    ('wq01_footsteps', c('so', 31)), ('wq02_tell', c('i', 31)), ('wq03_rule', c('the', 31, 2)),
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
    """A townsperson in a big puffer (frost/town_a..c, theo_mom_puffer bodies; their own wear)."""
    cid = TOWN[(i * 7 + seed) % len(TOWN)] if 'cid' not in kw else kw.pop('cid')
    e = IDX[cid]
    a = dict(id=kw.pop('id', f'x{seed}_{i}'), asset=e['asset'], wear=copy.deepcopy(e['wear']), pos=list(pos), rotY=rotY,
             poses=[dict(t=0, pose=pose)], faces=[dict(t=0, face=face)], blink=True, idle=1.0, phase=((i * 0.37 + seed * 0.11) % 1))
    if kid_:
        a['scale'] = 0.84
    a.update(kw)
    return a


def crowd(seed, n, area, face, poses, faces, avoid=(), pitch=-4, **kw):
    """Background townsfolk (v1 crowd bodies, spaced a body width apart)."""
    cr = dict(seed=seed, n=n, area=list(area), face=list(face), poses=list(poses), faces=list(faces), pitch=pitch, bodies=BODIES,
              spacing=4.6, avoid=[list(a) for a in avoid], scale=[0.95, 1.05])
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


def arc(yaw, kw):
    """Style pass (owner, Dec 23: the camera moves): a medium / close shot drifts 12 deg round the face while it pushes in."""
    kw.setdefault('yaw2', yaw - 12 if yaw >= 0 else yaw + 12)


def CU(who, T, yaw, **kw):
    kw.setdefault('dist', 5.4)
    if kw['dist'] >= 5.0:      # style pass (Dec 23): chest-up, so the outfit shows too (tighter = the biggest emotions)
        kw['dist'] += 0.7
        kw.setdefault('dy', -0.25)
    kw.setdefault('dy', 0.3)
    kw.setdefault('push_', 0.5)
    arc(yaw, kw)
    return on(who, T, yaw, **kw)


def MS(who, T, yaw, **kw):
    kw.setdefault('dist', 9.0)
    kw.setdefault('dy', -0.7)
    kw.setdefault('fov', 42)
    kw.setdefault('push_', 0.9)
    arc(yaw, kw)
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
LOCKED = ('wa01_hook', 'wq03_rule', 'wl04_eyes')   # the hook camera (and its loop) and the eye insert stay calm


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
BG = re.compile(r'^(x\d+_|nk\d|bb\d|dg\d)')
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
        if aid == 'kai' and d.get('talk') == 'narr':
            mine = [w for w in ws if w['lt'] not in quoted] + (said.get('kai') or [])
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
    if s['name'] not in LOCKED:
        s['camera']['handheld'] = max(s['camera'].get('handheld', 0), 0.8 if d.get('actors') else 0.5)
    s['camera'].setdefault('bokeh', 0)
    if d.get('cont'):
        s['cont'] = d['cont']
    hug = d.get('hug') or []
    if hug:
        ids = [a['id'] for a in s.get('actors', [])]
        s['qc'] = dict(hug=[[x, y] for i, x in enumerate(hug) for y in hug[i + 1:] if x in ids and y in ids])
    if d.get('qc_ignore'):
        s.setdefault('qc', {})['ignore'] = list(d['qc_ignore'])
    spacing_check(d, s)
    nch = faces_and_talk(d, s)
    return s, nch






# ------------------------------------------------------------------ episode helpers
LAY = json.load(open(f'{RENDER}/assets/house/street.layout.json'))


def kai(pos, rotY=0, tee=False, flash=False, beam=False, **kw):
    """The narrator (cast v2 Kai): in his big black puffer, or in his tee once he gave it to Theo."""
    a = actor('kai_tee' if tee else 'kai_puffer', pos, rotY, id='kai', **kw)
    pr = list(a.get('props', []))
    if flash:
        pr.append(dict(FLASH_ON))
    if beam:
        pr.append(dict(BEAM_ON))
    if pr:
        a['props'] = pr
    return a


def theo(pos, rotY=0, wrapped=False, **kw):
    return actor('theo_wrapped' if wrapped else 'theo_beach', pos, rotY, id='theo', **kw)


def grandpa(pos, rotY=0, frost=False, **kw):
    a = actor('grandpa_frost', pos, rotY, id='grandpa', **kw)
    if frost:
        a['props'] = a.get('props', []) + [dict(BROWS)]
    return a


def mom(pos, rotY=0, **kw):
    return actor('theo_mom_puffer', pos, rotY, id='mom', **kw)


def mailman(pos, rotY=0, letter=False, **kw):
    a = actor('mailman', pos, rotY, id='mailman', **kw)
    a.setdefault('poses', [dict(t=0, pose='plane')])
    if letter:
        a['props'] = a.get('props', []) + [dict(LETTER)]
    return a


def cameo(pos, rotY=0, **kw):
    """Easter egg (look-alike extra): the kid in the orange parka with the hood pulled shut, on side quests in the background."""
    return actor('parka_kid', pos, rotY, id='parka', **kw)


def lt(pos, color, intensity, dist, keys=None, **kw):
    l = dict(pos=[round(v, 3) for v in pos], color=color, intensity=intensity, dist=dist)
    if keys:
        l['keys'] = [dict(t=round(t, 3), v=round(v, 3)) for t, v in keys]
    l.update(kw)
    return l


def snow(T, x=0.0, y=30.0, z=0.0, fast=False):
    """The Small Box falling-snow column, keyed down (fast = the blizzard)."""
    return dict(id='snow', asset='sbx/storm_rush' if fast else 'sbx/snow_rush', pos=[x, y, z],
                keys=[dict(t=0, pos=[x, y, z]), dict(t=round(T, 3), pos=[x, round(y - (9.0 if fast else 3.0) * T, 3), round(z + (3.0 * T if fast else 0), 3)], ease='linear')])


def fm(x, z, rotY=180, size=FM_SIZE, keys=None, walk=False, tilt=0.0, id_='fm'):
    """The Frost Man standing at (x, z) on the street. keys: [(t, (x, z), rotY, tilt)]."""
    if keys:
        p = keyed(id_, 'frost/frost_man', [(t, at(px, pz), (tl, ry, 0)) for t, (px, pz), ry, tl in keys], size=size)
    else:
        p = P(id_, 'frost/frost_man', at(x, z), (tilt, rotY, 0), size)
    if walk:
        p['bob'] = dict(amp=0.9, hz=0.9)
        p['swing'] = dict(axis='z', amp=2.5, hz=0.45)
    return p


def fm_head_y(z, size=FM_SIZE):
    return road_y(z) + 36.6 * size


def dome(i, x, z, sink=None, size=1.0):
    """An ice dome at (x, z); sink: [(t, depth)] = melting into the snow."""
    if sink:
        return keyed(f'dm{i}', 'frost/ice_dome', [(t, at(x, z, -dd), (0, 0, 0)) for t, dd in sink], size=size)
    return P(f'dm{i}', 'frost/ice_dome', at(x, z), (0, i * 23 % 360, 0), size)


def dome_lights(z0=0.0, z1=999.0, k=1.0):
    return [lt(at(x, z, 4.0), '#8fe0ff', 26 * k, 14) for x, z in DOMES if z0 <= z <= z1]


def appear(id_, asset, pos, t_on, rot=(0, 0, 0), size=None, **kw):
    if t_on <= 0:
        return P(id_, asset, pos, rot, size, **kw)
    k = keyed(id_, asset, [(0, (pos[0], -80.0, pos[2]), rot), (t_on, pos, rot)], size, **kw)
    k['keys'][1]['cut'] = True
    return k


def vanish(id_, asset, pos, t_off, rot=(0, 0, 0), size=None, **kw):
    k = keyed(id_, asset, [(0, pos, rot), (t_off, (pos[0], -80.0, pos[2]), rot)], size, **kw)
    k['keys'][1]['cut'] = True
    return k


def breath(t, pos, n=10):
    return sparkle(t, pos, '#eef6ff', n, 0.22, 0.5, 0.9)


def frost(t, pos, n=30, spread=2.0, size=0.2, life=1.1):
    return sparkle(t, pos, '#bfefff', n, size, spread, life)


def ON_AT(t, d=0.2):
    return [(0, 0.0), (max(0.0, t), 0.0), (t + d, 1.0)]


def OFF_AT(t, d=0.25):
    return [(0, 1.0), (max(0.0, t), 1.0), (t + d, 0.0)]


# ---- Easter eggs (owner, Dec 22: 3-5 per episode, never pointed at; logged in shots/frost/EASTER_EGGS.md)
def egg_cat(pos, rotY=0, size=0.8):
    """The running mascot: the little gray cat with a bandaid on its head (one hidden spot per episode)."""
    return P('egg_cat', 'frost/cat_band', pos, (0, rotY, 0), size)


def egg_poster(pos, rotY=0):
    """Freeze-frame sign on a stake in our front yard: LOST: ONE CARROT NOSE / REWARD: HUGS (real font)."""
    return P('egg_poster', 'frost/poster_stake', pos, (0, rotY, 0))


def fp(i, x, z, r=180, size=1.6, id_='fp'):
    """A giant footprint lying on the snow (tilted to the slope of the street between z 14 and 200)."""
    tilt = -9.1 if TOP_Z < z < BOT_Z else 0.0
    return P(f'{id_}{i}', 'frost/footprint', (x, (road_y(z) if z > 11 else 0.0) + 0.1, z), (tilt, r, 0), size)


def egg_clue():
    """Twist clue: giant glowing footprints come down the street and end in our yard (where Grandpa lives)."""
    pts = [(4.0, 34.0, 186), (-1.0, 26.0, 174), (3.4, 18.0, 186), (2.6, 9.6, 176)]
    return [fp(i, x, z, r, 0.62, 'egg_fp') for i, (x, z, r) in enumerate(pts)]


# lights (one rig per place; continuity.py locks them)
ROOM_N = [lt((9.6, 4.6, -6.6), '#ffc87a', 18, 14), lt((-4.0, 7.0, -6.0), '#8fb8ff', 22, 16), lt((-4.0, 7.0, -12.5), '#9fe4ff', 70, 22)]
ROOM_Q = ROOM_N + [lt((4.4, 3.0, -0.2), '#fff0c8', 8, 7)]
ST_N = [lt((0, 6.6, -2.0), '#ffd8a0', 28, 16), lt((0, 16, 30), '#6a8aff', 30, 60), lt((0, 12, 90), '#5a6aff', 30, 80)]
ST_DAY = [lt((0, 8, 4), '#fff4e0', 10, 20)]
ST_DUSK = [lt((0, 6.6, -2.0), '#ffd8a0', 24, 16), lt((-25, 4, 30), '#ffb060', 18, 18)]
BLK = [lt((0, 14, 30), '#7aa8ff', 34, 70), lt((0, 4, 205), '#8ab4ff', 34, 46), lt((0, 30, 240), '#9fe0ff', 60, 90)]
SQ_DAY = [lt((0, 8, 4), '#fff4e0', 8, 20)]
SQ_DUSK = [lt((8.0, 4.5, 1.0), '#ff9a40', 40, 18), lt((-12, 8, 6), '#ffb860', 20, 22)]


def build():
    SHOTS.clear()

    # ================= 0: HOOK FRAME: the Frost Man's face at the frosted bedroom window, one icy eye, slow push-in
    def hook_props():
        return [P('fh', 'frost/frost_head', FH_EYE, (0, 0, 0)), P('rim', 'frost/frost_rim', (WIN[0], WIN[1], WIN[2] + 0.35))]
    HOOK0 = cam(0, (EYE[0] - 0.6, EYE[1] - 0.5, 1.0), (EYE[0], EYE[1], WIN[2] - 1), 40)
    HOOK1 = cam(0, (EYE[0] - 0.2, EYE[1] - 0.15, -4.2), (EYE[0], EYE[1], WIN[2] - 1), 40)
    d = shot('wa01_hook', RM, 'night_room', lights=ROOM_N, pitch_ok=True)
    d['props'] = hook_props()
    d['bursts'] = [frost(0.1, [EYE[0], EYE[1], WIN[2] + 0.6], 22, 1.6, 0.1, 1.2)]
    d['camera'] = dict(keys=[HOOK0, dict(HOOK1, t=d['T'], ease='inOutSine')], handheld=0.05)
    d['qc_ignore'] = ['empty_frame']

    # Kai in bed, holding perfectly still (the window glowing blue behind him)
    d = shot('wa02_hears', RM, 'night_room', lights=ROOM_N, close=True)
    d['props'] = hook_props()
    d['actors'] = [kai((4.5, 0.17, -5.6), 0, tee=True, poses=[dict(t=0, pose='sit_hug')], look=[dict(t=0, yaw=-25, pitch=0)])]
    d['camera'] = dict(keys=CU('kai', d['T'], 10, dist=6.0, push_=0.8), handheld=0.08, focus='kai.Head')
    d['dirs'] = {'kai': '0>sweat_nervous, hears>huge_shock'}

    # ================= 1: taller than the church, made of snow; whoever he hears, he freezes solid
    d = shot('wa03_church', ST, 'frost_night', lights=ST_N, pitch_ok=True, cont={'break': True})
    d['props'] = [fm(0, 268, size=1.6), snow(d['T'], 0, 10, 180)]
    d['camera'] = dict(keys=push(d['T'], at(-6, 150, 6), at(0, 250, 30), 50, d=6.0), handheld=0.06)

    d = shot('wa04_snow', ST, 'frost_night', lights=ST_N, pitch_ok=True)
    d['props'] = [fm(0, 268, size=1.6), snow(d['T'], 0, 10, 240)]
    hy = fm_head_y(268, 1.6)
    d['camera'] = dict(keys=push(d['T'], (14, hy - 26, 218), (0, hy - 6, 268), 46, d=4.0, rise=2.0), handheld=0.06)

    pS = at(-3.0, 60.0)
    FRZ = ST_N + [lt(at(-3, 56, 5), '#9fd8ff', 30, 14)]
    d = shot('wa05_whoever', ST, 'frost_night', lights=FRZ)
    d['actors'] = [extra(0, pS, 200, pose='cower', face='scared', seed=5)]
    d['props'] = [snow(d['T'], -3, 10, 60)]
    d['bursts'] = [breath(0.2, [pS[0], pS[1] + 4.8, pS[2] - 0.8]), breath(0.7, [pS[0], pS[1] + 4.8, pS[2] - 0.8])]
    d['camera'] = dict(keys=MS('x5_0', d['T'], 200, dist=8.8, push_=1.4), handheld=0.12, shake=[dict(t=0.1, amp=0.05, dur=0.8)])
    d['dirs'] = {'x5_0': '0>sweat_nervous, hears>huge_shock'}

    d = shot('wa06_solid', ST, 'frost_night', lights=FRZ)
    tf = R(d, 'freezes', 1)
    a = extra(0, pS, 200, pose='cower', face='huge_shock', seed=5)
    a['gray'] = [dict(t=0, v=0), dict(t=max(0.01, tf), v=0), dict(t=round(tf + 0.35, 3), v=0.85)]
    a['glow'] = [dict(t=0, v=0), dict(t=max(0.01, tf), v=0), dict(t=round(tf + 0.35, 3), v=0.5)]
    a['glowColor'] = '#9fe8ff'
    a['sparkle'] = [dict(t=0, v=0), dict(t=max(0.01, tf), v=0), dict(t=round(tf + 0.3, 3), v=1)]
    a['sparkleColor'] = '#bfefff'
    d['actors'] = [a]
    d['props'] = [snow(d['T'], -3, 10, 60)]
    d['bursts'] = [frost(tf, [pS[0], pS[1] + 3.0, pS[2]], 50, 2.6, 0.24, 1.2)]
    d['camera'] = dict(keys=CU('x5_0', d['T'], 200, dist=7.0, push_=1.6), handheld=0.08, shake=[dict(t=tf, amp=0.12, dur=0.4)])
    d['dirs'] = {'x5_0': '0>huge_shock, solid>glow_gray'}

    # ================= 2: nobody has seen him in fifty years; but everybody wears their biggest jacket
    d = shot('wb01_nobody', ST, 'snow_day', lights=ST_DAY, pitch_ok=True, cont={'break': True})
    d['actors'] = [extra(i, at(x, z), r, pose='walk', seed=2, move=walkto(at(x, z), at(x, z + dz), 0, d['T'], r))
                   for i, (x, z, dz, r) in enumerate(((-0.2, 25, -3.0, 180), (3.6, 38, -3.0, 180), (-4.0, 52, 3.0, 0)))]
    d['props'] = [snow(d['T'], 0, 20, 40)]
    d['camera'] = dict(keys=push(d['T'], at(2.0, 9, 4.4), at(-1.0, 60, 6.0), 50, d=1.4), handheld=0.9)
    d['dirs'] = {'*': '0>side_eye'}

    d = shot('wb02_everybody', SQ, 'snow_day', lights=SQ_DAY, cont={'break': True})
    pos_ = [(-2.9, 12.0, 12), (5.0, 7.0, -14), (-6.4, 4.0, 20), (6.6, 0.5, -20), (-2.8, -0.5, 5)]
    d['actors'] = [extra(i, (x, 0, z), r, pose=('pockets', 'stand', 'look_around', 'hands_hips')[i % 4], face=('happy', 'grin', 'smile_small')[i % 3], seed=3)
                   for i, (x, z, r) in enumerate(pos_)]
    d['actors'].append(cameo((1.5, 0, 3.0), -40, poses=[dict(t=0, pose='carry')],
                             props=[dict(asset='frost/snowball', on='RightArm', offset=[0.9, -2.2, 0.6], rot=[0, 0, 0], size=0.5)]))
    d['camera'] = dict(keys=push(d['T'], (0, 4.6, 26), (0.4, 3.9, 4), 48, d=2.6), handheld=0.06)
    d['dirs'] = {'parka': '0>happy', '*': '0>happy'}

    d = shot('wb03_biggest', SQ, 'snow_day', lights=SQ_DAY, close=True)
    d['actors'] = [extra(9, (0, 0, 6), 10, cid='town_c', id='xbig', poses=[dict(t=0, pose='stand'), dict(t=0.4, pose='plane')])]
    d['camera'] = dict(keys=MS('xbig', d['T'], 10, dist=8.6, push_=1.6), handheld=0.08)
    d['dirs'] = {'xbig': '0>grin, biggest>starry'}

    # ================= 3: the mailman (so many jackets he can't put his arms down; letters with his teeth)
    mm0, mm1 = at(-4.0, 40.0), at(-4.0, 34.0)
    d = shot('wb04_mailman', ST, 'snow_day', lights=ST_DAY)
    d['actors'] = [mailman(mm0, 180, move=walkto(mm0, mm1, 0, d['T'] + 0.3, 180))]
    d['props'] = [snow(d['T'], -4, 20, 34)]
    d['camera'] = dict(keys=on('mailman', d['T'], 158, dist=11.0, fov=44, dy=-1.1, push_=1.4, yaw2=172), handheld=1.0)
    d['dirs'] = {'mailman': '0>tired'}

    d = shot('wb05_arms', ST, 'snow_day', lights=ST_DAY, close=True)
    d['actors'] = [mailman(mm1, 170, poses=[dict(t=0, pose='plane'), dict(t=0.35, pose='stand'), dict(t=0.6, pose='plane')])]
    d['camera'] = dict(keys=MS('mailman', d['T'], 170, dist=9.0, push_=1.0), handheld=0.1)
    d['dirs'] = {'mailman': '0>gritted, down>cringe'}

    d = shot('wb06_teeth', ST, 'snow_day', lights=ST_DAY, close=True)
    d['actors'] = [mailman(at(-4.0, 33.0), 150, letter=True, look=[dict(t=0, yaw=0, pitch=0), dict(t=0.6, yaw=-20, pitch=8)])]
    d['camera'] = dict(keys=CU('mailman', d['T'], 115, dist=6.6, dy=0.0, push_=0.8), handheld=0.08, focus='mailman.Head')
    d['dirs'] = {'mailman': '0>smug_grin, teeth>wink'}

    # ================= 4: babies in sleeping bags; dogs in puffers; Pickles in two, walking backwards
    d = shot('wb07_babies', ST, 'snow_day', lights=ST_DAY)
    d['props'] = [P(f'bb{i}', 'frost/baby_bag', (x, 0.8, -3.8), (0, r, 0)) for i, (x, r) in enumerate(((-2.4, 8), (0.0, 0), (2.4, -8)))]
    d['props'][0]['swing'] = dict(axis='z', amp=4, hz=0.6)
    d['props'][2]['swing'] = dict(axis='z', amp=4, hz=0.7)
    d['camera'] = dict(keys=push(d['T'], (1.6, 3.0, 8.4), (0.0, 2.8, -3.8), 48, d=1.8, side=-1.0), handheld=0.08)

    d = shot('wb08_dogs', ST, 'snow_day', lights=ST_DAY)
    dz0 = 30.0
    d['props'] = [keyed(f'dg{i}', 'frost/dog_puffer', [(0, at(x, dz0 + o), (0, 180, 0)), (d['T'] + 0.3, at(x, dz0 + o - 3.2), (0, 180, 0))], size=1.2)
                  for i, (x, o) in enumerate(((-1.5, 0.0), (1.7, 1.5)))]
    for p in d['props']:
        p['bob'] = dict(amp=0.12, hz=4.0)
    d['actors'] = [extra(2, at(-6.0, dz0 - 1.0), 180, pose='walk', seed=8, move=walkto(at(-6.0, dz0 - 1.0), at(-6.0, dz0 - 4.0), 0, d['T'] + 0.3, 180))]
    d['camera'] = dict(keys=push(d['T'], at(0.4, 15.6, 2.4), at(0.1, 30, 2.6), 46, d=0.8), handheld=0.08)

    pk0 = (2.0, 0.0, 6.0)
    d = shot('wb09_pickles', ST, 'snow_day', lights=ST_DAY)
    d['props'] = [P('pickles', 'frost/pickles', pk0, (0, -20, 0), 1.3), egg_poster((4.6, 0.0, -1.0), -12)]   # EGG: the LOST poster on a stake in our yard
    d['props'][0]['bob'] = dict(amp=0.08, hz=2.0)
    d['actors'] = [kai((-1.2, 0, 5.4), 20, look=[dict(t=0, yaw=30, pitch=-15)], poses=[dict(t=0, pose='stand'), dict(t=0.6, pose='hands_hips')])]
    d['camera'] = dict(keys=push(d['T'], (2.4, 3.4, 18.4), (0.7, 2.8, 5.0), 46, d=1.8), handheld=0.08)
    d['dirs'] = {'kai': '0>smile_small, pickles>squint_laugh'}

    d = shot('wb10_backwards', ST, 'snow_day', lights=ST_DAY)
    d['props'] = [keyed('pickles', 'frost/pickles', [(0, pk0, (0, -20, 0)), (d['T'] + 0.3, (pk0[0] + 1.2, 0, pk0[2] - 3.2), (0, -20, 0))], size=1.3),
                  egg_poster((4.6, 0.0, -1.0), -12)]
    d['props'][0]['bob'] = dict(amp=0.14, hz=4.5)
    d['actors'] = [kai((-1.2, 0, 5.4), 20, look=[dict(t=0, yaw=22, pitch=2)], poses=[dict(t=0, pose='stand'), dict(t=0.35, pose='hands_hips')])]
    d['camera'] = dict(keys=push(d['T'], (1.6, 3.2, 18.0), (1.5, 2.8, 4.0), 48, d=1.6), handheld=0.08)
    d['dirs'] = {'kai': '0>squint_laugh'}

    # ================= 5-7: the only one who never wears a jacket: Grandpa; the igloo; "Ice is warmer than you think"
    gp0 = (0.0, 0.0, 4.0)
    d = shot('wc01_only', ST, 'snow_day', lights=ST_DAY)
    pos_ = [(-4.6, 13.0, 62), (5.6, 14.8, -62), (-8.4, 7.0, 60), (9.0, 5.0, -60)]
    d['actors'] = [extra(i, at(x, z), r, pose='pockets', face='happy', seed=6) for i, (x, z, r) in enumerate(pos_)]
    d['actors'].append(grandpa((0.4, 0.0, 12.4), 0, poses=[dict(t=0, pose='walk')], move=walkto((0.4, 0.0, 12.4), (0.4, 0.0, 14.4), 0, d['T'] + 0.3, 0)))
    d['props'] = egg_clue()     # EGG (twist clue): the giant footprints end in our yard, right by Grandpa
    d['camera'] = dict(keys=push(d['T'], at(-1.4, 28.6, 5.4), at(0.4, 13, 2.9), 50, d=1.6), handheld=0.06)
    d['dirs'] = {'grandpa': '0>happy', '*': '0>skeptical'}

    gp1 = (0.0, 0.0, 8.6)
    d = shot('wc02_grandpa', ST, 'snow_day', lights=ST_DAY, close=True)
    d['actors'] = [grandpa(gp1, 0, poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='hands_hips')])]
    d['props'] = egg_clue()     # EGG (twist clue) again behind him: the giant footprints end in his yard
    d['camera'] = dict(keys=MS('grandpa', d['T'], 15, dist=8.6, push_=1.6), handheld=0.08)
    d['dirs'] = {'grandpa': '0>grin'}

    gb = (IGLOO[0] + 5.4, 0, IGLOO[2] + 2.9)
    d = shot('wc03_igloo', ST, 'snow_day', lights=ST_DAY)
    d['props'] = [P('igloo', 'frost/igloo', IGLOO, (0, 0, 0)),
                  keyed('blk', 'frost/snowball', [(0, (gb[0] - 0.4, 3.0, gb[2] + 2.3), (0, 0, 0)), (d['T'], (gb[0] - 1.7, 3.5, gb[2] + 1.5), (0, 0, 0))], size=0.3)]
    d['actors'] = [grandpa(gb, -6, poses=[dict(t=0, pose='offer'), dict(t=0.4, pose='carry')], look=[dict(t=0, yaw=-20, pitch=0)])]
    d['camera'] = dict(keys=push(d['T'], (0.6, 4.0, 18.6), (IGLOO[0] + 3.6, 3.2, IGLOO[2] + 1.0), 46, d=1.8), handheld=0.06)
    d['dirs'] = {'grandpa': '0>happy, winter>grin'}

    # sleeps in it (night): the igloo glows faint frozen-lake blue from inside (EGG, twist clue), Grandpa's snores puff out
    d = shot('wc04_sleeps', ST, 'frost_dusk', lights=ST_DUSK + [lt((IGLOO[0], 2.0, IGLOO[2]), '#59c8ff', 40, 9)], pitch_ok=True, cont={'break': True})
    d['lights'] = d['lights'] + [lt((IGLOO[0], 1.4, IGLOO[2] + 5.2), '#59c8ff', 30, 6)]
    d['props'] = [P('igloo', 'frost/igloo', IGLOO, (0, 0, 0))]
    d['actors'] = [grandpa((IGLOO[0], -1.43, IGLOO[2] + 7.2), 0, poses=[dict(t=0, pose='sit_hug')], look=[dict(t=0, yaw=0, pitch=-20)])]
    d['bursts'] = [breath(0.3, [IGLOO[0], 3.6, IGLOO[2] + 8.6], 6), breath(0.9, [IGLOO[0], 3.6, IGLOO[2] + 8.6], 6)]
    d['camera'] = dict(keys=push(d['T'], (IGLOO[0] + 3.0, 7.2, IGLOO[2] + 16.6), (IGLOO[0], 2.6, IGLOO[2] + 6.0), 46, d=1.0), handheld=0.05)
    d['dirs'] = {'grandpa': '0>sleepy_z'}

    d = shot('wc05_ice', ST, 'snow_day', lights=ST_DAY, close=True, talk=True, say=[('grandpa', 6, 'ice', 6, 'think')], cont={'break': True})
    d['props'] = [P('igloo', 'frost/igloo', IGLOO, (0, 0, 0))]
    d['actors'] = [grandpa(gb, -20, poses=[dict(t=0, pose='stand'), dict(t=0.5, pose='talk_hands')])]
    d['camera'] = dict(keys=CU('grandpa', d['T'], -25, dist=6.0, push_=0.9), handheld=0.08, focus='grandpa.Head')
    d['dirs'] = {'grandpa': '0>smile_small, ice>wink, warmer>grin'}

    d = shot('wc06_nobody', ST, 'snow_day', lights=ST_DAY)
    d['props'] = [P('igloo', 'frost/igloo', IGLOO, (0, 0, 0))]
    d['actors'] = [kai((-0.4, 0, 6.4), -6, poses=[dict(t=0, pose='cross_arms')], look=[dict(t=0, yaw=-22, pitch=0), dict(t=0.6, yaw=12, pitch=0)]), mailman((5.0, 0, 1.6), -20),
                   extra(1, (-2.7, 0, 1.9), 5, pose='shrug', face='skeptical', seed=4)]
    d['camera'] = dict(keys=push(d['T'], (0.8, 4.4, 18.8), (0.4, 3.8, 5.0), 48, d=1.6), handheld=0.08)
    d['dirs'] = {'kai': '0>skeptical', 'mailman': '0>side_eye', '*': '0>skeptical'}

    # ================= 8-10: Theo moves in next door (from somewhere hot); one thin jacket; "Popsicle"
    th0 = at(-10.0, 30.0)
    d = shot('wd01_newkid', ST, 'snow_day', lights=ST_DAY)
    d['actors'] = [theo(at(-4.0, 34.0), -90, poses=[dict(t=0, pose='walk')], move=walkto(at(-4.0, 34.0), th0, 0, d['T'] + 0.3, -90)),
                   mom(at(3.0, 35.5), -90, poses=[dict(t=0, pose='walk')], move=walkto(at(3.0, 35.5), at(-3.6, 34.0), 0, d['T'] + 0.3, -90))]
    d['props'] = [snow(d['T'], -8, 20, 34)]
    d['camera'] = dict(keys=on('theo', d['T'], -60, dist=9.0, fov=44, dy=-1.1, push_=0.8, yaw2=-48, pitch=-2), handheld=1.0)
    d['dirs'] = {'theo': '0>happy', 'mom': '0>smile_small'}

    d = shot('wd02_theo', ST, 'snow_day', lights=ST_DAY, close=True)
    d['actors'] = [theo(th0, 60, poses=[dict(t=0, pose='stand'), dict(t=0.6, pose='hug')], look=[dict(t=0, yaw=-6, pitch=-12)])]
    d['props'] = [snow(d['T'], th0[0], 20, th0[2])]
    d['bursts'] = [breath(0.8, [th0[0] + 0.8, th0[1] + 4.6, th0[2] + 0.4], 8)]
    d['camera'] = dict(keys=CU('theo', d['T'], 96, dist=5.8, push_=0.9, pitch=-8), handheld=0.08, focus='theo.Head')
    d['dirs'] = {'theo': '0>awe, hot>sweat_nervous'}

    d = shot('wd04_thin', ST, 'snow_day', lights=ST_DAY, close=True)
    d['actors'] = [theo(th0, 60, poses=[dict(t=0, pose='hug')], look=[dict(t=0, yaw=-6, pitch=-12)]), extra(3, at(-15.0, 34.6), 100, pose='pockets', face='skeptical', seed=1)]
    d['camera'] = dict(keys=MS('theo', d['T'], 98, dist=9.0, push_=1.8), handheld=0.1, shake=[dict(t=0.0, amp=0.03, dur=1.2)])
    d['dirs'] = {'theo': '0>teary, jacket>sweat_nervous', '*': '0>skeptical'}

    d = shot('wd05_beach', ST, 'snow_day', lights=ST_DAY)
    d['actors'] = [theo(th0, 60, poses=[dict(t=0, pose='sad')], look=[dict(t=0, yaw=-6, pitch=-8)]), extra(3, at(-12.8, 26.0), 70, pose='happy_bounce', face='squint_laugh', seed=1),
                   extra(4, at(-12.6, 34.4), 120, pose='point', face='big_laugh', seed=1)]
    d['camera'] = dict(keys=push(d['T'], at(2.4, 31.0, 4.2), at(-12.0, 30.2, 3.4), 48, d=1.8), handheld=0.08)
    d['dirs'] = {'theo': '0>teary', '*': '0>big_laugh'}

    # the school yard (the square): kids point and laugh; Kai doesn't laugh, but doesn't stop them either
    TH_S, K_S = (2.0, 0, 2.0), (-7.0, 0, 6.0)
    kids = [((6.4, 0.8), -80, 'point'), ((4.8, -3.8), -30, 'happy_bounce'), ((-2.6, 0.2), 80, 'point')]

    def yard_kids(lf='big_laugh'):
        return [extra(i, (x, 0, z), r, pose=p, face=lf, seed=7, kid_=True) for i, ((x, z), r, p) in enumerate(kids)]
    d = shot('we01_popsicle', SQ, 'snow_day', lights=SQ_DAY, cont={'break': True})
    d['actors'] = [theo(TH_S, 20, poses=[dict(t=0, pose='hug')], look=[dict(t=0, yaw=-30, pitch=-6)])] + yard_kids()
    d['camera'] = dict(keys=push(d['T'], (4.4, 3.6, 14.4), (2.4, 3.6, 2.0), 48, d=2.0), handheld=0.08)
    d['dirs'] = {'theo': '0>sad, popsicle>teary', '*': '0>big_laugh'}

    d = shot('we02_laugh', SQ, 'snow_day', lights=SQ_DAY, close=True)
    d['actors'] = [kai(K_S, 40, poses=[dict(t=0, pose='pockets')], look=[dict(t=0, yaw=20, pitch=0)])]
    d['camera'] = dict(keys=CU('kai', d['T'], 30, dist=5.6, push_=0.7), handheld=0.08, focus='kai.Head')
    d['dirs'] = {'kai': '0>side_eye'}

    d = shot('we03_stop', SQ, 'snow_day', lights=SQ_DAY)
    d['actors'] = [kai(K_S, 40, poses=[dict(t=0, pose='pockets'), dict(t=0.4, pose='sad')], look=[dict(t=0, yaw=20, pitch=0), dict(t=0.4, yaw=-30, pitch=12)]),
                   theo(TH_S, 20, poses=[dict(t=0, pose='hug')])] + yard_kids()
    d['camera'] = dict(keys=push(d['T'], (-9.8, 4.2, 17.6), (-5.0, 3.7, 5.0), 48, d=1.8), handheld=0.08)
    d['dirs'] = {'kai': '0>sad, either>teary', 'theo': '0>teary', '*': '0>squint_laugh'}

    # ================= 11-12: the Long Night; the coldest night; the heater broke; every light went out; the hill
    d = shot('wf01_long', ST, 'frost_dusk', lights=ST_DUSK, pitch_ok=True, cont={'break': True})
    d['props'] = [snow(d['T'], 0, 20, 30)]
    d['camera'] = dict(keys=push(d['T'], at(0, 40, 16), at(0, 0, 8), 52, d=3.0), handheld=0.05)

    d = shot('wf02_coldest', RM, 'night_room', lights=ROOM_N, close=True, cont={'break': True})
    d['props'] = [P('rim', 'frost/frost_rim', (WIN[0], WIN[1], WIN[2] + 0.35))]
    d['bursts'] = [frost(0.2, [WIN[0], WIN[1], WIN[2] + 0.5], 30, 2.4, 0.12, 1.2), frost(0.7, [WIN[0], WIN[1] - 1.4, WIN[2] + 0.5], 20, 2.0, 0.1, 1.0)]
    d['camera'] = dict(keys=push(d['T'], (-2.2, 6.2, -2.0), (-4.0, 6.4, -9.0), 44, d=1.2), handheld=0.06)
    d['qc_ignore'] = ['empty_frame']

    HT = (8.0, 0.0, -4.0)
    pw = [((3.2, 2.6), 8), ((10.2, 3.6), -24)]
    d = shot('wf03_sunset', SQ, 'frost_dusk', lights=SQ_DUSK, cont={'break': True})
    d['props'] = [P('heater', 'frost/heater', HT), egg_cat((6.6, 0.0, 3.4), 160, 0.8)]   # EGG: the cat warming up at the heater
    d['actors'] = [extra(i, (x, 0, z), r, pose='offer', face='relieved', seed=9) for i, ((x, z), r) in enumerate(pw)]
    d['camera'] = dict(keys=push(d['T'], (4.0, 4.6, 20.6), (6.9, 5.2, -2.0), 50, d=1.8), handheld=0.06)
    d['dirs'] = {'*': '0>relieved'}

    d = shot('wf04_broke', SQ, 'frost_dusk', lights=[dict(SQ_DUSK[0]), SQ_DUSK[1]], close=True)
    tb = R(d, 'broke', 11)
    d['lights'][0]['keys'] = [dict(t=round(x, 3), v=v) for x, v in OFF_AT(tb, 0.15)]
    d['props'] = [vanish('heater', 'frost/heater', HT, tb), appear('heater_off', 'frost/heater_off', HT, tb)]
    d['actors'] = [extra(i, (x, 0, z), r, pose='offer', face='relieved', seed=9) for i, ((x, z), r) in enumerate(pw[:2])]
    d['bursts'] = [sparkle(tb, [HT[0], 5.6, HT[2] + 3.8], '#ffb040', 40, 0.16, 1.6, 0.8), sparkle(tb + 0.1, [HT[0] + 1.2, 18.4, HT[2] - 0.6], '#6a6a7a', 20, 0.5, 1.4, 1.4)]
    d['camera'] = dict(keys=push(d['T'], (4.6, 4.8, 18.4), (6.6, 5.2, -2.0), 48, d=1.4), handheld=0.08, shake=[dict(t=tb, amp=0.22, dur=0.5)])
    d['dirs'] = {'*': '0>relieved, broke>huge_shock'}

    # every light went out (our street from the yard: the porch light and the lit windows die), then the dark hill
    d = shot('wf05_lights', ST, 'frost_night', lights=BLK, cont={'break': True})
    to = R(d, 'out', 12)
    d['lights'] = BLK + [lt((0, 6.6, -2.0), '#ffd8a0', 30, 18, OFF_AT(to, 0.1)), lt((-25, 5, 30), '#ffb060', 30, 18, OFF_AT(to, 0.1))]
    d['props'] = [vanish('bhglow', 'house/bh_glow', (0, 0, -6), to)] + \
                 [vanish(f'g{i}', 'house/win_glow', tuple(h['pos']), to, (0, h['rotY'], 0)) for i, h in enumerate(LAY['houses'][:8])]
    d['setStrip'] = BLACK
    d['camera'] = dict(keys=push(d['T'], at(4, 30, 7), at(-2, 0, 6), 50, d=1.6), handheld=0.05, shake=[dict(t=to, amp=0.06, dur=0.3)])

    d = shot('wf06_hill', ST, 'frost_night', lights=BLK, setStrip=BLACK, pitch_ok=True)
    d['props'] = [snow(d['T'], 0, 10, 200)]
    d['camera'] = dict(keys=push(d['T'], at(4, 150, 6), at(0, 300, 12), 46, d=4.0), handheld=0.05)

    # ================= 13-14: Crunch. Crunch. Crunch. (shake on each); the Frost Man was walking
    d = shot('wg01_crunch', ST, 'frost_night', lights=BLK, setStrip=BLACK, pitch_ok=True)
    d['props'] = [dict(fp(0, 14, 196, 160), keys=[dict(t=0, pos=[14, -80.0, 196], rot=[-9.1, 160, 0]), dict(t=0.05, pos=list(at(14, 196, 0.1)), rot=[-9.1, 160, 0], cut=True)])]
    d['bursts'] = [sparkle(0.05, list(at(14, 196, 1.0)), '#eef6ff', 40, 0.4, 4.0, 1.0)]
    d['camera'] = dict(keys=push(d['T'], at(4, 184, 7), at(13, 197, 0), 46, d=0.6), handheld=0.05, shake=[dict(t=0.04, amp=0.35, dur=0.45)])
    d['qc_ignore'] = ['empty_frame']

    d = shot('wg02_crunch', RM, 'night_room', lights=ROOM_N, close=True, cont={'break': True})
    d['actors'] = [kai((-4.0, 0, -5.6), 180, poses=[dict(t=0, pose='recoil')], look=[dict(t=0, yaw=0, pitch=-5)])]
    d['props'] = [P('rim', 'frost/frost_rim', (WIN[0], WIN[1], WIN[2] + 0.35))]
    d['camera'] = dict(keys=CU('kai', d['T'], 160, dist=4.9, dy=0.3, push_=0.4, yaw2=164), handheld=0.08, shake=[dict(t=0.04, amp=0.3, dur=0.45)], focus='kai.Head')
    d['dirs'] = {'kai': '0>huge_shock'}

    d = shot('wg03_crunch', ST, 'frost_night', lights=BLK, setStrip=BLACK, pitch_ok=True, cont={'break': True})
    d['props'] = [fm(0, 280, size=1.6, keys=[(0, (0, 284), 180, 0), (d['T'] + 0.3, (0, 280), 180, 0)], walk=True)]
    d['camera'] = dict(keys=push(d['T'], at(-4, 200, 2), (0, fm_head_y(280, 1.6) - 18, 280), 48, d=1.0), handheld=0.06, shake=[dict(t=0.04, amp=0.35, dur=0.45)])

    d = shot('wg04_walking', ST, 'frost_night', lights=BLK, setStrip=BLACK, pitch_ok=True)
    d['props'] = [fm(0, 270, size=1.6, keys=[(0, (-14, 276), 160, 0), (d['T'] + 0.3, (-8, 266), 160, 0)], walk=True), snow(d['T'], 0, 10, 160)]
    d['camera'] = dict(keys=push(d['T'], at(6, 120, 8), at(-6, 260, 30), 50, d=4.0), handheld=0.06, shake=[dict(t=0.3, amp=0.08, dur=0.3), dict(t=0.95, amp=0.08, dur=0.3)])

    # ================= 15-16: Theo's mom bangs on our door; Theo never came home from the bus stop
    PORCH = BLK + [lt((0, 6.0, -1.0), '#fff0c8', 26, 12)]
    MD = (0.6, 0.8, -2.2)
    d = shot('wh01_banged', ST, 'frost_night', lights=PORCH, setStrip=BLACK)
    tbg = R(d, 'banged', 15)
    d['actors'] = [mom(MD, 180, poses=[dict(t=0, pose='knock')], look=[dict(t=0, yaw=-34, pitch=0)])]
    d['camera'] = dict(keys=on('mom', d['T'], 107, dist=4.8, fov=54, dy=-0.6, push_=0.2, yaw2=102), handheld=1.2,
                       shake=[dict(t=tbg, amp=0.12, dur=0.3), dict(t=tbg + 0.3, amp=0.12, dur=0.3)])
    d['dirs'] = {'mom': '0>sweat_nervous'}
    

    d = shot('wh02_mom', ST, 'frost_night', lights=PORCH, setStrip=BLACK, close=True)
    d['actors'] = [mom((0.6, 0.8, -2.4), 0, poses=[dict(t=0, pose='sad')])]
    d['camera'] = dict(keys=CU('mom', d['T'], 10, dist=5.8, push_=0.8), handheld=0.1, focus='mom.Head')
    d['dirs'] = {'mom': '0>teary, mom>sob'}

    d = shot('wh03_never', ST, 'frost_night', lights=PORCH, setStrip=BLACK)
    d['actors'] = [mom((2.7, 0.8, -2.2), -34, poses=[dict(t=0, pose='sad')]), kai((-2.1, 0.8, -3.2), 20, poses=[dict(t=0, pose='stand'), dict(t=0.4, pose='recoil')])]
    d['camera'] = dict(keys=push(d['T'], (0.0, 4.6, 11.6), (0.3, 4.2, -3.0), 48, d=1.2), handheld=0.08)
    d['dirs'] = {'mom': '0>sob', 'kai': '0>shocked_big, bus>huge_shock'}

    BUSP = lambda: P('bus', 'frost/bus_stop', at(BUS[0], BUS[1]), (0, -90, 0))  # noqa: E731
    d = shot('wh04_busstop', ST, 'frost_night', lights=BLK, setStrip=BLACK, pitch_ok=True)
    d['props'] = [BUSP(), snow(d['T'], 0, 10, 120)]
    d['camera'] = dict(keys=push(d['T'], at(0, 10, 9), at(4, 200, 2), 46, d=5.0), handheld=0.05)

    d = shot('wh05_footsteps', ST, 'frost_night', lights=BLK, setStrip=BLACK, pitch_ok=True)
    fps_ = [(12.0, 228 - 14 * i, 180 + (12 if i % 2 else -12)) for i in range(4)]
    d['props'] = [BUSP()] + [fp(i, x + (3 if i % 2 else -3), z, r) for i, (x, z, r) in enumerate(fps_)]
    d['camera'] = dict(keys=push(d['T'], at(0, 194, 14), (11, Y0, 216), 48, d=2.0), handheld=0.05)

    # ================= 17-18: I grabbed a flashlight and ran; Theo in the snow, hugging his knees, teeth clicking
    d = shot('wi01_grabbed', ST, 'frost_night', lights=PORCH, setStrip=BLACK, close=True)
    tg = R(d, 'flashlight', 17)
    d['actors'] = [kai((0.0, 0.8, -3.4), 10, flash=True, poses=[dict(t=0, pose='stand'), dict(t=max(0.05, tg - 0.2), pose='hold_look')])]
    d['bursts'] = [sparkle(tg + 0.05, [0.0, 3.2, -2.0], '#fff6c8', 18, 0.18, 0.6, 0.5)]
    d['camera'] = dict(keys=CU('kai', d['T'], 25, dist=6.4, push_=1.0, dy=-0.3), handheld=0.1, focus='kai.Head')
    d['dirs'] = {'kai': '0>fired_up'}

    k0, k1 = at(-1.5, 24.0), at(-1.5, 60.0)
    d = shot('wi02_ran', ST, 'frost_night', lights=BLK + [lt(at(-1.5, 40, 6), '#fff0c8', 30, 16)], setStrip=BLACK)
    d['actors'] = [kai(k0, 0, beam=True, flash=True, poses=[dict(t=0, pose='run')], move=walkto(k0, k1, 0.0, d['T'] + 2.0, 0))]
    d['props'] = [snow(d['T'], 0, 10, 40)]
    d['camera'] = dict(keys=on('kai', d['T'], 46, dist=10.0, fov=46, dy=-1.1, push_=1.0, yaw2=30, pitch=-3), handheld=1.4)
    d['dirs'] = {'kai': '0>fired_up'}

    TB = at(*THEO_B)
    BEAM = BLK + [lt(at(THEO_B[0] - 5.0, THEO_B[1] - 8.0, 6.0), '#ffe2b0', 30, 22)]

    def theo_sit(wrapped=False, rot=200, **kw):
        return theo((TB[0], round(TB[1] - 1.43, 3), TB[2]), rot, wrapped=wrapped, poses=[dict(t=0, pose='sit_hug')], **kw)
    d = shot('wi03_theo', ST, 'frost_night', lights=BEAM, setStrip=BLACK)
    d['props'] = [BUSP(), snow(d['T'], 4, 10, 200)]
    d['actors'] = [theo_sit(look=[dict(t=0, yaw=-20, pitch=-10), dict(t=0.6, yaw=0, pitch=-20)])]
    d['camera'] = dict(keys=on('theo', d['T'], 238, dist=10.0, fov=44, dy=-0.9, push_=2.0, yaw2=226), handheld=0.9)
    d['dirs'] = {'theo': '0>teary'}

    d = shot('wi03b_knees', ST, 'frost_night', lights=BEAM, setStrip=BLACK, close=True)
    d['props'] = [BUSP(), snow(d['T'], 4, 10, 200)]
    d['actors'] = [theo_sit(look=[dict(t=0, yaw=0, pitch=-10)])]
    d['camera'] = dict(keys=CU('theo', d['T'], 232, dist=6.4, push_=0.8, dy=-0.4, pitch=-8), handheld=0.1, focus='theo.Head')
    d['dirs'] = {'theo': '0>teary'}

    d = shot('wi04_teeth', ST, 'frost_night', lights=BEAM, setStrip=BLACK, close=True)
    d['props'] = [BUSP()]
    d['actors'] = [theo_sit(look=[dict(t=0, yaw=0, pitch=-10)])]
    d['camera'] = dict(keys=CU('theo', d['T'], 236, dist=4.9, push_=0.5, pitch=-8), handheld=0.1, shake=[dict(t=0.0, amp=0.05, dur=0.7)], focus='theo.Head')
    d['dirs'] = {'theo': '0>gritted'}

    d = shot('wi05_trying', ST, 'frost_night', lights=BEAM, setStrip=BLACK)
    d['props'] = [BUSP(), snow(d['T'], 4, 10, 200)]
    d['actors'] = [theo_sit(look=[dict(t=0, yaw=0, pitch=-6), dict(t=0.8, yaw=26, pitch=-14)])]   # he looks up: my flashlight finds him
    d['lights'] = BEAM + [lt(at(THEO_B[0] - 4.0, THEO_B[1] - 5.0, 4.5), '#fff0c8', 22, 14, [(0, 0.0), (0.5, 0.0), (0.9, 1.0)], accent=True)]
    d['camera'] = dict(keys=MS('theo', d['T'], 244, dist=8.6, push_=1.8), handheld=1.0, shake=[dict(t=0.0, amp=0.05, dur=1.2)], focus='theo.Head')
    d['dirs'] = {'theo': '0>gritted, shiver>sweat_nervous'}

    # ================= 19-20: Crunch. his shadow covered the whole street; I took off my jacket; "Here. Hang on to my jacket."
    KB = at(*KAI_B)
    KS = (KB[0] + 1.6, KB[1], KB[2] + 2.0)      # Kai's spot beside Theo
    d = shot('wj01_crunch', ST, 'frost_night', lights=BEAM, setStrip=BLACK, pitch_ok=True)
    d['props'] = [BUSP(), fm(0, 236, keys=[(0, (6, 242), 200, 0), (d['T'] + 0.3, (3, 234), 200, 0)], walk=True)]
    d['actors'] = [kai(KB, 170, flash=True, poses=[dict(t=0, pose='recoil')], look=[dict(t=0, yaw=0, pitch=-30)]), theo_sit()]
    d['camera'] = dict(keys=push(d['T'], at(-4.0, 192.0, 2.0), at(2.0, 228.0, 30.0), 50, d=1.4), handheld=0.08, shake=[dict(t=0.06, amp=0.35, dur=0.5)])
    d['dirs'] = {'kai': '0>huge_shock', 'theo': '0>sweat_nervous'}
    d['qc_ignore'] = ['face_back']

    sy = round(Y0 + 0.06, 3)
    d = shot('wj02_shadow', ST, 'frost_night', lights=BEAM, setStrip=BLACK, pitch_ok=True)
    d['props'] = [BUSP(), keyed('shadow', 'frost/shadow', [(0, (0, sy, 236), (0, 180, 0)), (d['T'] + 0.3, (0, sy, 216), (0, 180, 0))], size=FM_SIZE),
                  fm(0, 234, keys=[(0, (3, 234), 180, 0), (d['T'] + 0.3, (0, 226), 180, 0)], walk=True)]
    d['actors'] = [kai(KB, 170, flash=True, poses=[dict(t=0, pose='stand')], look=[dict(t=0, yaw=0, pitch=-30)]), theo_sit()]
    d['camera'] = dict(keys=push(d['T'], at(-6.0, 188.0, 18.0), (2.0, Y0, 214.0), 50, d=2.0), handheld=0.05)
    d['dirs'] = {'kai': '0>scared', 'theo': '0>sweat_nervous'}

    FMS = lambda rot=180, tilt=0.0: fm(FM_PLAZA[0], FM_PLAZA[1], rotY=rot, tilt=tilt)  # noqa: E731
    SH = lambda: P('shadow', 'frost/shadow', (0, sy, 216), (0, 180, 0), FM_SIZE)  # noqa: E731
    d = shot('wj03_took', ST, 'frost_night', lights=BEAM, setStrip=BLACK, hug=['kai', 'theo'], close=True)
    d['props'] = [BUSP(), SH(), FMS()]
    d['actors'] = [kai(KS, 140, poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='hug')]), theo_sit()]
    d['camera'] = dict(keys=MS('kai', d['T'], 100, dist=8.0, push_=1.0), handheld=0.08)
    d['dirs'] = {'kai': '0>determined', 'theo': '0>teary'}

    d = shot('wj04_wrapped', ST, 'frost_night', lights=BEAM, setStrip=BLACK, hug=['kai', 'theo'])
    d['props'] = [BUSP(), SH(), FMS()]
    d['actors'] = [kai(KS, 140, tee=True, poses=[dict(t=0, pose='pat')]), theo_sit(wrapped=True, rot=160, look=[dict(t=0, yaw=0, pitch=-14)])]
    d['camera'] = dict(keys=push(d['T'], at(4.4, 193.6, 4.0), at(3.1, 205.4, 2.4), 48, d=1.2), handheld=0.08)
    d['dirs'] = {'kai': '0>smile_small', 'theo': '0>awe'}

    d = shot('wj05_here', ST, 'frost_night', lights=BEAM, setStrip=BLACK, close=True, talk=True, say=[('kai', 20, 'here', 20, 'jacket')])
    d['props'] = [BUSP(), SH()]
    d['actors'] = [kai(KS, 140, tee=True, poses=[dict(t=0, pose='pat')], look=[dict(t=0, yaw=0, pitch=12)])]
    d['camera'] = dict(keys=CU('kai', d['T'], 150, dist=5.6, push_=0.8), handheld=0.08, focus='kai.Head')
    d['dirs'] = {'kai': '0>smile_small, jacket>determined_grin'}

    # ================= 21-22: he stopped shaking, and I started; big loud shivers, the kind you can't hide
    d = shot('wk01_stopped', ST, 'frost_night', lights=BEAM, setStrip=BLACK, close=True)
    d['props'] = [BUSP(), SH()]
    d['actors'] = [theo_sit(wrapped=True, look=[dict(t=0, yaw=0, pitch=-12)])]
    d['camera'] = dict(keys=MS('theo', d['T'], 236, dist=8.0, push_=0.8), handheld=0.06, focus='theo.Head')
    d['dirs'] = {'theo': '0>relieved'}

    d = shot('wk02_started', ST, 'frost_night', lights=BEAM, setStrip=BLACK, close=True)
    d['props'] = [BUSP(), SH()]
    d['actors'] = [kai(KS, 140, tee=True, poses=[dict(t=0, pose='stand'), dict(t=0.2, pose='cower')])]
    d['bursts'] = [breath(0.2, [KS[0] - 0.6, KS[1] + 4.6, KS[2] + 0.6])]
    d['camera'] = dict(keys=CU('kai', d['T'], 150, dist=6.0, push_=0.6), handheld=0.1, shake=[dict(t=0.2, amp=0.06, dur=0.6)], focus='kai.Head')
    d['dirs'] = {'kai': '0>sweat_nervous'}

    d = shot('wk03_shivers', ST, 'frost_night', lights=BEAM, setStrip=BLACK, close=True)
    d['props'] = [BUSP(), SH()]
    d['actors'] = [kai(KS, 140, tee=True, poses=[dict(t=0, pose='cower')])]
    d['bursts'] = [breath(0.1, [KS[0] - 0.6, KS[1] + 4.6, KS[2] + 0.6]), breath(0.6, [KS[0] - 0.6, KS[1] + 4.6, KS[2] + 0.6])]
    d['camera'] = dict(keys=CU('kai', d['T'], 120, dist=4.8, push_=0.4), handheld=0.15, shake=[dict(t=0.0, amp=0.1, dur=1.2)], focus='kai.Head')
    d['dirs'] = {'kai': '0>gritted, shivers>sweat_nervous'}

    d = shot('wk04_hide', ST, 'frost_night', lights=BEAM, setStrip=BLACK, pitch_ok=True, hug=['kai', 'theo'])
    d['props'] = [BUSP(), SH(), FMS(rot=110)]
    d['actors'] = [kai(KS, 140, tee=True, poses=[dict(t=0, pose='cower')]), theo_sit(wrapped=True, rot=165, look=[dict(t=0, yaw=0, pitch=-12)])]
    d['camera'] = dict(keys=push(d['T'], at(1.0, 192.6, 3.0), at(3.0, 210.0, 5.2), 52, d=1.2), handheld=0.08)
    d['dirs'] = {'kai': '0>sweat_nervous', 'theo': '0>shocked_big'}

    # ================= 23-24: the Frost Man turned; bent down; his face right in front of mine; frozen-lake eyes; he blew
    d = shot('wl01_turned', ST, 'frost_night', lights=BEAM, setStrip=BLACK, pitch_ok=True)
    tt = R(d, 'turned', 23)
    d['props'] = [BUSP(), SH(), keyed('fm', 'frost/frost_man', [(0, at(*FM_PLAZA), (0, 110, 0)), (max(0.05, tt - 0.2), at(*FM_PLAZA), (0, 110, 0)),
                                                              (tt + 0.5, at(*FM_PLAZA), (0, 200, 0)), (d['T'], at(*FM_PLAZA), (0, 196, 0))], size=FM_SIZE)]
    d['camera'] = dict(keys=push(d['T'], at(-3.0, 158.0, 6.0), at(0, 224.0, 32.0), 52, d=8.0), handheld=0.06, shake=[dict(t=tt + 0.3, amp=0.15, dur=0.4)])

    d = shot('wl02_bent', ST, 'frost_night', lights=BEAM, setStrip=BLACK, pitch_ok=True, hug=['kai', 'theo'])
    d['props'] = [BUSP(), SH(), keyed('fm', 'frost/frost_man', [(0, at(*FM_PLAZA), (0, 196, 0)), (d['T'] + 0.3, at(*FM_PLAZA), (-38, 196, 0))], size=FM_SIZE)]
    d['actors'] = [kai(KS, 160, tee=True, poses=[dict(t=0, pose='cower')], look=[dict(t=0, yaw=0, pitch=-35)]),
                   theo_sit(wrapped=True, look=[dict(t=0, yaw=0, pitch=-30)])]
    d['camera'] = dict(keys=push(d['T'], at(-38.0, 206.0, 8.0), at(0.0, 211.0, 18.0), 55, d=2.4), handheld=0.06)
    d['dirs'] = {'kai': '0>scared', 'theo': '0>huge_shock'}

    FHC = (KS[0] - 0.6, KS[1] + 4.6, KS[2] + 9.5)      # the giant face, right in front of mine
    FACE_L = lt((FHC[0], FHC[1], FHC[2] - 4), '#9fe4ff', 18, 14)
    d = shot('wl03_face', ST, 'frost_night', lights=BEAM + [FACE_L], setStrip=BLACK, close=True)
    d['props'] = [BUSP(), keyed('fh', 'frost/frost_head', [(0, (FHC[0], FHC[1] + 9.0, FHC[2] + 2.0), (0, 180, 0)), (0.9, FHC, (0, 180, 0)),
                                                          (d['T'] + 0.3, (FHC[0], FHC[1] - 0.2, FHC[2] - 0.3), (0, 180, 0))])]
    d['actors'] = [kai(KS, 0, tee=True, poses=[dict(t=0, pose='cower')], look=[dict(t=0, yaw=-10, pitch=-24), dict(t=0.9, yaw=-34, pitch=-2)])]
    d['camera'] = dict(keys=push(d['T'], (KS[0] - 13.0, KS[1] + 4.2, KS[2] + 0.4), (KS[0], KS[1] + 4.0, KS[2] + 1.8), 49, d=1.4), handheld=0.08)
    d['dirs'] = {'kai': '0>scared, mine>huge_shock'}

    d = shot('wl04_eyes', ST, 'frost_night', lights=BLK + [FACE_L], setStrip=BLACK, close=True, pitch_ok=True)
    d['props'] = [P('fh', 'frost/frost_head', FHC, (0, 180, 0))]
    ex = (FHC[0] + 0.2, FHC[1] + 0.6, FHC[2] - 5.6)
    d['camera'] = dict(keys=push(d['T'], (ex[0] + 1.2, ex[1], ex[2] - 9.0), (ex[0] - 1.2, ex[1], ex[2]), 44, d=2.4), handheld=0.04)
    d['qc_ignore'] = ['empty_frame']

    d = shot('wl05_breath', ST, 'frost_night', lights=BEAM + [FACE_L], setStrip=BLACK, close=True)
    d['props'] = [keyed('fh', 'frost/frost_head', [(0, FHC, (0, 180, 0)), (d['T'] + 0.3, (FHC[0], FHC[1] + 0.6, FHC[2] + 0.8), (-8, 180, 0))])]
    d['actors'] = [kai(KS, 0, tee=True, poses=[dict(t=0, pose='cower')])]
    d['camera'] = dict(keys=CU('kai', d['T'], 35, dist=3.6, push_=0.4), handheld=0.08, focus='kai.Head')
    d['dirs'] = {'kai': '0>huge_shock'}

    d = shot('wl06_blew', ST, 'frost_night', lights=BLK + [lt((KS[0], KS[1] + 4, KS[2] + 2), '#ffffff', 60, 30, [(0, 0.0), (0.3, 0.2), (0.5, 1.0), (1.0, 1.6)])],
             setStrip=BLACK, close=True, pitch_ok=True)
    tw = R(d, 'white', 24)
    d['props'] = [P('fh', 'frost/frost_head', (FHC[0], FHC[1] + 0.6, FHC[2] + 0.8), (-4, 180, 0)), snow(d['T'], KS[0], 20, KS[2] + 4, fast=True)]
    d['actors'] = [kai(KS, 0, tee=True, poses=[dict(t=0, pose='cower'), dict(t=0.25, pose='recoil')])]
    mouth = [FHC[0], FHC[1] - 3.0, FHC[2] - 5.0]
    d['bursts'] = [sparkle(0.1 + 0.08 * k, [mouth[0], mouth[1], mouth[2] - 1.5 * k], '#ffffff', 60, 0.5 + 0.08 * k, 2.0 + 0.6 * k, 1.4) for k in range(6)] + \
                  [sparkle(tw - 0.1 + 0.05 * k, [KS[0], KS[1] + 4.0, KS[2] - 4.0 + k], '#ffffff', 120, 1.2, 4.5, 1.6) for k in range(4)]
    d['camera'] = dict(keys=push(d['T'], (KS[0] - 4.0, KS[1] + 4.6, KS[2] - 4.0), (KS[0] + 0.4, KS[1] + 4.0, KS[2] + 4.0), 52, d=1.0), handheld=0.1,
                       shake=[dict(t=0.1, amp=0.3, dur=0.6), dict(t=tw, amp=0.45, dur=0.6)])
    d['dirs'] = {'kai': '0>huge_shock, white>sweat_nervous'}
    d['qc_ignore'] = ['empty_frame', 'face_back', 'face_blocked']

    # ================= 25-26: I should've been frozen; I wasn't cold; inside a dome of ice; warm; Grandpa was right
    DM = (KAI_B[0] + 2.2, KAI_B[1] + 2.4)
    DMP = at(*DM)
    IN = [lt((DMP[0], DMP[1] + 4.2, DMP[2]), '#ffd8a0', 12, 10), lt((DMP[0], DMP[1] + 2.0, DMP[2] - 6.0), '#9fe4ff', 14, 14)]
    KD, TD = (DMP[0] - 1.6, DMP[1], DMP[2] - 0.6), (DMP[0] + 1.7, round(DMP[1] - 1.43, 3), DMP[2] + 0.4)
    K2, T2 = (DMP[0] - 1.4, DMP[1], DMP[2] - 2.2), (DMP[0] + 1.3, round(DMP[1] - 1.43, 3), DMP[2] - 1.0)   # two-shots: Theo sits in front
    DOME = lambda: P('dome', 'frost/ice_dome', DMP, (0, 0, 0), 1.25)  # noqa: E731
    d = shot('wm01_frozen', ST, 'frost_night', lights=BLK + IN, setStrip=BLACK, close=True, cont={'break': True})
    d['props'] = [DOME()]
    d['actors'] = [kai(KD, 60, tee=True, poses=[dict(t=0, pose='cower')])]
    d['camera'] = dict(keys=CU('kai', d['T'], 70, dist=4.6, push_=0.4), handheld=0.04, focus='kai.Head')
    d['dirs'] = {'kai': '0>sleepy, been>sweat_nervous'}

    d = shot('wm02_notcold', ST, 'frost_night', lights=BLK + IN, setStrip=BLACK, close=True)
    d['props'] = [DOME()]
    d['actors'] = [kai(KD, 60, tee=True, poses=[dict(t=0, pose='cower'), dict(t=0.3, pose='look_up')], look=[dict(t=0, yaw=0, pitch=0), dict(t=0.3, yaw=-10, pitch=-20)])]
    d['camera'] = dict(keys=CU('kai', d['T'], 60, dist=4.6, push_=0.4), handheld=0.04, focus='kai.Head')
    d['dirs'] = {'kai': '0>awe, cold>sparkle_eyes'}

    d = shot('wm03_inside', ST, 'frost_night', lights=BLK + IN, setStrip=BLACK, hug=['kai', 'theo'])
    d['props'] = [DOME()]
    d['actors'] = [kai(K2, 20, tee=True, poses=[dict(t=0, pose='look_up')], look=[dict(t=0, yaw=-30, pitch=-12), dict(t=0.8, yaw=16, pitch=-12)]),
                   theo(T2, 10, wrapped=True, poses=[dict(t=0, pose='sit_hug')], look=[dict(t=0, yaw=-24, pitch=-14)])]
    d['camera'] = dict(keys=push(d['T'], (DMP[0] + 0.5, DMP[1] + 3.0, DMP[2] + 3.9), (DMP[0] - 0.06, DMP[1] + 3.3, DMP[2] - 1.4), 55, d=0.3), handheld=0.04)
    d['dirs'] = {'kai': '0>awe', 'theo': '0>awe'}

    d = shot('wm04_igloo', ST, 'frost_night', lights=BLK + IN, setStrip=BLACK, pitch_ok=True)
    d['props'] = [DOME()]
    d['props'] = [DOME(), BUSP(), snow(d['T'], DMP[0], 10, DMP[2])]
    d['lights'] = BLK + [lt((DMP[0], DMP[1] + 3.0, DMP[2] - 7.5), '#9fe4ff', 30, 14)]
    d['camera'] = dict(keys=push(d['T'], (DMP[0] - 6.0, DMP[1] + 5.0, DMP[2] - 28.0), (DMP[0], DMP[1] + 3.0, DMP[2]), 48, d=2.0), handheld=0.04)
    d['qc_ignore'] = ['empty_frame']

    d = shot('wm05_warm', ST, 'frost_night', lights=BLK + IN, setStrip=BLACK, hug=['kai', 'theo'])
    d['props'] = [DOME()]
    d['actors'] = [kai(K2, 20, tee=True, poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='happy_bounce')]),
                   theo(T2, 10, wrapped=True, poses=[dict(t=0, pose='sit_hug')], look=[dict(t=0, yaw=-24, pitch=-12)])]
    d['camera'] = dict(keys=push(d['T'], (DMP[0] + 0.6, DMP[1] + 3.0, DMP[2] + 3.9), (DMP[0], DMP[1] + 3.3, DMP[2] - 1.4), 55, d=0.5), handheld=0.04)
    d['dirs'] = {'kai': '0>grin, warm>squint_laugh', 'theo': '0>happy'}

    # memory insert (day, the igloo): Grandpa ("Grandpa was right")
    d = shot('wm06_right', ST, 'snow_day', lights=ST_DAY, close=True, cont={'break': True})
    d['props'] = [P('igloo', 'frost/igloo', IGLOO, (0, 0, 0))]
    d['actors'] = [grandpa(gb, -20, poses=[dict(t=0, pose='hands_hips')])]
    d['camera'] = dict(keys=CU('grandpa', d['T'], -10, dist=5.6, push_=0.8), handheld=0.06, focus='grandpa.Head')
    d['dirs'] = {'grandpa': '0>wink'}

    d = shot('wm07_think', ST, 'frost_night', lights=BLK + IN, setStrip=BLACK, close=True, cont={'break': True})
    d['props'] = [DOME()]
    d['actors'] = [kai(KD, 60, tee=True, poses=[dict(t=0, pose='stand')], look=[dict(t=0, yaw=0, pitch=0)])]
    d['camera'] = dict(keys=CU('kai', d['T'], 70, dist=4.8, push_=0.5), handheld=0.04, focus='kai.Head')
    d['dirs'] = {'kai': '0>smile_small, warmer>squint_laugh'}

    # ================= 27-28: more domes up and down the street; everyone caught outside; fifty years; he was saving them
    DL = dome_lights()
    d = shot('wn01_through', ST, 'frost_night', lights=BLK + [lt(at(DM[0], DM[1], 5), '#9fe4ff', 40, 16)], setStrip=BLACK, pitch_ok=True)
    d['props'] = [DOME(), BUSP(), FMS(), snow(d['T'], 0, 10, 196, fast=True)]
    d['camera'] = dict(keys=push(d['T'], at(-4.0, 186.0, 6.0), at(DM[0], DM[1], 2.0), 50, d=1.6), handheld=0.05)

    d = shot('wn02_domes', ST, 'frost_night', lights=BLK + DL, setStrip=BLACK, pitch_ok=True)
    d['props'] = [dome(i, x, z) for i, (x, z) in enumerate(DOMES)] + [DOME(), FMS()]
    d['camera'] = dict(keys=[cam(0, at(16, 214, 26), at(0, 110, -4), 52), cam(d['T'], at(16, 210, 30), at(0, 100, -8), 52, ease='inOutSine')], handheld=0.04)

    MZ = DOMES[1]
    d = shot('wn03_everyone', ST, 'frost_night', lights=BLK + dome_lights(40, 90) + [lt(at(MZ[0] + 1.0, MZ[1] - 2.0, 5.0), '#ffd8a0', 7, 9)], setStrip=BLACK)
    d['props'] = [dome(1, *MZ, size=1.3)]
    d['actors'] = [mailman(at(MZ[0] - 1.2, MZ[1] + 2.1), 150, look=[dict(t=0, yaw=-8, pitch=-10), dict(t=0.7, yaw=10, pitch=-6)])]
    d['camera'] = dict(keys=on('mailman', d['T'], 150, dist=3.5, fov=55, dy=0.1, push_=0.2, yaw2=144, pitch=0), handheld=0.04, focus='mailman.Head')
    d['dirs'] = {'mailman': '0>awe, everyone>sparkle_eyes'}

    d = shot('wn04_fifty', ST, 'frost_night', lights=BLK + DL, setStrip=BLACK, pitch_ok=True)
    d['props'] = [FMS(), DOME()] + [dome(i, x, z) for i, (x, z) in enumerate(DOMES[5:7], 5)]
    d['camera'] = dict(keys=push(d['T'], at(6.0, 176.0, 2.0), (0, fm_head_y(FM_PLAZA[1]) - 8, FM_PLAZA[1]), 52, d=3.0), handheld=0.05)

    hc = (0.0, fm_head_y(FM_PLAZA[1]), FM_PLAZA[1])
    d = shot('wn05_wasnt', ST, 'frost_night', lights=BLK + [lt((hc[0], hc[1], hc[2] - 14), '#9fe4ff', 50, 30)], setStrip=BLACK, close=True, pitch_ok=True)
    d['props'] = [FMS()]
    d['camera'] = dict(keys=push(d['T'], (hc[0] + 6.0, hc[1] - 1.0, hc[2] - 30.0), (hc[0], hc[1] - 1.0, hc[2]), 46, d=4.0), handheld=0.04)
    d['qc_ignore'] = ['empty_frame']

    d = shot('wn06_saving', ST, 'frost_night', lights=BLK + DL, setStrip=BLACK, pitch_ok=True)
    d['props'] = [FMS(), DOME()] + [dome(i, x, z) for i, (x, z) in enumerate(DOMES[4:7], 4)] + [snow(d['T'], 0, 20, 200, fast=True)]
    d['bursts'] = [frost(0.1, [DMP[0], DMP[1] + 6, DMP[2]], 30, 4.0, 0.3, 1.2)]
    d['camera'] = dict(keys=push(d['T'], at(-12.0, 128.0, 30.0), at(0, 214.0, 22.0), 55, d=6.0), handheld=0.04)

    # ================= 29: morning: the domes melted; Theo walked out in my jacket; nobody called him Popsicle again
    d = shot('wo01_morning', ST, 'golden_hour', lights=ST_DAY, pitch_ok=True, cont={'break': True})
    tm_ = R(d, 'melted', 29)
    d['props'] = [dome(i, x, z, sink=[(0, 0.0), (max(0.05, tm_ - 0.4), 0.0), (d['T'] + 0.3, 3.2)]) for i, (x, z) in enumerate(DOMES)] + [BUSP()]
    d['camera'] = dict(keys=push(d['T'], at(0, 210, 16), at(0, 100, 2), 50, d=4.0), handheld=0.04)

    d = shot('wo02_theo', ST, 'golden_hour', lights=ST_DAY)
    TP = at(DM[0] - 2.4, DM[1] - 10.0)
    t0_ = at(DM[0] - 0.6, DM[1] - 7.0)
    d['props'] = [BUSP(), keyed('dome', 'frost/ice_dome', [(0, at(DM[0], DM[1], -5.0), (0, 0, 0)), (d['T'] + 0.3, at(DM[0], DM[1], -7.5), (0, 0, 0))], size=1.25),
]
    d['actors'] = [theo(t0_, 200, wrapped=True, poses=[dict(t=0, pose='walk')], look=[dict(t=0, yaw=6, pitch=-10)], move=walkto(t0_, TP, 0.0, d['T'] + 0.3, 200)),
                   kai(at(DM[0] + 3.8, DM[1] - 7.4), 215, tee=True, poses=[dict(t=0, pose='clap')])]
    d['camera'] = dict(keys=on('theo', d['T'], 236, dist=10.4, fov=44, dy=-1.1, push_=1.6, yaw2=222), handheld=0.9)
    d['dirs'] = {'theo': '0>grin', 'kai': '0>happy'}

    d = shot('wo03_popsicle', ST, 'golden_hour', lights=ST_DAY)
    ks_ = [((-4.9, 1.6), 150, 'cheer'), ((-3.6, 7.0), 170, 'clap'), ((5.3, 2.0), 215, 'happy_bounce')]
    d['actors'] = [theo(TP, 180, wrapped=True, poses=[dict(t=0, pose='stand'), dict(t=0.4, pose='cheer')], look=[dict(t=0, yaw=-16, pitch=-12)])] + \
                  [extra(i, at(TP[0] + dx, TP[2] + dz), r, pose=p, face='yell_happy', seed=7, kid_=True) for i, ((dx, dz), r, p) in enumerate(ks_)] + \
                  [cameo(at(TP[0] + 4.0, TP[2] + 9.5), 185, poses=[dict(t=0, pose='wave')])]   # EGG: the look-alike, still on his side quest
    d['camera'] = dict(keys=push(d['T'], at(TP[0] + 0.6, TP[2] - 14.5, 4.4), at(TP[0] + 0.3, TP[2], 3.4), 50, d=1.6), handheld=0.06)
    d['dirs'] = {'theo': '0>squint_laugh', '*': '0>yell_happy', 'parka': '0>happy'}

    # ================= 30: the Frost Man was gone; in our yard stood Grandpa: no jacket, frost in his eyebrows; he winked
    d = shot('wp01_gone', ST, 'golden_hour', lights=ST_DAY, pitch_ok=True)
    d['props'] = [fp(i, x, z, r) for i, (x, z, r) in enumerate(((5, 212, 150), (12, 224, 160), (16, 238, 170), (19, 254, 175)))]
    d['camera'] = dict(keys=push(d['T'], at(18, 194, 8), at(17, 250, 1), 48, d=3.0), handheld=0.04)

    GPY = (3.0, 0.0, 6.0)
    d = shot('wp02_yard', ST, 'golden_hour', lights=ST_DAY, cont={'break': True})
    d['props'] = [P('igloo', 'frost/igloo', IGLOO, (0, 0, 0))]
    d['actors'] = [grandpa(GPY, 0, frost=True, poses=[dict(t=0, pose='hands_hips')])]
    d['camera'] = dict(keys=push(d['T'], (-0.6, 4.6, 24.0), (2.2, 4.0, 6.0), 46, d=3.4), handheld=0.05)
    d['dirs'] = {'grandpa': '0>smile_small'}

    d = shot('wp03_nojacket', ST, 'golden_hour', lights=ST_DAY)
    d['props'] = [P('igloo', 'frost/igloo', IGLOO, (0, 0, 0))]
    d['actors'] = [grandpa(GPY, 0, frost=True, poses=[dict(t=0, pose='hands_hips')])]
    d['camera'] = dict(keys=MS('grandpa', d['T'], 20, dist=9.0, push_=1.4), handheld=0.05)
    d['dirs'] = {'grandpa': '0>smile_small'}

    d = shot('wp04_brows', ST, 'golden_hour', lights=ST_DAY, close=True)
    d['actors'] = [grandpa(GPY, 0, frost=True, poses=[dict(t=0, pose='hands_hips')])]
    d['bursts'] = [sparkle(0.2, [GPY[0], 5.6, GPY[2] + 0.9], '#dff6ff', 14, 0.08, 0.6, 0.8)]
    d['camera'] = dict(keys=CU('grandpa', d['T'], 5, dist=4.4, dy=0.55, push_=0.8), handheld=0.04, focus='grandpa.Head')
    d['dirs'] = {'grandpa': '0>smile_small'}

    d = shot('wp05_wink', ST, 'golden_hour', lights=ST_DAY, close=True)
    d['actors'] = [grandpa(GPY, 0, frost=True, poses=[dict(t=0, pose='hands_hips')])]
    d['camera'] = dict(keys=CU('grandpa', d['T'], -5, dist=5.0, dy=0.4, push_=0.6), handheld=0.04, focus='grandpa.Head')
    d['dirs'] = {'grandpa': '0>smile_small, winked>wink'}

    # ================= 31: so now, when the footsteps start, I tell the new kids the only rule that matters (-> the hook frame)
    NK = [((6.0, 1.6), -160), ((2.8, 1.4), 160)]
    SB = [P(f'sb{i}', 'forget/sleeping_bag', (x, 0.0, z + 0.4), (0, 0, 0)) for i, ((x, z), r) in enumerate(NK)]
    CROWN = P('egg_crown', 'king/crown', (2.2, 2.1, -2.2), (0, 20, 0), 0.8)   # EGG (crossover): the little gold crown from Short King, on the bed

    def newkids():
        return [dict(id=f'nk{i}', asset=BODIES[(i * 5 + 2) % len(BODIES)], pos=[x, round(0.3 - 1.88, 3), z], rotY=r, scale=0.84,
                     poses=[dict(t=0, pose='sit_hug')], look=[dict(t=0, yaw=0, pitch=0)], blink=True, idle=1.0, phase=0.3 * i)
                for i, ((x, z), r) in enumerate(NK)]
    KR = (4.4, 0.17, -2.2)        # sitting on the edge of my bed
    d = shot('wq01_footsteps', RM, 'night_room', lights=ROOM_Q, cont={'break': True})
    d['props'] = SB + [P('rim', 'frost/frost_rim', (WIN[0], WIN[1], WIN[2] + 0.35)), CROWN]
    d['actors'] = [kai(KR, 0, tee=True, flash=True, poses=[dict(t=0, pose='sit')])] + newkids()
    d['camera'] = dict(keys=push(d['T'], (6.4, 4.2, 10.0), (4.2, 3.5, -1.5), 48, d=1.8, side=-0.8), handheld=0.06, shake=[dict(t=R(d, 'footsteps', 31), amp=0.1, dur=0.3)])
    d['dirs'] = {'kai': '0>smirk_cool', 'nk0': '0>sweat_nervous', 'nk1': '0>shocked_big'}
    d['qc_ignore'] = ['face_back']

    d = shot('wq02_tell', RM, 'night_room', lights=ROOM_Q, close=True, talk=True, say=[('kai', 31, 'i', 31, 'kids')])
    d['props'] = SB + [CROWN]
    d['actors'] = [kai(KR, 0, tee=True, flash=True, poses=[dict(t=0, pose='sit')], look=[dict(t=0, yaw=0, pitch=5)])]
    d['camera'] = dict(keys=CU('kai', d['T'], 0, dist=5.0, push_=0.6), handheld=0.06, focus='kai.Head')
    d['dirs'] = {'kai': '0>smirk_cool'}

    # the last shot: from the kids the camera swings to the window and lands on the hook camera (loops into wa01)
    d = shot('wq03_rule', RM, 'night_room', lights=ROOM_Q, pitch_ok=True)
    T = d['T']
    d['props'] = SB + [CROWN, appear('fh', 'frost/frost_head', FH_EYE, round(max(0.05, d['dur'] - 0.45), 3)), P('rim', 'frost/frost_rim', (WIN[0], WIN[1], WIN[2] + 0.35))]
    d['actors'] = [kai(KR, 0, tee=True, flash=True, poses=[dict(t=0, pose='sit')], look=[dict(t=0, yaw=0, pitch=5)])] + newkids()
    d['camera'] = dict(keys=[cam(0, (6.0, 4.0, 7.0), (4.4, 3.4, -1.0), 46), cam(round(d['dur'] - 0.1, 3), HOOK0['pos'], HOOK0['target'], HOOK0['fov'], ease='inOutSine'),
                             cam(T, HOOK0['pos'], HOOK0['target'], HOOK0['fov'])], handheld=0.05)
    d['dirs'] = {'kai': '0>smirk_cool, rule>sweat_nervous', 'nk0': '0>huge_shock', 'nk1': '0>sweat_nervous'}
    d['qc_ignore'] = ['face_back']

    return SHOTS


# ------------------------------------------------------------------ edit (edit.py) + main
def ws_(word, line, k=0, dt=0.0):
    try:
        return round(wt(word, line, k) + dt, 3)
    except IndexError:
        return round(LINES[line]['start'] + dt, 3)


ICE, WARM, RED = '#8fe4ff', '#ffb040', '#ff6a5a'
KEYWORDS = {'SHIVER': ICE, 'SHIVER.': ICE, 'SHIVERS': ICE, 'SHIVERS,': ICE, 'FROST': ICE, 'MAN': ICE, "MAN'S": ICE, 'FREEZES': ICE, 'FROZEN': ICE,
            'SNOW': ICE, 'ICE': ICE, 'IGLOO': ICE, 'DOME': ICE, 'DOMES': ICE, 'LAKES': ICE, 'WHITE': '#ffffff', 'CRUNCH': RED,
            'JACKET': WARM, 'JACKETS': WARM, 'WARM': WARM, 'WARMER': WARM, 'HEATER': WARM, 'GRANDPA': '#7affc8', 'THEO': '#ff9ad0', "THEO'S": '#ff9ad0',
            'POPSICLE': '#ff9ad0', 'PICKLES': '#9aff7a', 'FIFTY': '#c8b8ff', 'SAVING': '#7affc8', 'WINKED': '#7affc8', 'RULE': '#ffcd40', 'FLASHLIGHT': WARM}
WHIP_IN = {'wg01_crunch', 'wg02_crunch', 'wg03_crunch', 'wj01_crunch', 'wl06_blew'}   # the Crunches and the blow (impacts)


def write_edit(rows, sets):
    fr = lambda t: round(round(t * FPS) / FPS, 4)  # noqa: E731
    shots = []
    for i, (name, t0, t1, *_) in enumerate(rows):
        s = dict(file=f'{name}.mp4', dur=round(fr(t1) - fr(t0), 4))
        if i and name in WHIP_IN:
            s['in'] = 'whip'
        elif i and sets[i][:2] != sets[i - 1][:2]:
            s['in'], s['frames'] = 'dissolve', 6     # location / time change: a short cross-fade
        else:
            s['in'] = 'cut'
        shots.append(s)
    # SFX: click / chime / ting only ("Crunch" = ting + click under the camera shake)
    crunch = [ws_('crunch', 13, k) for k in range(3)] + [ws_('crunch', 19)]
    sfx = [dict(kind='chime', t=ws_('shiver', 0), vol=0.4),
           dict(kind='ting', t=ws_('freezes', 1, dt=0.1), vol=0.5),
           dict(kind='ting', t=ws_('pickles', 4), vol=0.35),
           dict(kind='click', t=ws_('igloo', 6), vol=0.4),
           dict(kind='ting', t=ws_('popsicle', 10), vol=0.4),
           dict(kind='click', t=ws_('broke', 11), vol=0.7),
           dict(kind='click', t=ws_('out', 12), vol=0.6),
           *[dict(kind='click', t=round(t, 3), vol=0.8) for t in crunch], *[dict(kind='ting', t=round(t + 0.02, 3), vol=0.45) for t in crunch],
           dict(kind='click', t=ws_('banged', 15), vol=0.6), dict(kind='click', t=ws_('banged', 15, dt=0.3), vol=0.6),
           dict(kind='click', t=ws_('flashlight', 17), vol=0.5),
           dict(kind='chime', t=ws_('lakes', 23), vol=0.45),
           dict(kind='chime', t=ws_('white', 24), vol=0.6),
           dict(kind='chime', t=ws_('dome', 26), vol=0.45),
           dict(kind='ting', t=ws_('domes', 27), vol=0.4),
           dict(kind='chime', t=ws_('melted', 29), vol=0.4),
           dict(kind='ting', t=ws_('winked', 30), vol=0.5),
           dict(kind='click', t=ws_('footsteps', 31), vol=0.5)]
    lab = lambda t0, t1, txt, col='#ffffff', size=92: dict(t0=round(t0, 2), t1=round(t1, 2), y=0.16, lines=[dict(text=txt, size=size, color=col)])  # noqa: E731
    cards = [lab(0.0, 1.3, 'SHIVER', ICE, 130),
             *[lab(t - 0.02, t + 0.5, 'CRUNCH', RED, 110) for t in crunch[:3]],
             lab(ws_('winked', 30, dt=-0.05), ws_('winked', 30, dt=0.95), '\U0001F474 or \u26C4?', '#ffffff', 110)]   # owner: either/or beat over the wink
    E = dict(name='frost', fps=FPS, size=[1080, 1920], lines=[L['text'] for _, L in sorted(LINES.items())],
             voice=dict(segments=[[0.0, END]]), shots=shots, tail=TAIL, sfx=sfx,
             music=dict(volume=0.16, start=0), captions=dict(y=0.6, size=104, colors=KEYWORDS), cards=cards)
    json.dump(E, open(f'{RENDER}/shots/edit_frost.json', 'w'), indent=1)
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
    if '--no-edit' not in sys.argv:
        write_edit(rows, sets)
