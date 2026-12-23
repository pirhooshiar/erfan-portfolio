"""In This Town, Every Morning, One Kid Is Secretly the Thief: shot generator -> roblox-shorts/render/shots/role/*.json + shots/edit_role.json.

Regenerate (from roblox-shorts/render): python3 shots/role_src/make_role.py && python3 continuity.py shots/role --write
(then python3 qc_check.py shots/role). rw.json here = Scribe words of the approved narration (Adam, 101.6 s, not
re-voiced), aligned 1:1 to the script lines (studio/scripts/2026-12-22/hit_scripts_v3.md, Script 1).

Built like The Lightest House (shots/lightest_src/make_lightest.py: the same faces / feet / camera / edit code).
Cast: the narrator "I" (cast v2 leo, never named), Owen (role/owen: grey hoodie, hood DOWN, the Thief), Ruby (cast v2
mia, auburn hair: the new girl, secretly the Ghost), Danny (role/danny: covered in dog hair) + his six dogs
(forget/dog) + the gray bandaid cat (lightest/cat), Noodle (role/noodle, a dachshund), the baker (gus in whites +
role/donut_hat, role/donuts under it), Mr. Fig (grandpa) + his piano (lightest/piano) chained to his tree.
The Ghost has no body: floating chalk (role/chalk), a tugged sleeve, chalk arrows (role/arrow), footprints, a dent
in the air (role/ripple). The role cards (role/card_*) flip as their line is read.
Places: role/town (one summer street: our house + steps, Owen's house + GARAGE, Danny's yard, the bakery, Mr. Fig's
tree), p1v4/room_kai (my bedroom), colors/classroom (+ role/board_text, the freeze-frame chalkboard).
Looks: golden_hour = dawn (the hook, the bedroom, the morning steps, the loop), sunny_day = the search, sky_dusk =
sunset (the guess and the reveal).
Cold open (owner, Dec 23): shots 1-3 under line 1 are the climax flash-forward: the hook frame, then (sunset) the chalk
floating up and drawing the giant arrow with the town frozen (the target off-frame: no Owen, no garage), then a push-in
on my stunned face; a whip back to the setup (the role cards).
Owner rules: the hook frame (0-1.16 s: dawn, three huge glowing cards over the rooftops (gold star, black mask,
see-through), my face lit gold in our window, "WHO?" card, slow push-in on the mask card) and the last shot ends on
the same camera (seamless loop); cuts every 1-1.5 s; mouths move only on 4 shots (Owen's "We'll find Noodle", Owen's
"The Ghost is messing with you", my "Owen. You're the Thief.", Owen's "I had to steal something"); a body width of
air between characters (the Noodle tackle is a marked hug); dissolves at location / time changes; whips on the
accusation and the tackle; the 3 fair clues held 0.5-1+ s and never pointed at (the red bone tip in Owen's hood on
the morning steps, "We'll find Noodle", every chalk arrow pointing at Owen's garage in the 0:52 wide);
Easter eggs (shots/role/EASTER_EGGS.md). Shot names start with 'r' + a letter.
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
OUT = f'{RENDER}/shots/role'
W = json.load(open(f'{HERE}/rw.json'))
WORDS = [w for w in W['words'] if w.get('type', 'word') == 'word']
LINES = {l['line']: l for l in W['lines']}
IDX = {**json.load(open(f'{RENDER}/assets/cast/index.json')), **json.load(open(f'{RENDER}/assets/cast/v2/index.json')),
       **json.load(open(f'{RENDER}/assets/role/cast.json'))}
BODIES = [f'cast/crowd_{i:02d}' for i in range(1, 13) if i not in (1, 11)]  # no headphones (owner)
FPS = 30
HANDLE = 0.3
END = 101.6
TAIL = 0.0           # "...every single morning. Because" runs straight back into "In this town" (loop)
AD = 1.1             # grown-ups
ZMAX = 32.5           # south-row house fronts are at z ~36: cameras stay south of the road but north of them
CAMK = 1.4           # orbit (close-up / medium) camera distance factor
WIDE = {'role/town': 1.3, 'p1v4/room_kai': 1.1, 'colors/classroom': 1.15}   # push cameras pulled back (portrait frames)
KID_H = 4.4


def wt(word, line, k=0):
    word = re.sub(r'[^a-z0-9]', '', word.lower())
    ws = [w for w in WORDS if w['line'] == line and re.sub(r'[^a-z0-9]', '', w['text'].lower()) == word]
    return ws[k]['start']


def c(word, line, k=0, dt=-0.08):
    return round(wt(word, line, k) + dt, 3)


CUTS = [
    # 0: HOOK; every morning; three kids wake up with a secret role: the Hero (card), the Thief (card), the Ghost (card)
    ('ra01_hook', 0.0), ('ra02_flash', c('three', 0)), ('ra03_face', c('secret', 0)),
    ('ra05_hero', c('the', 0)), ('ra06_thief', c('the', 0, 1)), ('ra07_ghost', c('the', 0, 2)),
    # 1: a card under your pillow; you can't tell anybody
    ('rb01_card', c('you', 1)), ('rb02_pillow', c('under', 1)), ('rb03_shh', c('and', 1)),
    # 2: the Thief has to steal one thing before sunset
    ('rc01_thief', c('the', 2)), ('rc02_sunset', c('one', 2)),
    # 3: the Ghost turns invisible all day, and can't say a single word
    ('rd01_ghost', c('the', 3)), ('rd02_word', c('and', 3)),
    # 4: the Hero gets one guess; point at the Thief, the stolen thing comes back; the wrong kid, gone forever
    ('re01_hero', c('and', 4)), ('re02_guess', c('one', 4)), ('re03_point', c('point', 4)), ('re04_back', c('and', 4, 1)),
    ('re05_wrong', c('point', 4, 1)), ('re06_gone', c('and', 4, 2)),
    # 5: everybody else gets a blank card, and acts suspicious anyway
    ('rf01_blank', c('everybody', 5)), ('rf02_sus', c('and', 5)),
    # 6: the baker hides his donuts in his hat; Mr. Fig chained his piano to a tree
    ('rg01_baker', c('the', 6)), ('rg02_hat', c('donuts', 6)), ('rg03_fig', c('mr', 6)), ('rg04_tree', c('piano', 6)),
    # 7: this morning I flipped my card; a gold star; Hero
    ('rh01_morning', c('this', 7)), ('rh02_flip', c('flipped', 7)), ('rh03_star', c('a', 7)), ('rh04_hero', c('hero', 7)),
    # 8: I looked at my dog's bed; empty; a black card with a little mask on it
    ('ri01_look', c('i', 8)), ('ri02_bed', c('bed', 8)), ('ri03_card', c('just', 8)), ('ri04_shock', c('little', 8)),
    # 9: the Thief took my dog, Noodle
    ('rj01_took', c('the', 9)), ('rj02_noodle', c('dog', 9)),
    # 10: I ran outside; my best friend Owen was already on my steps (CLUE 1: the bone tip in his hood)
    ('rk01_ran', c('i', 10)), ('rk02_owen', c('and', 10)), ('rk03_steps', c('was', 10)),
    # 11: "Don't worry, man. We'll find Noodle." (CLUE 2, spoken)
    ('rk04_worry', c('he', 11)), ('rk05_find', c('we\'ll', 11)),
    # 12: so we searched the whole town (the sponge guy checks the trash cans)
    ('rl01_search', c('so', 12)),
    # 13: suspect one: Danny, covered in dog hair; six dogs; all named Danny (+ the cat)
    ('rm01_danny', c('suspect', 13)), ('rm02_hair', c('he', 13)), ('rm03_six', c('but', 13)), ('rm04_named', c('they\'re', 13)),
    # 14: suspect two: Ruby, the new girl; she didn't show up to school at all (the chalkboard)
    ('rn01_ruby', c('suspect', 14)), ('rn02_new', c('the', 14)), ('rn03_desk', c('she', 14)),
    # 15: everybody said, "It's Ruby. The new kid is always the Thief."
    ('ro01_everybody', c('everybody', 15)), ('ro02_always', c('the', 15)),
    # 16: all day, weird stuff kept happening to me (the ice lady freezes her bike)
    ('rp01_weird', c('and', 16)), ('rp02_me', c('kept', 16)),
    # 17: my sleeve got tugged; chalk arrows on the sidewalk (CLUE 3); something invisible poked me in the back
    ('rq01_sleeve', c('my', 17)), ('rq02_arrows', c('chalk', 17)), ('rq03_garage', c('on', 17)), ('rq04_poke', c('something', 17)),
    ('rq05_back', c('poking', 17)),
    # 18: Owen: "Ignore it. That's just the Ghost messing with you."
    ('rr01_ignore', c('owen', 18)), ('rr02_ghost', c('that\'s', 18)),
    # 19: then the sun started going down
    ('rs01_sun', c('then', 19)),
    # 20: Danny's six dogs barking; Ruby still missing; Owen kept glancing at his house
    ('rt01_bark', c('danny\'s', 20)), ('rt02_missing', c('ruby', 20)), ('rt03_glance', c('owen', 20)), ('rt04_house', c('at', 20)),
    # 21: one guess; I raised my finger at Danny
    ('ru01_one', c('one', 21)), ('ru02_raise', c('i', 21)),
    # 22-23: a piece of chalk floated up off the ground, all by itself, and drew one giant arrow. Right at Owen.
    ('rv01_chalk', c('and', 22)), ('rv01b_float', c('floated', 22)), ('rv02_itself', c('all', 22)), ('rv03_drew', c('and', 22, 1)), ('rv04_owen', c('right', 23)),
    # 24: Owen laughed: "See? The Ghost is messing with you."
    ('rw01_laugh', c('owen', 24)), ('rw02_see', c('the', 24)),
    # 25-26: that's when it hit me; I never told Owen the Thief took Noodle
    ('rx01_hit', c('and', 25)), ('rx02_never', c('i', 26)), ('rx03_told', c('the', 26)),
    # 27-28: I looked at my best friend; I pointed; "Owen. You're the Thief."
    ('ry01_looked', c('i', 27)), ('ry02_pointed', c('and', 27)), ('ry03_thief', c('owen', 28)),
    # 29: the whole street went silent
    ('rz01_silent', c('the', 29)),
    # 30: from inside Owen's hood, something went squeak
    ('rA01_hood', c('then', 30)), ('rA02_squeak', c('something', 30)),
    # 31: Noodle's squeaky bone fell out; from Owen's garage, barking
    ('rB01_bone', c('noodle\'s', 31)), ('rB02_fell', c('bone', 31)), ('rB03_turn', c('and', 31)), ('rB04_garage', c('garage', 31)),
    # 32: Noodle came flying out and knocked me flat
    ('rC01_flying', c('noodle', 32)), ('rC02_flat', c('knocked', 32)),
    # 33: as the sun went down Ruby popped up next to me holding the chalk; the Ghost all day; poking me, helping me
    ('rD01_sundown', c('and', 33)), ('rD02_pop', c('ruby', 33)), ('rD03_chalk', c('holding', 33)), ('rD04_ghost', c('she\'d', 33)),
    ('rD05_poke', c('poking', 33)),
    # 34: Owen shrugged: "I had to steal something. At least I didn't steal from a stranger." (Forgive Owen? card)
    ('rE01_shrug', c('owen', 34)), ('rE02_had', c('i', 34)), ('rE03_least', c('at', 34)),
    # 35: Ruby says never trust him again; I still haven't decided
    ('rF01_ruby', c('ruby', 35)), ('rF02_him', c('trust', 35)), ('rF03_decided', c('i', 35, 1)),
    # 36: but I check his hood every single morning. Because (-> the hook frame)
    ('rG01_check', c('but', 36)), ('rG02_loop', c('every', 36)),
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
CAM_LOCKED = ('ra01_hook', 'ra02_flash', 'ra03_face', 'rG02_loop')


def roll_(keys, r0, r1):
    """A slight dutch tilt that settles (or grows) over the shot."""
    keys[0]['roll'], keys[-1]['roll'] = r0, r1
    return keys


def on(who, T, yaw, dist=5.6, fov=40, dy=-0.6, push_=0.6, yaw2=None, pitch=None, ox=0.0):
    dist, push_ = dist * CAMK, push_ * CAMK   # the v2 heads are big: every close-up sits 40% further back than in The Lightest House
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
    kw.setdefault('dist', 5.8)      # x CAMK
    kw.setdefault('dy', -0.6)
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



# ------------------------------------------------------------------ the places
TOWN, ROOM, SCH = 'role/town', 'p1v4/room_kai', 'colors/classroom'
DAWN, DAY, DUSK = 'golden_hour', 'sunny_day', 'sky_dusk'
WIN_IN = (3.1, 0.2, 1.2)            # a kid inside our house, face in the window (front wall z 2.5)
DOOR_IN = (-3.0, 0.2, 0.6)          # inside our front door
PORCH = (-3.0, 0.45, 3.9)           # on the porch deck in front of the door
STEP = (-0.6, 0.22, 5.8)            # Owen "on my steps" (right end of the step)
GHINGE = (30.5, 5.0, 2.62)          # the garage door's top hinge
G_IN = (30.5, 0.06, -0.8)           # Noodle inside the garage
FIG_TREE = (-13.5, 0.0, 31.0)
PIANO = (-16.9, 0.0, 30.4)
RACK = (-6.0, 0.08, 25.6)           # the bike rack (south sidewalk)
CANS = [(-13.0, 0.08, 9.6), (-15.0, 0.08, 9.6)]
BAKER_AT = (-55.5, 0.08, 10.4)
DANNY_YARD = (-39.0, 0.0, 5.0)
# the climax (on the road at sunset): me, Owen, Danny + dogs, the giant arrow between me and Owen
ME_C, OWEN_C, DANNY_C = (0.0, 0.0, 17.4), (8.2, 0.0, 15.4), (-7.4, 0.0, 15.6)
ARROW_Z = 15.6
# the GIANT chalk arrow (main session, Dec 23: bigger, one long arrow sweeping across the street): four wide strokes + head,
# from beside Danny past my feet to just short of Owen; flash-forward and climax share it exactly.
ARROW_S = 2.3
GSEGS = [(-4.6 + k * 2.3, ARROW_Z) for k in range(4)]
GHEAD = (GSEGS[-1][0] + 0.52 * ARROW_S, 0.06, ARROW_Z)


def arrow_times(T, t0=0.12, step=0.28):
    n = len(GSEGS) + 1
    step = min(step, (T - 0.35 - t0) / (n - 1))
    return [round(t0 + k * step, 3) for k in range(n)]


def giant_arrow(td=None):
    out = []
    for k, (x, z) in enumerate(GSEGS):
        pos = (x, 0.06, z)
        out.append(P(f'gs{k}', 'role/arrow_seg', pos, size=ARROW_S) if td is None else keyed(f'gs{k}', 'role/arrow_seg', hidden_until(td[k], pos), size=ARROW_S))
    out.append(P('gh', 'role/arrow_head', GHEAD, size=ARROW_S) if td is None else keyed('gh', 'role/arrow_head', hidden_until(td[-1], GHEAD), size=ARROW_S))
    return out


def arrow_chalk(td, T, start):
    """The floating chalk: from start down to the tail, then along each stroke as it appears, off past the tip."""
    ck = [(0, start[0], start[1]), (max(0.06, td[0] - 0.06), (GSEGS[0][0] - 1.0, 0.4, ARROW_Z), (0, 0, 40))]
    for k, t in enumerate(td):
        x = GSEGS[k][0] + 1.0 if k < len(GSEGS) else GHEAD[0] + 2.3
        ck.append((t + 0.1, (x, 0.4, ARROW_Z), (0, 0, 40)))
    ck.append((T, (GHEAD[0] + 2.6, 0.5, ARROW_Z + 0.4), (0, 0, 40)))
    return ck


def arrow_dust(td):
    return [chalkdust(t + 0.08, ((GSEGS[k][0] if k < len(GSEGS) else GHEAD[0] + 1.0), 0.2, ARROW_Z)) for k, t in enumerate(td)]
SIDEWALK_ARROWS = [(-46.0, 10.5), (-36.0, 10.5), (-26.0, 10.5), (-16.0, 10.5), (-6.0, 10.6), (4.0, 10.5), (13.0, 10.6), (22.0, 10.5)]
ROOM_L = [dict(pos=[0.0, 9.0, 3.0], color='#ffd8a0', intensity=26, dist=26), dict(pos=[-4.0, 7.0, -7.5], color='#ffb870', intensity=18, dist=14)]
SCH_L = [dict(pos=[0, 10.0, 0.0], color='#fff0d0', intensity=12, dist=26)]
GOLD_FACE = dict(pos=[3.1, 4.4, 3.4], color='#ffc23a', intensity=10, dist=5, accent=True)   # my face lit gold in our window
DUSK_L = [dict(pos=[9.5, 8.4, 9.6], color='#ffd08a', intensity=16, dist=18), dict(pos=[-9.5, 8.4, 9.6], color='#ffd08a', intensity=16, dist=18)]
BOARD = P('board', 'role/board_text', (-5.75, 5.9, -13.6))


def arrows(extra=()):
    out = [P(f'ar{i}', 'role/arrow', (x, 0.09, z), (0, 0, 0), size=1.9) for i, (x, z) in enumerate(SIDEWALK_ARROWS)]
    out += [P('ard0', 'role/arrow', (30.5, 0.09, 9.6), (0, 90, 0), size=1.9), P('ard1', 'role/arrow', (30.5, 0.09, 5.0), (0, 90, 0), size=1.9)]   # up the driveway to the door
    return out + list(extra)


def street(garage=0.0, cans=True, rack=True, piano=True, arrows_=False, door=0, extra=()):
    """Set dressing shared by the street shots: our door leaf, Owen's garage door (rot x), the piano chained to Mr. Fig's
    tree, the bike rack, the trash cans, (from 0:52) the chalk arrows on the sidewalk, all pointing at Owen's garage."""
    out = [P('d_ours', 'lightest/door_leaf', (-4.2, 0.2, 2.55), (0, door, 0)), P('gdoor', 'role/garage_door', GHINGE, (garage, 0, 0))]
    if piano:
        out += [P('piano', 'lightest/piano', PIANO, (0, 180, 0)), P('chain', 'role/chain', (FIG_TREE[0], 0.0, FIG_TREE[2]), (0, 0, 0))]
    if rack:
        out += [P('rack', 'role/bike_rack', RACK)]
    if cans:
        out += [P(f'can{i}', 'role/trash_can', p) for i, p in enumerate(CANS)] + [P(f'lid{i}', 'role/trash_lid', (p[0], p[1] + 1.6, p[2] - 0.8)) for i, p in enumerate(CANS)]
    if arrows_:
        out += arrows()
    return out + list(extra)


def dogs(centre, n=6, seed=0, face=0, spread=3.2, bark=False, size=0.55):
    """n dogs in a ring around centre (Danny), at least `spread` studs out so nobody stands in a dog."""
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        a = math.radians(-140 + k * 280 / max(1, n - 1))
        r = spread + 0.5 * (k % 2)
        x, z = centre[0] + math.sin(a) * r, centre[2] + math.cos(a) * r
        d = P(f'dog{k}', 'forget/dog', (x, centre[1], z), (0, face + rnd.uniform(-25, 25), 0), size=size)
        if bark:
            d['bob'] = dict(amp=0.12, hz=3.0 + k * 0.3)
        out.append(d)
    return out


CAT = lambda pos, rot=(0, 0, 0): P('cat', 'lightest/cat', pos, rot)  # noqa: E731


def card(id_, kind, pos, rot=(0, 0, 0), size=None, **kw):
    return P(id_, f'role/card_{kind}', pos, rot, size=size, **kw)


def flip(id_, kind, pos, t0, t1, size=None, y0=0.0, spin=180):
    """A card that turns from its back to its front (rot y spin -> 0) between t0 and t1, with a little lift."""
    p0 = (pos[0], pos[1] - y0, pos[2])
    return keyed(id_, f'role/card_{kind}', [(0, p0, (0, spin, 0)), (t0, p0, (0, spin, 0)), (t1, pos, (0, 0, 0)), (t1 + 3, pos, (0, 0, 0))], size=size)


def glowburst(t, pos, color='#ffd34d', n=30, spread=2.2, size=0.22, life=1.0):
    return sparkle(t, pos, color, n, size, spread, life)


def chalkdust(t, pos, n=14, spread=0.7):
    return sparkle(t, pos, '#f4f6f2', n, 0.12, spread, 0.7)


def ripple_at(t0, t1, pos, rot=(0, 0, 0), id_='rip'):
    """The dent in the air: the ripple rings pop in at t0 and sink away at t1 (parked far under the ground otherwise)."""
    hide = (pos[0], -40.0, pos[2])
    return keyed(id_, 'role/ripple', [(0, hide, rot), (t0 - 0.02, hide, rot), (t0, pos, rot), (t1, pos, (rot[0], rot[1] + 40, rot[2])),
                                      (t1 + 0.02, hide, rot), (t1 + 5, hide, rot)])


def hidden_until(t, pos, rot=(0, 0, 0)):
    return [(0, (pos[0], -40.0, pos[2]), rot), (t - 0.02, (pos[0], -40.0, pos[2]), rot), (t, pos, rot), (t + 9, pos, rot)]


# ------------------------------------------------------------------ cast
BONE_TIP = dict(asset='role/bone', on='Torso', offset=[0.28, 1.22, -0.62], rot=[0, 0, 62])
CHALK_HAND = dict(asset='role/chalk', on='RightArm', offset=[0, -2.05, 0.3], rot=[0, 90, 30])


def me(pos, rotY=0, **kw):
    return actor('leo', pos, rotY, id='me', **kw)


def owen(pos, rotY=0, bone=True, **kw):
    a = actor('owen', pos, rotY, **kw)
    if bone:
        a['props'] = a.get('props', []) + [dict(BONE_TIP)]
    return a


def ruby(pos, rotY=0, **kw):
    a = actor('mia', pos, rotY, id='ruby', **kw)
    a['wear'] = dict(a['wear'], hair='#8a2a1e', hairTip='#d0583a')
    return a


def danny(pos, rotY=0, **kw):
    return actor('danny', pos, rotY, **kw)


def baker(pos, rotY=0, hat_up=False, **kw):
    a = actor('gus', pos, rotY, id='baker', **kw)
    a['scale'] = AD
    a['wear'] = dict(a['wear'], top=dict(a['wear']['top'], color='#f6f2ea', shirt='#f6f2ea'), pants=dict(a['wear']['pants'], color='#e8e2d6'))
    if hat_up:
        a['props'] = a.get('props', []) + [dict(asset='role/donuts', on='Head', offset=[0, 0.62, 0], rot=[0, 0, 0]),
                                           dict(asset='role/donut_hat', on='RightArm', offset=[0, -2.3, 0.2], rot=[180, 0, 0])]
    else:
        a['props'] = a.get('props', []) + [dict(asset='role/donut_hat', on='Head', offset=[0, 0.62, 0], rot=[0, 0, 0])]
    return a


def fig(pos, rotY=0, **kw):
    a = actor('grandpa', pos, rotY, id='fig', **kw)
    a['scale'] = AD
    return a


def sponge(pos, rotY=0, **kw):
    a = actor('sponge_guy', pos, rotY, id='sponge', **kw)
    a['props'] = a.get('props', []) + [dict(asset='role/magnifier', on='RightArm', offset=[0, -2.0, 0.3], rot=[-70, 0, 0])]
    return a


def icel(pos, rotY=0, **kw):
    return actor('ice_lady', pos, rotY, id='icel', **kw)


def gi(pos, rotY=0, **kw):
    return actor('gi_guy', pos, rotY, id='gi', **kw)


def kid(i, pos, rotY=0, seed=0, **kw):
    a = extra(i, pos, rotY, seed=seed, **kw)
    a.setdefault('scale', 0.9)
    return a


# ------------------------------------------------------------------ the shots
# HOOK v2 (main session, Dec 23): LOW + CLOSE under our window, looking up: three HUGE glowing cards fill the top half,
# floating in front of our gable (tilted), my face BIG in the window in the lower third, gold from the star card;
# push-in on the mask card. (From this close the gable fills the width: no room for neighbours' rooftops.)
HOOK_EYE, HOOK_TGT = (4.0, 2.3, 13.0), (3.0, 12.0, -4.0)
HOOK_FOV = 64
HOOK_EYE2, HOOK_TGT2 = (3.6, 3.0, 11.4), (2.9, 12.8, -4.0)   # end of the push: in toward the mask card, still holding my face
HOOK_CARDS = [card('hs', 'star', (1.3, 7.6, 6.1), (20, 30, 10), size=2.0), card('hm', 'mask', (3.6, 8.0, 7.2), (24, 0, -5), size=2.3),
              card('hg', 'ghost', (5.8, 7.6, 5.9), (20, -30, -9), size=2.0)]
HOOK_GLOW = [dict(pos=[1.8, 6.6, 7.2], color='#ffc23a', intensity=8, dist=4.5, accent=True),
             dict(pos=[5.4, 6.6, 7.0], color='#aeeaff', intensity=6, dist=3.5, accent=True)]
HOOK_FACE = dict(pos=[2.7, 5.0, 3.4], color='#ffa418', intensity=20, dist=4.0, accent=True)   # the star card's gold on my face


def hook_cam(T):
    return [cam(0, HOOK_EYE, HOOK_TGT, HOOK_FOV), cam(T, HOOK_EYE2, HOOK_TGT2, HOOK_FOV, ease='inOutSine')]


def ghost_shimmer(T, step=0.22):
    p = HOOK_CARDS[2]['pos']
    return [sparkle(0.05 + k * step, (p[0], p[1], p[2] + 0.3), '#bff0ff', 8, 0.09, 1.4, 0.5) for k in range(int(T / step) + 1)]


def hook_cards(T, rise=None):
    """The three cards over the rooftops, bobbing a little; rise=(t0, t1): they come up from behind the roof first."""
    out = []
    for k, cd in enumerate(HOOK_CARDS):
        p, r = cd['pos'], cd['rot']
        ks = []
        if rise:
            ks.append((0, (p[0], p[1] - 9.0, p[2] - 2.0), r))
            ks.append((rise[0] + 0.12 * k, (p[0], p[1] - 9.0, p[2] - 2.0), r))
            ks.append((rise[1], p, r))
        else:
            ks.append((0, p, r))
        ks.append((T + 1.0, (p[0], p[1] + 0.18, p[2]), (r[0], r[1] + 3, r[2] + (2 if k != 1 else 0))))
        out.append(keyed(cd['id'], cd['asset'], ks, size=cd['size']))
    return out


def build():
    SHOTS.clear()

    # ================= 0: HOOK FRAME: dawn over the town, three huge glowing cards over the rooftops, my face lit gold in our window
    d = shot('ra01_hook', TOWN, DAWN, lights=HOOK_GLOW + [HOOK_FACE], pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = street() + hook_cards(T)
    d['actors'] = [me(WIN_IN, 0, look=[dict(t=0, yaw=-6, pitch=-22)])]
    m, st, gh = (c['pos'] for c in (HOOK_CARDS[1], HOOK_CARDS[0], HOOK_CARDS[2]))
    d['bursts'] = [glowburst(-0.2, (m[0], m[1], m[2] + 0.4), '#ff5a4a', 26, 1.8, 0.14, 1.4), glowburst(0.05, (st[0], st[1], st[2] + 0.3), '#ffd34d', 18, 1.3, 0.12),
                   glowburst(0.2, (gh[0], gh[1], gh[2] + 0.3), '#bff0ff', 18, 1.3, 0.12)] + ghost_shimmer(T)
    d['camera'] = dict(keys=hook_cam(T), handheld=0.02)
    d['dirs'] = {'me': '0>gasp'}

    # ===== COLD OPEN (owner, Dec 23): flash-forward to the climax under line 1, target off-frame (never Owen, never the garage)
    # 2. sunset: a piece of chalk floats up by itself and draws one giant arrow across the street; the whole town frozen, staring
    d = shot('ra02_flash', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, wide=1.0, cont={'break': True})
    T = d['T']
    ftd = arrow_times(T, t0=0.1, step=0.13)
    d['props'] = street(arrows_=True) + giant_arrow(ftd) + [keyed('ck', 'role/chalk', arrow_chalk(ftd, T, ((-5.0, 2.6, 18.2), (0, 80, 70))), size=2.4)]
    d['actors'] = [me(ME_C, 80, poses=[dict(t=0, pose='recoil')], look=[dict(t=0, yaw=0, pitch=25)])]
    d['crowd'] = [crowd(51, 8, (-14, 9.6, 24, 11.4), (4, 16), ['stand', 'cross_arms', 'hold_look'], ['shocked', 'confused'], avoid=[(-9.5, 9.6, 1.6), (9.5, 9.6, 1.6), (11.5, 10.4, 2.4)], pitch=-4)]   # the climax crowd, frozen
    d['bursts'] = arrow_dust(ftd)
    d['camera'] = dict(keys=push(T, (-13.0, 27.0, 24.0), (2.5, 0.0, 15.2), 50, d=1.6), handheld=0.04)   # from behind the tail: the arrow sweeps up the frame, its target off the top
    d['dirs'] = {'me': '0>huge_shock'}

    # 3. push-in on my stunned face (sunset; looking off-frame at whatever the arrow points to)
    d = shot('ra03_face', TOWN, DUSK, lights=DUSK_L, close=True, cont={'break': True})
    T = d['T']
    d['props'] = street(arrows_=True) + giant_arrow()
    d['actors'] = [me(ME_C, 80, poses=[dict(t=0, pose='recoil')], look=[dict(t=0, yaw=0, pitch=0)])]
    d['camera'] = dict(keys=CU('me', T, 55, dist=6.4, push_=2.4), handheld=0.03, focus='me.Head')
    d['dirs'] = {'me': '0>huge_shock'}

    # the Hero: a gold star card flips (each role card <= 1.5 s)
    for nm, kind, col, sky in (('ra05_hero', 'star', '#ffd34d', 0), ('ra06_thief', 'mask', '#ff5a5a', 1), ('ra07_ghost', 'ghost', '#bff0ff', 2)):
        d = shot(nm, TOWN, DAWN, pitch_ok=True, wide=1.0, lights=[dict(pos=[0.0, 7.0, 19.0], color=col, intensity=(30, 24, 7)[sky], dist=16, accent=True)])
        T = d['T']
        cp = (0.0, 5.0, 14.0)   # over the street, our house right behind it (it was tiny in an empty sky)
        d['props'] = street() + [flip('cd', kind, cp, 0.0, 0.45, size=3.4, y0=1.2)]
        d['bursts'] = [glowburst(0.42, (0.0, 5.0, 14.4), col, 34, 3.4, 0.24, 1.1)]
        d['camera'] = dict(keys=roll_(push(T, (-2.4 + sky * 2.4, 2.6, 23.0), (0.0, 5.0, 14.0), 46, d=1.8), 5 - sky * 5, 2 - sky * 2), handheld=0.35)

    # ================= 1: a card under your pillow (my bedroom, dawn); you can't tell anybody
    RM_PROPS = [P('dbed', 'role/dog_bed', (-3.0, 0.0, -1.0))]
    d = shot('rb01_card', ROOM, DAWN, lights=ROOM_L, pitch_ok=True, cont={'break': True}, wide=1.0)
    T = d['T']
    d['props'] = RM_PROPS + [keyed('pc', 'role/card_blank', [(0, (4.5, 2.66, -6.6), (-90, 180, 0)), (T, (4.5, 2.66, -6.6), (-90, 180, 0))], size=1.4)]
    d['bursts'] = [glowburst(0.1, (4.5, 2.8, -6.6), '#ffd34d', 18, 1.2, 0.14, 1.2)]
    d['camera'] = dict(keys=push(T, (1.4, 4.9, -1.8), (4.4, 3.0, -6.8), 44, d=1.2), handheld=0.3)

    d = shot('rb02_pillow', ROOM, DAWN, lights=ROOM_L + [dict(pos=[2.4, 3.6, -5.6], color='#ffd34d', intensity=10, dist=5, accent=True)], close=True, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = RM_PROPS + [keyed('pc', 'role/card_blank', [(0, (3.2, 2.66, -7.0), (-90, 180, 0)), (0.2, (3.2, 2.66, -7.0), (-90, 180, 0)),
                                                            (T, (2.2, 2.72, -6.6), (-84, 180, 0))], size=1.4)]
    d['actors'] = [me((-0.4, 0.0, -6.4), 80, poses=[dict(t=0, pose='reach_down')], look=[dict(t=0, yaw=0, pitch=12)])]
    d['camera'] = dict(keys=push(T, (7.0, 4.9, -2.3), (1.5, 3.4, -6.6), 50, d=0.8), handheld=0.3)
    d['qc_ignore'] = ['face_back']
    d['dirs'] = {'me': '0>sleepy, 0.35>awe'}

    d = shot('rb03_shh', ROOM, DAWN, lights=ROOM_L, close=True)
    T = d['T']
    d['props'] = RM_PROPS
    d['actors'] = [me((-0.2, 0.0, 1.8), 10, poses=[dict(t=0, pose='whisper')], props=[dict(asset='role/card_blank', on='LeftArm', offset=[0, -2.15, 0.4], rot=[0, 180, 0])])]
    d['camera'] = dict(keys=CU('me', T, 12, dist=6.2, push_=1.0), handheld=0.05, focus='me.Head')
    d['dirs'] = {'me': '0>whisper, anybody>side_eye'}

    # ================= 2: the Thief has to steal one thing before sunset (a kid in a mask-black hoodie sneaks a garden gnome... a ball)
    d = shot('rc01_thief', TOWN, DAY, pitch_ok=True, cont={'break': True})
    T = d['T']
    sneak = kid(0, (-24.0, 0.08, 10.6), 90, seed=21, pose='walk', face='smug_grin')
    sneak['wear'] = dict(top=dict(style='hoodie', color='#1e1f26', string='#e83a3a', cuff='#16161c'), pants=dict(style='jeans', color='#2a2a34'))
    sneak['move'] = walkto((-25.0, 0.08, 10.6), (-19.6, 0.08, 10.6), 0.0, T, 90)
    sneak['props'] = [dict(asset='role/card_mask', on='LeftArm', offset=[0, -2.15, 0.45], rot=[0, 0, 0])]
    d['props'] = street(piano=False)
    d['actors'] = [sneak]
    d['camera'] = dict(keys=WU('x21_0', T, 52, dist=6.2, push_=0.8, yaw2=40), handheld=0.4)

    d = shot('rc02_sunset', TOWN, DUSK, pitch_ok=True, lights=[dict(pos=[0.0, 16.0, 2.0], color='#ff5a5a', intensity=26, dist=16, accent=True)], cont={'break': True}, wide=1.0)
    T = d['T']
    d['props'] = street() + [keyed('cm', 'role/card_mask', [(0, (0.0, 5.0, 14.0), (0, -20, 0)), (T, (0.0, 5.6, 14.0), (0, 14, 0))], size=3.6)]
    d['camera'] = dict(keys=push(T, (1.8, 2.6, 24.0), (0.0, 6.0, 13.0), 50, d=2.0), handheld=0.35)

    # ================= 3: the Ghost turns invisible all day (footprints walk by themselves under a see-through card), can't say a word
    d = shot('rd01_ghost', TOWN, DAY, pitch_ok=True, cont={'break': True}, wide=1.0)
    T = d['T']
    fps_ = [keyed(f'fp{k}', 'role/footprint', hidden_until(0.12 + k * 0.17, (-6.0 + k * 1.0, 0.1, 10.8 + (0.35 if k % 2 else -0.35)), (0, 90, 0)), size=1.3) for k in range(6)]
    d['props'] = street() + fps_ + [keyed('cg', 'role/card_ghost', [(0, (-6.0, 2.6, 10.2), (0, 0, 0)), (T, (0.4, 2.8, 10.2), (0, 20, 0))], size=1.5, bob=dict(amp=0.15, hz=1.2))]
    d['bursts'] = [sparkle(0.1 + k * 0.17, (-6.0 + k * 1.0, 0.3, 10.8), '#d8f4ff', 6, 0.1, 0.4, 0.6) for k in range(6)]
    d['camera'] = dict(keys=[cam(0, (-6.6, 4.6, 16.8), (-5.0, 1.5, 10.4), 48), cam(T, (-2.4, 4.0, 16.0), (-1.0, 1.6, 10.4), 48, ease='inOutSine')], handheld=0.35)

    d = shot('rd02_word', TOWN, DAY, close=True, pitch_ok=True)
    T = d['T']
    asker = kid(1, (-1.0, 0.08, 10.6), 30, seed=22, pose='talk_hands', face='confused')
    d['props'] = street() + [keyed('cg', 'role/card_ghost', [(0, (1.6, 4.0, 11.4), (0, -60, 0)), (T, (1.6, 4.2, 11.4), (0, -40, 0))], size=1.3, bob=dict(amp=0.1, hz=1.0))]
    d['actors'] = [asker]
    d['camera'] = dict(keys=WU(asker['id'], T, 6, dist=6.0, push_=0.8, yaw2=14, ox=0.8), handheld=0.35)
    d['dirs'] = {asker['id']: '0>confused, single>skeptical'}

    # ================= 4: the Hero gets ONE guess (the rule, acted by three town kids and a red balloon)
    HERO, THIEF, WRONG = (-1.0, 0.0, 18.0), (3.8, 0.0, 15.6), (-5.8, 0.0, 15.6)

    def hero_kid(pose='stand', **kw):
        a = kid(2, HERO, 0, seed=23, pose=pose, face='determined', id='hk', **kw)
        a['scale'] = 0.95
        a['wear'] = dict(top=dict(style='tee', color='#f2c230', trim='#d8a820'), pants=dict(style='jeans', color='#2f4a7a'), skin='#c68b62')
        a['glow'] = 0.35
        return a

    def thief_kid(**kw):
        a = kid(3, THIEF, -60, seed=24, face='smug_grin', id='tk', **kw)
        a['wear'] = dict(top=dict(style='hoodie', color='#1e1f26', string='#e83a3a', cuff='#16161c'), pants=dict(style='jeans', color='#2a2a34'))
        return a

    def wrong_kid(**kw):
        a = kid(4, WRONG, 50, seed=25, face='happy', id='wk', **kw)
        a['wear'] = dict(top=dict(style='tee', color='#5fbf6a'), pants=dict(style='cargo', color='#e9c98a'))
        return a

    d = shot('re01_hero', TOWN, DAY, close=True, cont={'break': True})
    T = d['T']
    d['props'] = street()
    d['actors'] = [hero_kid(poses=[dict(t=0, pose='stand'), dict(t=0.35, pose='finger_up')], props=[dict(asset='role/card_star', on='LeftArm', offset=[0, -2.15, 0.45], rot=[0, 0, 0])])]
    d['bursts'] = [glowburst(0.3, (HERO[0], 5.2, HERO[2]), '#ffd34d', 26, 1.8, 0.18)]
    d['camera'] = dict(keys=CU('hk', T, 10, dist=7.0, push_=1.0, dy=-0.4), handheld=0.05, focus='hk.Head')
    d['dirs'] = {'hk': '0>determined, guess>fired_up'}

    d = shot('re02_guess', TOWN, DAY, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = street()
    d['actors'] = [hero_kid(poses=[dict(t=0, pose='finger_up')]), thief_kid(poses=[dict(t=0, pose='cross_arms')], props=[dict(asset='role/balloon', on='RightArm', offset=[0, -2.0, 0.3], rot=[0, 0, 0])])]
    d['camera'] = dict(keys=push(T, (-5.0, 3.0, 26.8), (0.9, 3.7, 16.5), 50, d=1.4), handheld=0.35)
    d['dirs'] = {'hk': '0>fired_up', 'tk': '0>smug_grin'}

    d = shot('re03_point', TOWN, DAY, close=True, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = street()
    d['actors'] = [hero_kid(poses=[dict(t=0, pose='stand'), dict(t=0.15, pose='point')]), thief_kid(poses=[dict(t=0, pose='cross_arms'), dict(t=0.45, pose='recoil')],
                   props=[dict(asset='role/balloon', on='RightArm', offset=[0, -2.0, 0.3], rot=[0, 0, 0])])]
    d['actors'][0]['rotY'] = face_to(HERO, THIEF)
    d['camera'] = dict(keys=push(T, (-0.8, 4.1, 23.2), (2.7, 3.6, 15.8), 48, d=0.9), handheld=0.4)
    d['dirs'] = {'hk': '0>fired_up', 'tk': '0>smug_grin, thief>huge_shock'}
    d['qc_ignore'] = ['back_of_head_fg']

    d = shot('re04_back', TOWN, DAY, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = street() + [keyed('bl', 'role/balloon', [(0, (THIEF[0] - 1.4, 0.5, THIEF[2] + 2.2), (0, 0, 8)), (0.15, (THIEF[0] - 1.4, 0.8, THIEF[2] + 2.2), (0, 0, 8)), (0.9, (HERO[0] + 2.6, 1.0, HERO[2] - 0.6), (0, 0, -6)), (T, (HERO[0] + 2.6, 1.1, HERO[2] - 0.6), (0, 0, 0))])]
    d['actors'] = [hero_kid(poses=[dict(t=0, pose='point_side'), dict(t=0.9, pose='cheer')])]
    d['actors'][0]['rotY'] = 40
    d['bursts'] = [glowburst(0.95, (HERO[0] + 2.6, 4.6, HERO[2] - 0.6), '#ffd34d', 30, 2.0)]
    d['camera'] = dict(keys=push(T, (4.0, 3.2, 26.4), (0.1, 3.9, 18.0), 48, d=1.4), handheld=0.4)
    d['dirs'] = {'hk': '0>fired_up, back>starry'}

    d = shot('re05_wrong', TOWN, DAY, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = street()
    d['actors'] = [hero_kid(poses=[dict(t=0, pose='stand'), dict(t=0.15, pose='point')], props=[dict(asset='role/balloon', on='LeftArm', offset=[0, -2.0, 0.3], rot=[0, 0, 0])]),
                   wrong_kid(poses=[dict(t=0, pose='stand'), dict(t=0.4, pose='recoil')])]
    d['actors'][0]['rotY'] = face_to(HERO, WRONG)
    d['qc_ignore'] = ['back_of_head_fg']   # over the Hero's shoulder at the wrong kid
    d['camera'] = dict(keys=push(T, (-1.2, 4.1, 23.2), (-4.7, 3.6, 15.8), 48, d=0.9), handheld=0.4)
    d['dirs'] = {'hk': '0>determined', 'wk': '0>happy, wrong>huge_shock'}

    d = shot('re06_gone', TOWN, DAY, pitch_ok=True)
    T = d['T']
    d['props'] = street() + [keyed('bl', 'role/balloon', [(0, (HERO[0] + 1.8, 0.6, HERO[2] + 2.0), (0, 0, 0)), (0.1, (HERO[0] + 1.8, 0.9, HERO[2] + 2.0), (0, 0, 6)),
                                                         (T, (HERO[0] + 3.0, 9.0, HERO[2] - 1.0), (0, 0, 14))])]
    d['actors'] = [hero_kid(poses=[dict(t=0, pose='point'), dict(t=0.3, pose='reach_down'), dict(t=0.6, pose='look_up')])]
    d['actors'][0]['rotY'] = 15
    d['camera'] = dict(keys=push(T, (-1.0, 3.6, 26.0), (-1.6, 6.0, 16.0), 50, d=0.8, rise=1.4), handheld=0.05)
    d['dirs'] = {'hk': '0>huge_shock, forever>teary'}

    # ================= 5: everybody else gets a blank card, and acts suspicious anyway (the sponge guy in the background)
    d = shot('rf01_blank', TOWN, DAY, pitch_ok=True, wide=1.0)
    T = d['T']
    folks = [((-0.6, 0.0, 21.0), 180, 'hold_look'), ((3.0, 0.08, 25.2), 190, 'hold_look'), ((-1.7, 0.08, 25.8), 170, 'hold_look'), ((-10.6, 0.08, 25.4), 160, 'hold_look'), ((7.6, 0.08, 25.2), 200, 'hold_look')]
    ex = []
    for i, (p, r, po) in enumerate(folks):
        a = extra(i, p, r, pose=po, face='confused', seed=31)
        a['props'] = [dict(asset='role/card_blank', on='RightArm', offset=[0, -2.15, 0.45], rot=[0, 0, 0])]
        ex.append(a)
    d['props'] = street()
    d['actors'] = ex
    d['camera'] = dict(keys=push(T, (0.8, 3.8, 11.8), (-0.3, 3.7, 21.0), 48, d=1.2), handheld=0.35)
    d['dirs'] = {'*': '0>confused, blank>skeptical'}
    d['qc_ignore'] = ['face_back']

    d = shot('rf02_sus', TOWN, DAY, pitch_ok=True, wide=1.0)
    T = d['T']
    pair = [((-4.0, 0.0, 16.0), 50, 'cross_arms', 'side_eye'), ((-2.2, 0.08, 11.4), 10, 'hands_hips', 'squint_doubt'), ((-6.7, 0.08, 10.2), 40, 'look_around', 'skeptical')]
    d['props'] = street()
    d['actors'] = [extra(i, p, r, pose=po, face=f, seed=32) for i, (p, r, po, f) in enumerate(pair)] + \
        [sponge((-11.0, 0.08, 11.2), 200, poses=[dict(t=0, pose='point')])]
    d['props'] += [keyed('lid0x', 'role/trash_lid', [(0, (CANS[0][0], CANS[0][1] + 1.6, CANS[0][2] - 0.8), (0, 0, 0)), (0.5, (CANS[0][0], CANS[0][1] + 1.6, CANS[0][2] - 0.8), (-70, 0, 0)),
                                                     (T, (CANS[0][0], CANS[0][1] + 1.6, CANS[0][2] - 0.8), (-75, 0, 0))])]
    d['props'] = [p for p in d['props'] if p['id'] != 'lid0']
    d['camera'] = dict(keys=push(T, (2.0, 3.6, 24.5), (-5.6, 3.4, 12.5), 50, d=1.4), handheld=0.35)
    d['dirs'] = {'sponge': '0>squint_doubt'}

    # ================= 6: the baker hides his donuts in his hat (the orange gi guy guards it); Mr. Fig chained his piano to a tree
    d = shot('rg01_baker', TOWN, DAY, pitch_ok=True)
    T = d['T']
    d['props'] = street()
    d['actors'] = [baker(BAKER_AT, 20, poses=[dict(t=0, pose='look_around')]), gi((-50.8, 0.08, 10.3), -25, poses=[dict(t=0, pose='shout_fists')])]
    d['camera'] = dict(keys=push(T, (-52.0, 5.2, 24.0), (-53.6, 4.0, 8.0), 48, d=1.2), handheld=0.05)
    d['dirs'] = {'baker': '0>side_eye, hides>smug_grin', 'gi': '0>determined'}

    d = shot('rg02_hat', TOWN, DAY, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = street()
    d['actors'] = [baker(BAKER_AT, 20, hat_up=True, poses=[dict(t=0, pose='stand'), dict(t=0.1, pose='point_up', fast=True)]),
                   gi((-50.8, 0.08, 10.3), -25, poses=[dict(t=0, pose='shout_fists')])]
    d['camera'] = dict(keys=push(T, (-51.6, 6.4, 19.6), (-54.4, 5.6, 9.8), 46, d=1.0), handheld=0.05)
    d['dirs'] = {'baker': '0>smug_grin', 'gi': '0>gritted'}

    d = shot('rg03_fig', TOWN, DAY, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = street() + [keyed('lockc', 'role/chain', [(0, (FIG_TREE[0], 0.0, FIG_TREE[2]), (0, 0, 0)), (T, (FIG_TREE[0], 0.0, FIG_TREE[2]), (0, 0, 0))])]
    d['props'] = [p for p in d['props'] if p['id'] != 'chain']
    d['actors'] = [fig((-16.2, 0.08, 26.0), 160, poses=[dict(t=0, pose='reach_down'), dict(t=0.5, pose='hands_hips')], look=[dict(t=0, yaw=0, pitch=20), dict(t=0.6, yaw=-10, pitch=0)])]
    d['camera'] = dict(keys=push(T, (-12.4, 4.2, 18.6), (-15.8, 3.6, 28.6), 48, d=1.0), handheld=0.35)
    d['dirs'] = {'fig': '0>determined, piano>smug_grin'}
    d['qc_ignore'] = ['face_back']

    d = shot('rg04_tree', TOWN, DAY, pitch_ok=True)
    T = d['T']
    d['props'] = street()
    d['actors'] = [fig((-19.6, 0.08, 27.6), 170, poses=[dict(t=0, pose='cross_arms')])]
    d['camera'] = dict(keys=push(T, (-11.0, 4.6, 16.0), (-17.2, 4.2, 29.0), 50, d=1.6, side=-0.6), handheld=0.35)
    d['dirs'] = {'fig': '0>smug'}
    d['qc_ignore'] = ['face_back']

    # ================= 7: this morning I flipped my card: a gold star. Hero.
    d = shot('rh01_morning', ROOM, DAWN, lights=ROOM_L, cont={'break': True})
    T = d['T']
    d['props'] = RM_PROPS
    d['actors'] = [me((-0.2, 0.0, 1.8), 20, poses=[dict(t=0, pose='hold_look')], props=[dict(asset='role/card_blank', on='RightArm', offset=[0, -2.15, 0.45], rot=[0, 180, 0])])]
    d['camera'] = dict(keys=WU('me', T, 22, dist=6.6, push_=0.9, yaw2=12), handheld=0.35, focus='me.Head')
    d['dirs'] = {'me': '0>sleepy, morning>squint_doubt, flipped>confused'}

    d = shot('rh02_flip', ROOM, DAWN, lights=ROOM_L + [dict(pos=[-0.2, 4.6, 4.4], color='#ffc23a', intensity=8, dist=6, accent=True)], close=True, pitch_ok=True)
    T = d['T']
    d['props'] = RM_PROPS + [flip('cd', 'star', (-0.15, 3.0, 3.4), 0.15, 0.6, size=1.4)]
    d['actors'] = [me((-0.2, 0.0, 1.8), 0, poses=[dict(t=0, pose='hold_look')])]
    d['bursts'] = [glowburst(0.58, (-0.15, 3.0, 3.6), '#ffd34d', 30, 1.4, 0.14)]
    d['qc_ignore'] = ['prop_not_held']   # the card turns in the air in front of me (a magic flip), not held
    d['camera'] = dict(keys=push(T, (0.6, 4.4, 9.4), (-0.2, 3.8, 1.8), 44, d=0.8), handheld=0.04)
    d['dirs'] = {'me': '0>neutral, gold>awe'}

    d = shot('rh03_star', ROOM, DAWN, lights=ROOM_L + [dict(pos=[-0.2, 4.6, 4.4], color='#ffc23a', intensity=14, dist=6, accent=True)], close=True)
    T = d['T']
    d['props'] = RM_PROPS
    d['actors'] = [me((-0.2, 0.0, 1.8), 0, poses=[dict(t=0, pose='hold_look')], glow=0.4,
                      props=[dict(asset='role/card_star', on='RightArm', offset=[0, -2.15, 0.45], rot=[0, 0, 0])])]
    d['bursts'] = [glowburst(0.1, (-0.2, 4.2, 3.4), '#ffd34d', 22, 1.2, 0.12)]
    d['camera'] = dict(keys=CU('me', T, 0, dist=5.6, push_=0.9), handheld=0.04, focus='me.Head')
    d['dirs'] = {'me': '0>starry'}

    d = shot('rh04_hero', ROOM, DAWN, lights=ROOM_L, pitch_ok=True)
    T = d['T']
    d['props'] = RM_PROPS
    d['actors'] = [me((-0.2, 0.0, 1.8), 10, poses=[dict(t=0, pose='hold_look'), dict(t=0.1, pose='fist_up', fast=True)], glow=0.5, halo=1,
                      props=[dict(asset='role/card_star', on='LeftArm', offset=[0, -2.15, 0.45], rot=[0, 0, 0])])]
    d['bursts'] = [glowburst(0.15, (1.2, 5.0, -1.0), '#ffd34d', 40, 2.6, 0.2)]
    d['camera'] = dict(keys=push(T, (0.2, 3.4, 12.0), (-0.2, 4.2, 1.8), 50, d=1.4), handheld=0.06, shake=[dict(t=0.15, amp=0.1, dur=0.3)])
    d['dirs'] = {'me': '0>fired_up'}

    # ================= 8: I looked at my dog's bed: empty; a black card with a little mask on it
    d = shot('ri01_look', ROOM, DAWN, lights=ROOM_L, close=True)
    T = d['T']
    d['props'] = RM_PROPS
    d['actors'] = [me((-0.2, 0.0, 1.8), 10, poses=[dict(t=0, pose='stand')], look=[dict(t=0, yaw=0, pitch=0), dict(t=0.35, yaw=-55, pitch=18)],
                      props=[dict(asset='role/card_star', on='LeftArm', offset=[0, -2.15, 0.45], rot=[0, 0, 0])])]
    d['camera'] = dict(keys=CU('me', T, -20, dist=6.0, push_=0.8), handheld=0.05, focus='me.Head')
    d['dirs'] = {'me': '0>happy, bed>neutral'}

    d = shot('ri02_bed', ROOM, DAWN, lights=ROOM_L, pitch_ok=True)
    T = d['T']
    d['props'] = RM_PROPS + [card('mc', 'mask', (-3.0, 0.52, -0.9), (-90, 0, 20), size=0.9)]
    d['camera'] = dict(keys=push(T, (-0.6, 4.4, 4.6), (-3.0, 0.4, -1.0), 46, d=1.0), handheld=0.04)

    d = shot('ri03_card', ROOM, DAWN, lights=ROOM_L + [dict(pos=[-3.0, 2.0, 0.4], color='#ff4a4a', intensity=6, dist=4, accent=True)], close=True, pitch_ok=True)
    T = d['T']
    d['props'] = RM_PROPS + [card('mc', 'mask', (-3.0, 0.52, -0.9), (-90, 0, 20), size=0.9)]
    d['camera'] = dict(keys=push(T, (-2.2, 2.9, 1.2), (-3.0, 0.5, -0.9), 42, d=0.9), handheld=0.03)

    d = shot('ri04_shock', ROOM, DAWN, lights=ROOM_L, close=True)
    T = d['T']
    d['props'] = RM_PROPS
    d['actors'] = [me((0.6, 0.0, 0.2), -40, poses=[dict(t=0, pose='recoil')], look=[dict(t=0, yaw=-10, pitch=15)])]
    d['camera'] = dict(keys=CU('me', T, -35, dist=5.4, push_=1.2), handheld=0.05, focus='me.Head', shake=[dict(t=0.05, amp=0.1, dur=0.3)])
    d['dirs'] = {'me': '0>huge_shock'}

    # ================= 9: the Thief took my dog, Noodle (me with the mask card; Noodle on his bed with his red squeaky bone, a memory)
    d = shot('rj01_took', ROOM, DAWN, lights=ROOM_L, close=True)
    T = d['T']
    d['props'] = RM_PROPS
    d['actors'] = [me((0.6, 0.0, 0.2), -20, poses=[dict(t=0, pose='hold_look')], props=[dict(asset='role/card_mask', on='RightArm', offset=[0, -2.15, 0.45], rot=[0, 0, 0])])]
    d['camera'] = dict(keys=CU('me', T, -10, dist=6.0, push_=0.9), handheld=0.05, focus='me.Head')
    d['dirs'] = {'me': '0>rage'}

    d = shot('rj02_noodle', ROOM, DAWN, lights=ROOM_L + [dict(pos=[-3.0, 4.0, 1.4], color='#ffd8a0', intensity=10, dist=7, accent=True)], close=True, pitch_ok=True)
    T = d['T']
    d['props'] = RM_PROPS + [keyed('nd', 'role/noodle', [(0, (-3.0, 0.32, -1.0), (0, 20, 0)), (T, (-3.0, 0.32, -1.0), (0, 30, 0))], bob=dict(amp=0.06, hz=2.2)),
                             keyed('nbone', 'role/bone', [(0, (-2.55, 1.46, 0.75), (0, 110, 0)), (T, (-2.45, 1.46, 0.85), (0, 120, 0))], bob=dict(amp=0.06, hz=2.2))]
    d['camera'] = dict(keys=push(T, (-1.4, 2.6, 4.4), (-2.9, 1.2, -0.4), 44, d=0.8), handheld=0.04)

    # ================= 10-11: I ran outside; Owen already on my steps (CLUE 1: the red bone tip out of his hood); "We'll find Noodle." (CLUE 2)
    d = shot('rk01_ran', TOWN, DAWN, pitch_ok=True, cont={'break': True})
    T = d['T']
    d['props'] = street(door=95)
    d['actors'] = [me(DOOR_IN, 0, poses=[dict(t=0, pose='run')]), owen(STEP, -40, poses=[dict(t=0, pose='pockets')])]
    d['actors'][0]['move'] = [dict(t=-1, pos=[-3.0, 0.45, 3.3], rotY=0), dict(t=0.0, pos=[-3.0, 0.45, 3.3], rotY=0), dict(t=0.7, pos=[-4.7, 0.45, 4.0], rotY=10),
                              dict(t=99, pos=[-4.7, 0.45, 4.0], rotY=10)]
    d['actors'][0]['poses'] = [dict(t=0, pose='run'), dict(t=0.75, pose='stand')]
    d['camera'] = dict(keys=push(T, (-6.0, 5.0, 17.0), (-2.4, 3.2, 3.6), 48, d=1.2), handheld=0.06)
    d['dirs'] = {'me': '0>determined', 'owen': '0>smile_small'}

    d = shot('rk02_owen', TOWN, DAWN, close=True)
    T = d['T']
    d['props'] = street(door=95)
    d['actors'] = [owen(STEP, -30, poses=[dict(t=0, pose='pockets'), dict(t=0.3, pose='wave')]), me((-4.7, 0.45, 4.0), 60)]
    d['camera'] = dict(keys=MS('owen', T, -20, dist=8.6, push_=0.9), handheld=0.05, focus='owen.Head')
    d['dirs'] = {'owen': '0>smile_small, friend>happy', 'me': '0>sad'}

    d = shot('rk03_steps', TOWN, DAWN, close=True, pitch_ok=True, wide=1.0)          # CLUE 1: the bone tip in his hood, held, never pointed at
    T = d['T']
    d['props'] = street(door=95)
    d['actors'] = [owen(STEP, -60, poses=[dict(t=0, pose='pockets')], look=[dict(t=0, yaw=10, pitch=0)]), me((-4.7, 0.45, 4.0), 60, poses=[dict(t=0, pose='sad')])]
    d['camera'] = dict(keys=push(T, (8.4, 5.2, 14.6), (-1.6, 3.8, 5.2), 46, d=1.0), handheld=0.3)
    d['dirs'] = {'owen': '0>smile_small', 'me': '0>sad'}

    d = shot('rk04_worry', TOWN, DAWN, close=True)
    T = d['T']
    d['props'] = street(door=95)
    d['actors'] = [owen(STEP, -60, poses=[dict(t=0, pose='pockets'), dict(t=0.3, pose='talk_hands')]), me((-4.7, 0.45, 4.0), 60, poses=[dict(t=0, pose='sad')])]
    d['camera'] = dict(keys=CU('owen', T, -55, dist=6.0, push_=0.7), handheld=0.05, focus='owen.Head')
    d['dirs'] = {'owen': '0>smile_small, worry>happy'}

    d = shot('rk05_find', TOWN, DAWN, close=True, talk=True, say=[('owen', 11, "we'll", 11, 'noodle')])   # CLUE 2 (spoken)
    T = d['T']
    d['props'] = street(door=95)
    d['actors'] = [owen(STEP, -60, poses=[dict(t=0, pose='talk_hands')]), me((-4.7, 0.45, 4.0), 60, poses=[dict(t=0, pose='sad')])]
    d['camera'] = dict(keys=CU('owen', T, -55, dist=5.4, push_=0.6), handheld=0.04, focus='owen.Head')
    d['dirs'] = {'owen': '0>happy'}

    # ================= 12: so we searched the whole town (the sponge guy flips the trash-can lids with his magnifying glass)
    d = shot('rl01_search', TOWN, DAY, pitch_ok=True, cont={'break': True}, wide=1.0)
    T = d['T']
    d['props'] = [p for p in street() if p['id'] not in ('lid0', 'lid1')] + \
        [keyed('lid0', 'role/trash_lid', [(0, (CANS[0][0], CANS[0][1] + 1.6, CANS[0][2] - 0.8), (0, 0, 0)), (0.3, (CANS[0][0], CANS[0][1] + 1.6, CANS[0][2] - 0.8), (-75, 0, 0)),
                                          (T, (CANS[0][0], CANS[0][1] + 1.6, CANS[0][2] - 0.8), (-75, 0, 0))]),
         keyed('lid1', 'role/trash_lid', [(0, (CANS[1][0], CANS[1][1] + 1.6, CANS[1][2] - 0.8), (0, 0, 0)), (0.75, (CANS[1][0], CANS[1][1] + 1.6, CANS[1][2] - 0.8), (0, 0, 0)),
                                          (1.0, (CANS[1][0], CANS[1][1] + 1.6, CANS[1][2] - 0.8), (-75, 0, 0)), (T, (CANS[1][0], CANS[1][1] + 1.6, CANS[1][2] - 0.8), (-75, 0, 0))])]
    sp = sponge((-14.0, 0.08, 11.3), 170, poses=[dict(t=0, pose='point_down')], look=[dict(t=0, yaw=0, pitch=25)])
    sp['move'] = walkto((-12.6, 0.08, 11.3), (-14.4, 0.08, 11.3), 0.5, 1.0, 180, 170)
    mm = me((-6.7, 0.0, 17.4), 25, poses=[dict(t=0, pose='walk')], look=[dict(t=0, yaw=-25, pitch=0), dict(t=0.6, yaw=25, pitch=0)])
    mm['move'] = walkto((-6.7, 0.0, 17.4), (-5.8, 0.0, 19.3), 0.0, T, 25)
    ow = owen((-6.1, 0.0, 12.9), 25, poses=[dict(t=0, pose='walk')])
    ow['move'] = walkto((-6.1, 0.0, 12.9), (-5.2, 0.0, 14.8), 0.0, T, 25)
    d['actors'] = [mm, ow, sp]
    d['camera'] = dict(keys=push(T, (-3.0, 3.2, 26.0), (-9.7, 3.4, 13.0), 54, d=-0.8), handheld=0.4)
    d['dirs'] = {'me': '0>determined, 0.7>confused', 'owen': '0>smile_small', 'sponge': '0>squint_doubt'}

    # ================= 13: suspect one: Danny, covered in dog hair; six dogs; all named Danny (the gray cat sits with them)
    DY = DANNY_YARD
    d = shot('rm01_danny', TOWN, DAY, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = street() + dogs((DY[0], 0.0, DY[2]), 3, seed=1, face=20)
    d['actors'] = [danny(DY, 15, poses=[dict(t=0, pose='hands_hips')], look=[dict(t=0, yaw=-15, pitch=0), dict(t=0.6, yaw=20, pitch=0)])]
    d['camera'] = dict(keys=CU('danny', T, 15, dist=6.6, push_=1.0, dy=-0.6), handheld=0.05, focus='danny.Head')
    d['dirs'] = {'danny': '0>sweat_nervous'}

    d = shot('rm02_hair', TOWN, DAY, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = street() + dogs((DY[0], 0.0, DY[2]), 3, seed=1, face=20)
    d['actors'] = [danny(DY, 15, poses=[dict(t=0, pose='hands_hips'), dict(t=0.5, pose='shrug')])]
    d['bursts'] = [sparkle(0.2 + k * 0.25, (DY[0] + 0.2, 3.4 + (k % 2) * 0.6, DY[2] + 0.6), '#e8dcc8', 10, 0.1, 1.0, 1.0) for k in range(3)]
    d['camera'] = dict(keys=push(T, (DY[0] + 2.6, 3.6, DY[2] + 7.0), (DY[0], 3.0, DY[2]), 44, d=1.2), handheld=0.05)
    d['dirs'] = {'danny': '0>sweat_nervous, hair>cringe'}

    d = shot('rm03_six', TOWN, DAY, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = street() + dogs((DY[0], 0.0, DY[2]), 6, seed=2, face=10, spread=3.4)
    d['actors'] = [danny(DY, 10, poses=[dict(t=0, pose='shrug'), dict(t=0.4, pose='cheer')])]
    d['camera'] = dict(keys=push(T, (DY[0] + 1.6, 2.6, DY[2] + 13.0), (DY[0], 2.9, DY[2] + 0.6), 50, d=2.0), handheld=0.4)
    d['dirs'] = {'danny': '0>happy, dogs>big_laugh'}

    d = shot('rm04_named', TOWN, DAY, close=True, pitch_ok=True, wide=1.0)
    T = d['T']
    lineup = [P(f'dog{k}', 'forget/dog', (DY[0] - 4.2 + k * 1.7, 0.0, DY[2] + 3.4), (0, 0, 0), size=0.55) for k in range(6)]
    for k, dg in enumerate(lineup):
        dg['bob'] = dict(amp=0.05, hz=1.2 + k * 0.2)
    d['props'] = street() + lineup + [CAT((DY[0] - 4.2 + 3.5 * 1.7 - 0.05, 0.0, DY[2] + 3.9), (0, -10, 0))]
    d['props'] = [p for p in d['props'] if p['id'] != 'dog4'] + [P('dog4', 'forget/dog', (DY[0] - 4.2 + 4 * 1.7 + 0.45, 0.0, DY[2] + 3.4), (0, 0, 0), size=0.55)]
    d['actors'] = [danny((DY[0] + 0.2, 0.0, DY[2] - 0.6), 5, poses=[dict(t=0, pose='point_down')])]
    d['camera'] = dict(keys=push(T, (DY[0] - 0.6, 2.6, DY[2] + 12.6), (DY[0] + 0.2, 2.5, DY[2] + 2.0), 50, d=0.9, side=1.2), handheld=0.3)
    d['dirs'] = {'danny': '0>happy, named>smug_grin'}

    # ================= 14: suspect two: Ruby, the new girl (her first day, yesterday); today her desk is empty (the chalkboard)
    d = shot('rn01_ruby', SCH, DAY, lights=SCH_L, close=True, cont={'break': True})
    T = d['T']
    d['props'] = [BOARD]
    d['actors'] = [ruby((-1.0, 0.0, -10.6), 15, poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='wave')])]
    d['camera'] = dict(keys=MS('ruby', T, 15, dist=9.0, push_=1.2, dy=-0.5), handheld=0.05, focus='ruby.Head')
    d['dirs'] = {'ruby': '0>blush_shy'}

    d = shot('rn02_new', SCH, DAY, lights=SCH_L, close=True)
    T = d['T']
    d['props'] = [BOARD]
    d['actors'] = [ruby((-1.0, 0.0, -10.6), 15, poses=[dict(t=0, pose='wave')])]
    d['camera'] = dict(keys=CU('ruby', T, 15, dist=5.6, push_=0.7), handheld=0.04, focus='ruby.Head')
    d['dirs'] = {'ruby': '0>blush_shy, girl>smile_small'}

    d = shot('rn03_desk', SCH, DAY, lights=SCH_L, pitch_ok=True)            # EGG: TODAY'S LUNCH: FISH STICKS / TODAY'S THIEF: NOT TELLING
    T = d['T']
    d['props'] = [BOARD]
    d['camera'] = dict(keys=push(T, (-4.2, 4.6, 6.4), (-5.6, 5.0, -13.6), 50, d=1.2), handheld=0.03)

    # ================= 15: everybody said "It's Ruby. The new kid is always the Thief."
    cls = [((-8.0, 0.0, -1.0), 'point'), ((-2.0, 0.0, -1.0), 'point'), ((-8.0, 0.0, 5.4), 'whisper'), ((-2.0, 0.0, 5.4), 'point'), ((4.0, 0.0, 5.4), 'cross_arms')]
    EMPTY = (-5.0, 0.0, -3.5)

    def classmates(seed, face):
        out = []
        for i, (p, po) in enumerate(cls):
            a = kid(i, p, face_to(p, EMPTY), seed=seed, pose=po, face=face)
            out.append(a)
        return out

    d = shot('ro01_everybody', SCH, DAY, lights=SCH_L, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = [BOARD]
    d['actors'] = classmates(41, 'side_eye')
    d['camera'] = dict(keys=push(T, (-5.2, 4.4, -12.0), (-4.4, 3.0, 3.0), 52, d=1.4), handheld=0.35)
    d['dirs'] = {'*': '0>side_eye, ruby>squint_doubt'}

    d = shot('ro02_always', SCH, DAY, lights=SCH_L, pitch_ok=True)
    T = d['T']
    d['props'] = [BOARD]
    d['actors'] = classmates(41, 'skeptical')
    d['camera'] = dict(keys=WU('x41_1', T, -156, dist=5.8, push_=1.0, yaw2=-146), handheld=0.35)
    d['dirs'] = {'*': '0>skeptical, always>smug_grin'}

    # ================= 16: all day, weird stuff kept happening to me (a floating chalk behind me; the ice lady freezes her bike to the rack)
    d = shot('rp01_weird', TOWN, DAY, pitch_ok=True, cont={'break': True}, wide=1.0)
    T = d['T']
    mm = me((-2.3, 0.08, 25.0), 110, poses=[dict(t=0, pose='walk')], look=[dict(t=0, yaw=0, pitch=0), dict(t=0.5, yaw=35, pitch=0)])
    mm['move'] = walkto((-2.3, 0.08, 25.0), (-0.8, 0.08, 24.6), 0.0, T, 110)
    d['props'] = street() + [P('bike', 'role/bike', (RACK[0] + 0.4, 0.08, RACK[2] - 0.1)), P('ice0', 'role/ice_block', (RACK[0] - 0.8, 0.08, RACK[2])), keyed('ice1', 'role/ice_block', hidden_until(0.6, (RACK[0] + 1.0, 0.08, RACK[2] + 0.6), (0, 30, 0))), keyed('ch', 'role/chalk', [(0, (-4.8, 4.4, 24.6), (0, 0, 20)), (T, (-3.2, 4.8, 24.2), (0, 0, -10))], bob=dict(amp=0.12, hz=1.4))]
    d['actors'] = [mm, icel((RACK[0] - 4.4, 0.08, RACK[2] - 1.0), 125, poses=[dict(t=0, pose='point_down')])]
    d['bursts'] = [sparkle(0.6, (RACK[0] + 1.6, 1.2, RACK[2]), '#cfeeff', 30, 0.16, 1.4, 1.0), sparkle(0.2, (RACK[0] - 0.8, 1.2, RACK[2]), '#cfeeff', 16, 0.14, 1.0, 1.0)]
    d['camera'] = dict(keys=push(T, (5.6, 3.4, 13.8), (-4.6, 3.3, 25.0), 54, d=0.6), handheld=0.35)
    d['dirs'] = {'me': '0>confused', 'icel': '0>determined'}
    d['qc_ignore'] = ['face_back']

    d = shot('rp02_me', TOWN, DAY, close=True)
    T = d['T']
    d['props'] = street() + [keyed('ch', 'role/chalk', [(0, (-2.8, 4.4, 24.6), (0, 0, -10)), (T, (-2.6, 4.6, 24.6), (0, 0, 10))], bob=dict(amp=0.1, hz=1.4))]
    d['actors'] = [me((-1.6, 0.08, 25.0), 0, look=[dict(t=0, yaw=-30, pitch=0), dict(t=0.4, yaw=30, pitch=0)])]
    d['camera'] = dict(keys=CU('me', T, 5, dist=6.4, push_=0.6), handheld=0.05, focus='me.Head')
    d['dirs'] = {'me': '0>skeptical'}

    # ================= 17: my sleeve got tugged; chalk arrows on the sidewalk (CLUE 3: all pointing at Owen's garage); poked in the back
    d = shot('rq01_sleeve', TOWN, DAY, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = street()
    d['actors'] = [me((-1.6, 0.0, 16.0), 0, poses=[dict(t=0, pose='stand'), dict(t=0.25, pose='point_side', fast=True)], look=[dict(t=0, yaw=0, pitch=0), dict(t=0.45, yaw=60, pitch=5)])]
    d['props'] += [ripple_at(0.25, 0.85, (-3.9, 3.0, 16.0), (0, 90, 0))]
    d['bursts'] = [sparkle(0.28, (-3.8, 3.0, 16.0), '#dff6ff', 14, 0.1, 0.7, 0.7)]
    d['camera'] = dict(keys=push(T, (-1.0, 4.6, 24.0), (-2.2, 3.4, 16.0), 46, d=1.0), handheld=0.05)
    d['dirs'] = {'me': '0>neutral, tugged>huge_shock'}

    d = shot('rq02_arrows', TOWN, DAY, pitch_ok=True, wide=1.0)                       # CLUE 3 (held ~1 s, never pointed at)
    T = d['T']
    d['props'] = street(arrows_=True)
    d['actors'] = [me((-6.0, 0.0, 16.6), 100, poses=[dict(t=0, pose='look_around')]), owen((-3.0, 0.0, 21.0), 80)]
    d['qc_ignore'] = ['face_back']   # the clue wide: tiny figures, the arrows are the subject
    d['camera'] = dict(keys=push(T, (-16.0, 13.0, 22.0), (14.0, 0.0, 8.0), 52, d=1.6), handheld=0.04)
    d['dirs'] = {'me': '0>confused', 'owen': '0>smile_small'}

    d = shot('rq03_garage', TOWN, DAY, pitch_ok=True)
    T = d['T']
    d['props'] = street(arrows_=True)
    d['camera'] = dict(keys=push(T, (6.0, 2.4, 13.0), (30.5, 1.6, 4.0), 50, d=1.4), handheld=0.04)

    d = shot('rq04_poke', TOWN, DAY, close=True, pitch_ok=True)
    T = d['T']
    d['props'] = street(arrows_=True) + [ripple_at(0.35, 0.8, (-5.0, 3.4, 14.7), (0, 0, 0))]
    d['actors'] = [me((-5.0, 0.0, 16.2), 0, poses=[dict(t=0, pose='stand'), dict(t=0.38, pose='recoil', fast=True)])]
    d['bursts'] = [sparkle(0.38, (-5.0, 3.4, 15.4), '#dff6ff', 16, 0.1, 0.8, 0.7)]
    d['camera'] = dict(keys=push(T, (-1.0, 4.4, 22.0), (-5.0, 3.4, 16.0), 44, d=1.0), handheld=0.05, shake=[dict(t=0.4, amp=0.1, dur=0.3)])
    d['dirs'] = {'me': '0>neutral, poking>huge_shock'}

    d = shot('rq05_back', TOWN, DAY, close=True)
    T = d['T']
    d['props'] = street(arrows_=True)
    d['actors'] = [me((-5.0, 0.0, 16.2), 0, poses=[dict(t=0, pose='recoil'), dict(t=0.4, pose='look_around')], look=[dict(t=0, yaw=50, pitch=0), dict(t=0.5, yaw=-50, pitch=0)])]
    d['camera'] = dict(keys=CU('me', T, 10, dist=5.6, push_=0.8), handheld=0.05, focus='me.Head')
    d['dirs'] = {'me': '0>sweat_nervous'}

    # ================= 18: Owen: "Ignore it. That's just the Ghost messing with you."
    d = shot('rr01_ignore', TOWN, DAY, close=True)
    T = d['T']
    d['props'] = street(arrows_=True)
    d['actors'] = [owen((-0.4, 0.0, 16.4), -70, poses=[dict(t=0, pose='pockets'), dict(t=0.3, pose='shrug')], look=[dict(t=0, yaw=-20, pitch=0)]),
                   me((-5.0, 0.0, 16.2), 70, poses=[dict(t=0, pose='look_around')])]
    d['camera'] = dict(keys=CU('owen', T, -60, dist=6.2, push_=0.7), handheld=0.05, focus='owen.Head')
    d['dirs'] = {'owen': '0>chill_smirk', 'me': '0>sweat_nervous'}

    d = shot('rr02_ghost', TOWN, DAY, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = street(arrows_=True)
    mm = me((-5.0, 0.0, 16.2), -90, poses=[dict(t=0, pose='walk')])
    mm['move'] = walkto((-4.0, 0.0, 16.4), (-8.4, 0.0, 16.4), 0.1, T, -90)
    ow = owen((0.2, 0.0, 19.0), -90, poses=[dict(t=0, pose='walk')])
    ow['move'] = walkto((0.2, 0.0, 19.0), (-4.2, 0.0, 19.0), 0.1, T, -90)
    d['actors'] = [mm, ow]
    d['camera'] = dict(keys=push(T, (-16.0, 3.2, 21.6), (-5.0, 3.5, 17.6), 48, d=-0.6), handheld=0.4)
    d['dirs'] = {'me': '0>skeptical', 'owen': '0>happy'}

    # ================= 19: then the sun started going down
    d = shot('rs01_sun', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, cont={'break': True}, wide=1.0)
    T = d['T']
    d['props'] = street(arrows_=True)
    d['camera'] = dict(keys=push(T, (-1.6, 2.6, 26.6), (2.0, 5.2, 14.0), 52, d=1.6), handheld=0.35)
    d['dirs'] = {'me': '0>tired, 0.5>nervous_sweat'}
    d['actors'] = [me((0.6, 0.0, 17.4), 10, poses=[dict(t=0, pose='stand')], look=[dict(t=0, yaw=-15, pitch=0), dict(t=0.5, yaw=25, pitch=-14)])]

    # ================= 20: Danny's six dogs barking; Ruby still missing (her empty porch); Owen glancing at his house
    d = shot('rt01_bark', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = street(arrows_=True) + dogs((DANNY_C[0], 0.0, DANNY_C[2]), 6, seed=3, face=90, spread=3.0, bark=True)
    d['actors'] = [danny(DANNY_C, 35, poses=[dict(t=0, pose='recoil')])]
    d['bursts'] = [sparkle(0.1 + k * 0.22, (DANNY_C[0] + (k % 3 - 1) * 2.0, 1.6, DANNY_C[2] + 1.0), '#ffffff', 8, 0.1, 0.6, 0.4) for k in range(6)]
    d['camera'] = dict(keys=push(T, (DANNY_C[0] + 3.4, 2.4, DANNY_C[2] + 10.6), (DANNY_C[0], 3.0, DANNY_C[2]), 48, d=1.4), handheld=0.45)
    d['dirs'] = {'danny': '0>sweat_nervous'}

    d = shot('rt02_missing', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = street(arrows_=True)
    d['camera'] = dict(keys=push(T, (-15.6, 3.2, 13.4), (-20.3, 3.8, 2.0), 46, d=1.8), handheld=0.35)

    d = shot('rt03_glance', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    d['props'] = street(arrows_=True)
    d['actors'] = [owen(OWEN_C, -90, poses=[dict(t=0, pose='pockets')], look=[dict(t=0, yaw=0, pitch=0), dict(t=0.25, yaw=-70, pitch=0), dict(t=0.6, yaw=0, pitch=0)])]
    d['camera'] = dict(keys=WU('owen', T, -112, dist=6.0, push_=0.8, yaw2=-120), handheld=0.35, focus='owen.Head')
    d['dirs'] = {'owen': '0>sweat_nervous'}

    d = shot('rt04_house', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = street(arrows_=True)
    d['actors'] = [owen(OWEN_C, 145, poses=[dict(t=0, pose='pockets')])]
    d['camera'] = dict(keys=push(T, (3.0, 4.4, 23.0), (17.0, 3.6, 2.0), 50, d=1.0), handheld=0.04)
    d['dirs'] = {'owen': '0>sweat_nervous'}
    d['qc_ignore'] = ['face_back', 'back_of_head_fg']

    # ================= 21: one guess. I raised my finger at Danny.
    def climax(ex=(), dogs_=True, crowd_=True, owen_kw=None, me_kw=None, danny_kw=None, bark=False):
        acts = [me(ME_C, -100, **(me_kw or {})), owen(OWEN_C, -90, **(owen_kw or {})), danny(DANNY_C, 80, **(danny_kw or {}))]
        pr = street(arrows_=True) + (dogs((DANNY_C[0], 0.0, DANNY_C[2]), 6, seed=3, face=90, spread=3.0, bark=bark) if dogs_ else []) + list(ex)
        cr = [crowd(51, 8, (-14, 9.6, 24, 11.4), (4, 16), ['stand', 'cross_arms', 'hold_look'], ['shocked', 'confused'], avoid=[(-9.5, 9.6, 1.6), (9.5, 9.6, 1.6), (11.5, 10.4, 2.4)], pitch=-4)] if crowd_ else []
        return acts, pr, cr

    d = shot('ru01_one', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    d['actors'], d['props'], d['crowd'] = climax(me_kw=dict(poses=[dict(t=0, pose='stand'), dict(t=0.1, pose='finger_up')]))
    d['actors'][0]['rotY'] = 0
    d['camera'] = dict(keys=CU('me', T, 0, dist=6.0, push_=1.0), handheld=0.05, focus='me.Head')
    d['dirs'] = {'me': '0>fired_up', 'owen': '0>sweat_nervous', 'danny': '0>sweat_nervous'}

    d = shot('ru02_raise', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, wide=1.0)
    T = d['T']
    d['actors'], d['props'], d['crowd'] = climax(me_kw=dict(poses=[dict(t=0, pose='stand'), dict(t=0.3, pose='point')]), danny_kw=dict(poses=[dict(t=0, pose='stand'), dict(t=0.6, pose='recoil')]))
    d['camera'] = dict(keys=push(T, (-12.6, 3.9, 20.6), (-2.6, 3.5, 17.0), 46, d=1.4), handheld=0.4)
    d['dirs'] = {'me': '0>determined', 'danny': '0>neutral, danny>huge_shock', 'owen': '0>chill_smirk'}

    # ================= 22-23: a piece of chalk floated up off the ground, all by itself, and drew one giant arrow. Right at Owen.
    CH0 = (1.6, 0.12, 19.6)
    d = shot('rv01_chalk', TOWN, DUSK, lights=DUSK_L, close=True, pitch_ok=True)
    T = d['T']
    a_, p_, c_ = climax(me_kw=dict(poses=[dict(t=0, pose='point')]))
    d['actors'], d['crowd'] = a_, c_
    d['props'] = p_ + [keyed('ck', 'role/chalk', [(0, CH0, (0, 30, 0)), (0.5, CH0, (0, 30, 0)), (T, (CH0[0], 0.5, CH0[2]), (0, 30, 20))])]
    d['camera'] = dict(keys=push(T, (3.0, 1.4, 23.0), (1.6, 0.4, 19.6), 40, d=1.2), handheld=0.04)
    d['dirs'] = {'me': '0>determined'}

    d = shot('rv01b_float', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, wide=1.0)
    T = d['T']
    a_, p_, c_ = climax(me_kw=dict(poses=[dict(t=0, pose='point'), dict(t=0.5, pose='recoil')]))
    d['actors'], d['crowd'] = a_, c_
    d['props'] = p_ + [keyed('ck', 'role/chalk', [(0, (CH0[0], 0.5, CH0[2]), (0, 30, 20)), (T, (CH0[0], 3.6, CH0[2]), (0, 80, 70))])]
    d['bursts'] = [chalkdust(0.05, (CH0[0], 0.3, CH0[2]))]
    d['camera'] = dict(keys=push(T, (-6.0, 2.4, 26.4), (0.9, 3.0, 17.8), 48, d=1.0, rise=0.6), handheld=0.35)
    d['dirs'] = {'me': '0>determined, floated>huge_shock', 'owen': '0>huge_shock'}
    d['_crowd'] = 'floated>gasp'
    d['actors'][0]['rotY'] = -65

    d = shot('rv02_itself', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    a_, p_, c_ = climax(me_kw=dict(poses=[dict(t=0, pose='recoil')]))
    d['actors'], d['crowd'] = a_, c_
    d['props'] = p_ + [keyed('ck', 'role/chalk', [(0, (CH0[0], 3.6, CH0[2]), (0, 80, 70)), (T, (CH0[0] + 0.2, 3.9, CH0[2]), (0, 120, 70))], bob=dict(amp=0.08, hz=1.6))]
    d['camera'] = dict(keys=CU('me', T, -80, dist=6.4, push_=0.7), handheld=0.05, focus='me.Head')
    d['dirs'] = {'me': '0>huge_shock'}

    d = shot('rv03_drew', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, wide=1.0)
    T = d['T']
    a_, p_, c_ = climax(me_kw=dict(poses=[dict(t=0, pose='recoil')]), owen_kw=dict(poses=[dict(t=0, pose='pockets')]))
    d['actors'], d['crowd'] = a_, c_
    td = arrow_times(T)
    d['props'] = p_ + giant_arrow(td) + [keyed('ck', 'role/chalk', arrow_chalk(td, T, ((CH0[0], 3.9, CH0[2]), (0, 120, 70))))]
    d['bursts'] = arrow_dust(td)
    d['camera'] = dict(keys=push(T, (-2.6, 7.4, 25.6), (3.9, 1.5, 15.6), 52, d=0.8), handheld=0.35)
    d['dirs'] = {'me': '0>huge_shock', 'owen': '0>sweat_nervous', 'danny': '0>huge_shock'}
    d['actors'][0]['rotY'] = -10

    d = shot('rv04_owen', TOWN, DUSK, lights=DUSK_L, close=True, pitch_ok=True, wide=1.0)
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(poses=[dict(t=0, pose='pockets'), dict(t=0.15, pose='recoil', fast=True)]))
    d['actors'], d['crowd'] = a_, c_
    d['props'] = p_ + giant_arrow() + [P('ck', 'role/chalk', (GHEAD[0] + 2.6, 0.5, ARROW_Z + 0.4), (0, 0, 40))]
    d['camera'] = dict(keys=push(T, (1.2, 2.8, 20.8), (7.9, 3.6, 15.5), 50, d=0.9), handheld=0.4)
    d['dirs'] = {'owen': '0>huge_shock'}

    # ================= 24: Owen laughed: "See? The Ghost is messing with you."
    d = shot('rw01_laugh', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(poses=[dict(t=0, pose='recoil'), dict(t=0.2, pose='shrug')]))
    d['actors'], d['crowd'] = a_, c_
    d['props'] = p_ + giant_arrow()
    d['camera'] = dict(keys=CU('owen', T, -65, dist=6.4, push_=0.6), handheld=0.05, focus='owen.Head')
    d['dirs'] = {'owen': '0>sweat_nervous, laughed>squint_laugh'}

    d = shot('rw02_see', TOWN, DUSK, lights=DUSK_L, close=True, talk=True, say=[('owen', 24, 'the', 24, 'you')])
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(poses=[dict(t=0, pose='talk_hands')]))
    d['actors'], d['crowd'] = a_, c_
    d['props'] = p_ + giant_arrow()
    d['camera'] = dict(keys=CU('owen', T, -70, dist=4.0, push_=0.4), handheld=0.05, focus='owen.Head')
    d['dirs'] = {'owen': '0>squint_laugh, messing>sweat_nervous'}

    # ================= 25-26: that's when it hit me (push in); I never told Owen the Thief took Noodle (the steps, again); me
    d = shot('rx01_hit', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    a_, p_, c_ = climax()
    d['actors'], d['crowd'] = a_, c_
    d['props'] = p_ + giant_arrow()
    d['actors'][0]['rotY'] = -60
    d['camera'] = dict(keys=CU('me', T, -50, dist=7.0, push_=2.4), handheld=0.03, focus='me.Head')
    d['dirs'] = {'me': '0>skeptical, hit>huge_shock'}

    d = shot('rx02_never', TOWN, DAWN, close=True, cont={'break': True})     # the morning steps again: "We'll find Noodle"
    T = d['T']
    d['props'] = street(door=95)
    d['actors'] = [owen(STEP, -60, poses=[dict(t=0, pose='talk_hands')]), me((-4.7, 0.45, 4.0), 60, poses=[dict(t=0, pose='sad')])]
    d['camera'] = dict(keys=CU('owen', T, -55, dist=5.0, push_=0.8), handheld=0.03, focus='owen.Head')
    d['dirs'] = {'owen': '0>happy', 'me': '0>sad'}

    d = shot('rx03_told', TOWN, DUSK, lights=DUSK_L, close=True, cont={'break': True})
    T = d['T']
    a_, p_, c_ = climax()
    d['actors'], d['crowd'] = a_, c_
    d['props'] = p_ + giant_arrow()
    d['actors'][0]['rotY'] = -70
    d['camera'] = dict(keys=CU('me', T, -60, dist=5.4, push_=1.0), handheld=0.03, focus='me.Head')
    d['dirs'] = {'me': '0>huge_shock, noodle>rage'}

    # ================= 27-28: I looked at my best friend; I pointed; "Owen. You're the Thief." (whip + shake)
    d = shot('ry01_looked', TOWN, DUSK, lights=DUSK_L, close=True, pitch_ok=True)
    T = d['T']
    a_, p_, c_ = climax(me_kw=dict(poses=[dict(t=0, pose='stand')]))
    d['actors'], d['crowd'] = a_, c_
    d['actors'][0]['rotY'] = 90
    d['props'] = p_ + giant_arrow()
    d['camera'] = dict(keys=push(T, (-2.6, 5.0, 19.4), (7.6, 3.8, 15.4), 40, d=1.6), handheld=0.04)
    d['dirs'] = {'owen': '0>smile_small, friend>sweat_nervous'}
    d['qc_ignore'] = ['back_of_head_fg']

    d = shot('ry02_pointed', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, wide=1.0)
    T = d['T']
    a_, p_, c_ = climax(me_kw=dict(poses=[dict(t=0, pose='stand'), dict(t=0.15, pose='point', fast=True)]))
    d['actors'], d['crowd'] = a_, c_
    d['actors'][0]['rotY'] = 90
    d['props'] = p_ + giant_arrow()
    d['camera'] = dict(keys=push(T, (9.4, 3.4, 20.8), (0.8, 3.6, 17.2), 48, d=1.6), handheld=0.4)
    d['dirs'] = {'me': '0>determined', 'owen': '0>sweat_nervous'}

    d = shot('ry03_thief', TOWN, DUSK, lights=DUSK_L, close=True, talk=True, say=[('me', 28, 'owen', 28, 'thief')])
    T = d['T']
    a_, p_, c_ = climax(me_kw=dict(poses=[dict(t=0, pose='point')]))
    d['actors'], d['crowd'] = a_, c_
    d['actors'][0]['rotY'] = 70
    d['props'] = p_ + giant_arrow()
    d['camera'] = dict(keys=CU('me', T, 55, dist=5.8, push_=1.2), handheld=0.05, focus='me.Head', shake=[dict(t=0.05, amp=0.3, dur=0.4), dict(t=R(d, 'thief', 28), amp=0.2, dur=0.3)])
    d['dirs'] = {'me': '0>rage'}

    # ================= 29: the whole street went silent
    d = shot('rz01_silent', TOWN, DUSK, lights=DUSK_L, pitch_ok=True)
    T = d['T']
    a_, p_, c_ = climax(me_kw=dict(poses=[dict(t=0, pose='point')]), owen_kw=dict(poses=[dict(t=0, pose='recoil')]))
    d['actors'], d['crowd'] = a_, c_
    d['actors'][0]['rotY'] = 90
    d['props'] = p_ + giant_arrow()
    d['camera'] = dict(keys=push(T, (0.0, 14.0, 36.0), (0.0, 1.0, 15.0), 52, d=1.2), handheld=0.02)
    d['dirs'] = {'me': '0>rage', 'owen': '0>huge_shock', 'danny': '0>gasp'}

    # ================= 30: from inside Owen's hood, something went squeak (push in on the hood; the bone wiggles)
    d = shot('rA01_hood', TOWN, DUSK, lights=DUSK_L, close=True, pitch_ok=True)
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(poses=[dict(t=0, pose='recoil'), dict(t=0.4, pose='pockets')]))
    d['actors'], d['crowd'] = a_, c_
    d['actors'][1]['rotY'] = -150
    d['props'] = p_ + giant_arrow()
    d['camera'] = dict(keys=push(T, (11.4, 5.8, 10.2), (7.6, 4.6, 15.2), 44, d=2.0), handheld=0.03)
    d['dirs'] = {'owen': '0>sweat_nervous'}
    d['qc_ignore'] = ['face_back']

    d = shot('rA02_squeak', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(poses=[dict(t=0, pose='pockets')], look=[dict(t=0, yaw=0, pitch=0), dict(t=0.3, yaw=-30, pitch=0), dict(t=0.6, yaw=25, pitch=0)]))
    d['actors'], d['crowd'] = a_, c_
    d['actors'][1]['rotY'] = -120
    d['actors'][1]['props'] = [dict(BONE_TIP, rot=[0, 0, 50])]
    d['props'] = p_ + giant_arrow()
    d['bursts'] = [sparkle(R(d, 'squeak', 30), (8.2, 5.4, 15.8), '#ff6a6a', 12, 0.12, 0.6, 0.6)]
    d['camera'] = dict(keys=CU('owen', T, -60, dist=6.4, push_=0.8, dy=0.0), handheld=0.04, focus='owen.Head', shake=[dict(t=R(d, 'squeak', 30), amp=0.08, dur=0.25)])
    d['dirs'] = {'owen': '0>sweat_nervous, squeak>huge_shock'}

    # ================= 31: Noodle's squeaky bone fell out; from Owen's garage, barking
    BONE_TOP = (8.0, 5.1, 15.9)
    d = shot('rB01_bone', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(poses=[dict(t=0, pose='pockets')]))
    d['actors'], d['crowd'] = a_, c_
    d['actors'][1]['rotY'] = -110
    d['props'] = p_ + giant_arrow()
    d['camera'] = dict(keys=CU('owen', T, -60, dist=5.6, push_=0.8), handheld=0.04, focus='owen.Head')
    d['dirs'] = {'owen': '0>huge_shock'}

    d = shot('rB02_fell', TOWN, DUSK, lights=DUSK_L, pitch_ok=True)
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(bone=False, poses=[dict(t=0, pose='pockets'), dict(t=0.3, pose='recoil')]))
    d['actors'], d['crowd'] = a_, c_
    d['actors'][1]['rotY'] = -110
    d['props'] = p_ + giant_arrow() + [keyed('bn', 'role/bone', [(0, BONE_TOP, (0, 0, 60)), (0.08, (BONE_TOP[0] + 0.3, BONE_TOP[1] + 0.3, BONE_TOP[2] + 0.4), (0, 0, 90)),
                                                                              (0.42, (6.8, 0.18, 17.6), (0, 30, 180)), (0.55, (6.5, 0.6, 18.0), (0, 40, 200)),
                                                                              (0.7, (6.2, 0.18, 18.3), (0, 50, 180)), (T, (6.2, 0.18, 18.3), (0, 50, 180))])]
    d['camera'] = dict(keys=push(T, (3.4, 3.2, 24.0), (6.6, 2.0, 16.6), 46, d=1.0), handheld=0.04)
    d['dirs'] = {'owen': '0>huge_shock', 'me': '0>rage'}

    BONE_DOWN = P('bn', 'role/bone', (6.2, 0.18, 18.3), (0, 50, 180))
    d = shot('rB03_turn', TOWN, DUSK, lights=DUSK_L, pitch_ok=True)
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(bone=False))
    d['actors'], d['crowd'] = a_, c_
    for a in d['actors']:
        a['look'] = [dict(t=0, yaw=0, pitch=0), dict(t=0.25, yaw=-60, pitch=0)]
    d['actors'][0]['rotY'] = 60
    d['props'] = p_ + giant_arrow() + [BONE_DOWN]
    d['camera'] = dict(keys=WU('me', T, 20, dist=6.4, push_=0.6, yaw2=32), handheld=0.4, focus='me.Head')
    d['dirs'] = {'me': '0>huge_shock', 'owen': '0>sweat_nervous', 'danny': '0>huge_shock'}
    d['qc_ignore'] = ['face_back']

    d = shot('rB04_garage', TOWN, DUSK, lights=DUSK_L + [dict(pos=[30.5, 5.6, 4.0], color='#ffd08a', intensity=12, dist=10)], pitch_ok=True, wide=1.0)
    T = d['T']
    shk = [(0, (0, 0, 0))] + [(0.1 + k * 0.12, (3.0 if k % 2 == 0 else -2.0, 0, 0)) for k in range(int((T - 0.1) / 0.12))]
    d['props'] = [p for p in street(arrows_=True) if p['id'] != 'gdoor'] + [keyed('gdoor', 'role/garage_door', [(t, GHINGE, r) for t, r in shk])]
    d['bursts'] = [sparkle(0.1 + k * 0.25, (30.5 + (k % 3 - 1) * 1.6, 2.0 + (k % 2), 3.0), '#ffffff', 10, 0.12, 0.8, 0.4) for k in range(5)]
    d['camera'] = dict(keys=push(T, (24.0, 3.6, 19.0), (30.5, 2.8, 2.6), 46, d=1.4), handheld=0.05, shake=[dict(t=0.2, amp=0.06, dur=0.8)])

    # ================= 32: Noodle came flying out and knocked me flat (whip + shake)
    d = shot('rC01_flying', TOWN, DUSK, lights=DUSK_L + [dict(pos=[30.5, 5.6, 4.0], color='#ffd08a', intensity=12, dist=10)], pitch_ok=True, wide=1.0)
    T = d['T']
    d['props'] = [p for p in street(arrows_=True) if p['id'] != 'gdoor'] + \
        [keyed('gdoor', 'role/garage_door', [(0, GHINGE, (0, 0, 0)), (0.18, GHINGE, (-95, 0, 0)), (0.3, GHINGE, (-80, 0, 0)), (T, GHINGE, (-84, 0, 0))]),
         keyed('nd', 'role/noodle', [(0, G_IN, (0, 0, 0)), (0.2, G_IN, (0, 0, 0)), (0.55, (29.0, 3.2, 7.0), (-25, -20, 0)), (T, (26.0, 4.4, 13.0), (-15, -45, 0))])]
    d['bursts'] = [sparkle(0.2, (30.5, 2.6, 3.0), '#ffd34d', 26, 0.2, 2.6, 0.8)]
    d['camera'] = dict(keys=push(T, (21.0, 2.6, 20.0), (29.0, 3.4, 5.0), 52, d=1.4), handheld=0.06, shake=[dict(t=0.18, amp=0.2, dur=0.4)])

    d = shot('rC02_flat', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, hug=['me'])
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(bone=False))
    d['crowd'] = c_
    MEF = ME_C
    pv = pivot('pv', [(0, MEF, (0, 0, 0)), (0.12, MEF, (0, 0, 0)), (0.45, MEF, (-82, 0, 0)), (T, MEF, (-80, 0, 0))])
    mm = me((0.0, 0.0, 0.0), 0, poses=[dict(t=0, pose='stand'), dict(t=0.1, pose='recoil', fast=True)], parent='pv')
    d['actors'] = [mm] + a_[1:]
    d['props'] = p_ + giant_arrow() + [BONE_DOWN, pv,
                                                     keyed('nd', 'role/noodle', [(0, (9.0, 3.6, 18.8), (-10, -80, 0)), (0.12, (2.6, 2.6, 17.6), (-20, -90, 0)),
                                                                                 (0.45, (0.2, 1.6, 16.6), (0, -100, 0)), (T, (0.2, 1.5, 16.4), (0, -110, 0))], bob=dict(amp=0.06, hz=3.0))]
    d['bursts'] = [sparkle(0.42, (0.0, 0.6, 16.6), '#ffffff', 24, 0.16, 2.0, 0.7), glowburst(0.5, (0.0, 2.0, 16.6), '#ff9ad0', 14, 1.6, 0.2)]
    d['camera'] = dict(keys=push(T, (3.4, 5.4, 26.6), (0.4, 1.8, 17.0), 46, d=1.0), handheld=0.05, shake=[dict(t=0.4, amp=0.35, dur=0.45)])
    d['dirs'] = {'me': '0>huge_shock, flat>squint_laugh'}
    d['qc_ignore'] = ['face_back', 'actor_in_geometry']

    # ================= 33: as the sun went down Ruby popped up next to me holding the chalk; she'd been the Ghost all day; poking me, helping me
    MEL = ME_C

    def lying(T, laugh=True):
        pv_ = pivot('pv', [(0, MEL, (-80, 0, 0)), (T, MEL, (-80, 0, 0))])
        m_ = me((0.0, 0.0, 0.0), 0, poses=[dict(t=0, pose='cheer' if laugh else 'stand')], parent='pv')
        nd_ = keyed('nd', 'role/noodle', [(0, (0.2, 1.5, 16.4), (0, -110, 0)), (T, (0.3, 1.5, 16.4), (0, -100, 0))], bob=dict(amp=0.05, hz=3.0))
        return m_, [pv_, nd_]

    RUBY_AT = (3.6, 0.0, 19.2)
    d = shot('rD01_sundown', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, hug=['me'], wide=1.0)
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(bone=False))
    m_, extra_p = lying(T)
    d['actors'], d['crowd'] = [m_] + a_[1:], c_
    d['props'] = p_ + giant_arrow() + [BONE_DOWN] + extra_p
    d['camera'] = dict(keys=push(T, (-3.0, 5.6, 30.0), (3.0, 4.0, 8.0), 52, d=1.2, rise=-0.5), handheld=0.04)
    d['dirs'] = {'me': '0>squint_laugh', 'owen': '0>sweat_nervous'}
    d['qc_ignore'] = ['face_back', 'actor_in_geometry', 'face_tiny']

    d = shot('rD02_pop', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, hug=['me'])
    T = d['T']
    a_, p_, c_ = climax(owen_kw=dict(bone=False))
    m_, extra_p = lying(T)
    rb = ruby(RUBY_AT, -60, poses=[dict(t=0, pose='cheer'), dict(t=0.5, pose='stand')], props=[dict(CHALK_HAND)])
    rb['move'] = [dict(t=-1, pos=[RUBY_AT[0], -30.0, RUBY_AT[2]], rotY=-60), dict(t=0.18, pos=[RUBY_AT[0], -30.0, RUBY_AT[2]], rotY=-60),
                  dict(t=0.2, pos=list(RUBY_AT), rotY=-60, cut=True), dict(t=99, pos=list(RUBY_AT), rotY=-60)]
    d['actors'], d['crowd'] = [m_, rb] + a_[1:], c_
    d['props'] = p_ + giant_arrow() + [BONE_DOWN] + extra_p
    d['bursts'] = [glowburst(0.2, (RUBY_AT[0], 2.4, RUBY_AT[2]), '#bff0ff', 50, 2.6, 0.22, 1.2), glowburst(0.22, (RUBY_AT[0], 2.4, RUBY_AT[2]), '#ffffff', 20, 1.4, 0.3, 0.8)]
    d['camera'] = dict(keys=push(T, (1.8, 4.2, 27.0), (2.5, 2.8, 17.6), 48, d=1.4), handheld=0.35, shake=[dict(t=0.2, amp=0.12, dur=0.3)])
    d['dirs'] = {'me': '0>squint_laugh, popped>huge_shock', 'ruby': '0>sparkle_eyes'}
    d['qc_ignore'] = ['face_back', 'actor_in_geometry']

    d = shot('rD03_chalk', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    d['actors'] = [ruby(RUBY_AT, -40, poses=[dict(t=0, pose='hold_look')], props=[dict(CHALK_HAND)])]
    d['props'] = street(arrows_=True) + giant_arrow()
    d['camera'] = dict(keys=CU('ruby', T, -30, dist=5.6, push_=0.7), handheld=0.04, focus='ruby.Head')
    d['dirs'] = {'ruby': '0>smirk_cool'}

    d = shot('rD04_ghost', TOWN, DUSK, lights=DUSK_L + [dict(pos=[3.2, 4.2, 20.4], color='#9ae8ff', intensity=10, dist=6, accent=True)], close=True, pitch_ok=True)
    T = d['T']
    rb = ruby(RUBY_AT, -30, poses=[dict(t=0, pose='hold_look')], props=[dict(asset='role/card_ghost', on='RightArm', offset=[0, -2.15, 0.45], rot=[0, 0, 0])])
    d['actors'] = [rb, me((0.2, 0.0, 15.2), 40, poses=[dict(t=0, pose='stand')])]
    d['props'] = street(arrows_=True) + giant_arrow() + [P('nd', 'role/noodle', (0.2, 0.0, 20.8), (0, 30, 0))]
    d['bursts'] = [glowburst(0.1, (RUBY_AT[0] - 0.6, 3.4, RUBY_AT[2] + 0.6), '#bff0ff', 20, 1.0, 0.12)]
    d['camera'] = dict(keys=push(T, (1.8, 4.0, 27.0), (2.0, 3.4, 18.0), 48, d=1.2), handheld=0.35)
    d['dirs'] = {'ruby': '0>smirk_cool, ghost>happy', 'me': '0>starry'}

    d = shot('rD05_poke', TOWN, DUSK, lights=DUSK_L, pitch_ok=True, wide=1.0)
    T = d['T']
    rb = ruby((3.6, 0.0, 14.2), -30, poses=[dict(t=0, pose='stand'), dict(t=0.15, pose='point', fast=True), dict(t=0.6, pose='happy_bounce')])
    d['actors'] = [rb, me((0.6, 0.0, 17.8), 15, poses=[dict(t=0, pose='stand'), dict(t=0.25, pose='recoil', fast=True), dict(t=0.6, pose='cheer')])]
    d['props'] = street(arrows_=True) + giant_arrow() + [P('nd', 'role/noodle', (-2.0, 0.0, 19.8), (0, 60, 0))]
    d['camera'] = dict(keys=push(T, (3.0, 3.5, 27.0), (1.8, 3.5, 16.6), 48, d=1.2), handheld=0.4)
    d['dirs'] = {'ruby': '0>squint_laugh', 'me': '0>huge_shock, helping>big_laugh'}

    # ================= 34: Owen shrugged (Forgive Owen? card): "I had to steal something. At least I didn't steal from a stranger."
    d = shot('rE01_shrug', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    d['actors'] = [owen(OWEN_C, -90, bone=False, poses=[dict(t=0, pose='stand'), dict(t=0.15, pose='shrug')])]
    d['props'] = street(arrows_=True) + giant_arrow()
    d['camera'] = dict(keys=MS('owen', T, -65, dist=8.6, push_=0.8), handheld=0.04, focus='owen.Head')
    d['dirs'] = {'owen': '0>sweat_nervous, shrugged>blush_shy'}

    d = shot('rE02_had', TOWN, DUSK, lights=DUSK_L, close=True, talk=True, say=[('owen', 34, 'i', 34, 'something')])
    T = d['T']
    d['actors'] = [owen(OWEN_C, -90, bone=False, poses=[dict(t=0, pose='shrug'), dict(t=0.4, pose='talk_hands')])]
    d['props'] = street(arrows_=True) + giant_arrow()
    d['camera'] = dict(keys=CU('owen', T, -70, dist=5.6, push_=0.6), handheld=0.04, focus='owen.Head')
    d['dirs'] = {'owen': '0>blush_shy, steal>chill_smirk'}

    d = shot('rE03_least', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    d['actors'] = [owen(OWEN_C, -80, bone=False, poses=[dict(t=0, pose='hold_look')], props=[dict(asset='role/card_mask', on='RightArm', offset=[0, -2.15, 0.45], rot=[0, 0, 0])])]
    d['props'] = street(arrows_=True) + giant_arrow()
    d['camera'] = dict(keys=CU('owen', T, -60, dist=6.0, push_=0.8), handheld=0.04, focus='owen.Head')
    d['dirs'] = {'owen': '0>chill_smirk, stranger>smile_small'}

    # ================= 35: Ruby says never trust him again; I still haven't decided (me holding Noodle)
    d = shot('rF01_ruby', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    d['actors'] = [ruby(RUBY_AT, 80, poses=[dict(t=0, pose='cross_arms')], look=[dict(t=0, yaw=10, pitch=0)])]
    d['props'] = street(arrows_=True) + giant_arrow()
    d['camera'] = dict(keys=CU('ruby', T, 60, dist=6.0, push_=0.6), handheld=0.04, focus='ruby.Head')
    d['dirs'] = {'ruby': '0>side_eye'}

    d = shot('rF02_him', TOWN, DUSK, lights=DUSK_L, close=True)
    T = d['T']
    d['actors'] = [owen(OWEN_C, -90, bone=False, poses=[dict(t=0, pose='pockets')])]
    d['props'] = street(arrows_=True) + giant_arrow()
    d['camera'] = dict(keys=CU('owen', T, -65, dist=6.2, push_=0.5), handheld=0.04, focus='owen.Head')
    d['dirs'] = {'owen': '0>blush_shy'}

    d = shot('rF03_decided', TOWN, DUSK, lights=DUSK_L, pitch_ok=True)
    T = d['T']
    d['actors'] = [me((3.6, 0.0, 20.2), 0, poses=[dict(t=0, pose='carry')], props=[dict(asset='role/noodle', on='LeftArm', offset=[-0.9, -2.0, 0.9], rot=[0, 90, 0], size=0.6)]),
                   ruby((0.0, 0.0, 15.4), 30, poses=[dict(t=0, pose='cross_arms')]), owen((7.6, 0.0, 15.4), -30, bone=False, poses=[dict(t=0, pose='pockets')])]
    d['props'] = street(arrows_=True) + giant_arrow()
    d['camera'] = dict(keys=push(T, (3.6, 4.6, 32.5), (3.6, 3.4, 17.6), 52, d=1.2), handheld=0.04)
    d['dirs'] = {'me': '0>skeptical, decided>confused', 'ruby': '0>side_eye', 'owen': '0>blush_shy'}

    # ================= 36: but I check his hood every single morning (the steps, next dawn); Because -> the hook (cards rise, camera swings to the hook)
    d = shot('rG01_check', TOWN, DAWN, close=True, pitch_ok=True, cont={'break': True}, wide=1.0)
    T = d['T']
    d['props'] = street(door=95)
    d['actors'] = [owen(STEP, -80, bone=False, poses=[dict(t=0, pose='pockets')]), me((-4.7, 0.45, 4.0), 110, poses=[dict(t=0, pose='point')], look=[dict(t=0, yaw=0, pitch=10)])]
    d['camera'] = dict(keys=push(T, (4.4, 4.3, 12.6), (-2.7, 3.8, 4.8), 48, d=1.2), handheld=0.35)
    d['dirs'] = {'me': '0>squint_doubt', 'owen': '0>sweat_nervous'}

    d = shot('rG02_loop', TOWN, DAWN, lights=HOOK_GLOW + [HOOK_FACE], pitch_ok=True, wide=1.0)
    T = d['T']
    dur = d['dur']
    cards = []
    for k, cd in enumerate(HOOK_CARDS):
        p, r = cd['pos'], cd['rot']
        low = (p[0], p[1] - 7.0, p[2] - 3.5)     # behind the porch roof / under the gable, they float up into the hook spots
        cards.append(keyed(cd['id'], cd['asset'], [(0, low, r), (0.15 + 0.1 * k, low, r), (dur, p, r), (T, p, r)], size=cd['size']))
    d['props'] = street() + cards
    d['actors'] = [me(WIN_IN, 0, look=[dict(t=0, yaw=-10, pitch=0), dict(t=dur, yaw=-6, pitch=-22)])]
    m = HOOK_CARDS[1]['pos']
    d['bursts'] = [glowburst(dur - 0.25, (m[0], m[1], m[2] + 0.4), '#ff5a4a', 20, 1.8, 0.14, 1.2)]
    d['camera'] = dict(keys=[cam(0, (3.6, 4.8, 8.2), (3.1, 4.4, 1.2), 46), cam(dur, HOOK_EYE, HOOK_TGT, HOOK_FOV, ease='inOutSine'), cam(T, HOOK_EYE, HOOK_TGT, HOOK_FOV)], handheld=0.0)
    d['dirs'] = {'me': '0>squint_doubt, because>gasp'}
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
    W = d.get('wide', WIDE.get(d['set'], 1.0))   # portrait frames: pull every non-CU camera back so bodies read full
    for k in s['camera']['keys']:
        if 'look' in k:   # orbit keys follow an actor: distance already chosen
            continue
        e, g = k['pos'], k['target']
        w = W
        if d['set'] == TOWN and e[2] > g[2] and g[2] + (e[2] - g[2]) * w > ZMAX:   # never back into the south row of houses
            w = max(1.0, (ZMAX - g[2]) / (e[2] - g[2])) if e[2] < ZMAX else 1.0
        k['pos'] = [round(g[i] + (e[i] - g[i]) * w, 2) for i in range(3)]
        k['fov'] = min(55, max(40, k['fov']))
        p = pitch_of(k)
        if abs(p) > 5.01 and not d.get('pitch_ok'):
            print(f"   ! PITCH {d['name']}: camera pitch {p:.1f} deg outside +-5")
    s['camera'].setdefault('bokeh', 0)
    if d['name'] not in CAM_LOCKED:   # owner, Dec 23: the camera is alive (slight handheld) in every shot but the approved cold open + loop
        for p in s.get('props', []):                   # things that appear out of the ground pop in place (the spline used to overshoot: they floated)
            for k0, k1 in zip(p.get('keys', []), p.get('keys', [])[1:]):
                if abs(k0['pos'][1] - k1['pos'][1]) > 15 and k1['t'] - k0['t'] < 0.1:
                    k1['cut'] = True
        s['camera']['handheld'] = max(HAND_MIN, s['camera'].get('handheld', 0))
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


GOLD, RED, GHOST, DOG = '#ffcd40', '#ff5a5a', '#9ae8ff', '#ff9a3a'
KEYWORDS = {'HERO': GOLD, 'HERO,': GOLD, 'HERO.': GOLD, 'STAR.': GOLD, 'GOLD': GOLD, 'THIEF': RED, 'THIEF,': RED, 'THIEF.': RED, 'THIEF."': RED,
            'STEAL': RED, 'STOLE': RED, 'MASK': RED, 'BLACK': RED, 'GHOST': GHOST, 'GHOST,': GHOST, 'GHOST.': GHOST, 'INVISIBLE': GHOST,
            'CHALK': GHOST, 'ARROW.': GHOST, 'ARROWS': GHOST, 'NOODLE.': DOG, 'NOODLE."': DOG, "NOODLE'S": DOG, 'NOODLE': DOG, 'DOG,': DOG,
            'BONE': DOG, 'SQUEAK.': DOG, 'OWEN': '#7affc8', 'OWEN.': '#7affc8', '"OWEN.': '#7affc8', "OWEN'S": '#7affc8', 'RUBY': '#ff9ad0',
            'RUBY.': '#ff9ad0', 'RUBY,': '#ff9ad0', 'DANNY.': '#c8b8ff', 'DANNY': '#c8b8ff', "DANNY'S": '#c8b8ff', 'SUNSET.': DOG, 'GUESS.': GOLD,
            'GUESS': GOLD, 'FOREVER.': RED, 'HOOD': '#7affc8', 'GARAGE,': '#7affc8', 'SECRET': GOLD}
WHIP_IN = {'ra05_hero', 'ry03_thief', 'rC02_flat'}   # ra05: the whip back from the cold open to the setup
CUT_IN = {'ra02_flash', 'ra03_face'}   # the cold open: hard cuts      # owner: whip + shake on "Owen. You're the Thief." and on Noodle knocking me flat


def write_edit(rows, sets):
    fr = lambda t: round(round(t * FPS) / FPS, 4)  # noqa: E731
    shots = []
    for i, (name, t0, t1, *_) in enumerate(rows):
        s = dict(file=f'{name}.mp4', dur=round(fr(t1) - fr(t0), 4))
        if i and name in WHIP_IN:
            s['in'] = 'whip'
        elif name in CUT_IN:
            s['in'] = 'cut'
        elif i and sets[i] != sets[i - 1]:
            s['in'], s['frames'] = 'dissolve', 6     # location / time change: a short cross-fade
        else:
            s['in'] = 'cut'
        shots.append(s)
    # SFX: click / chime / ting only
    sfx = [dict(kind='chime', t=0.05, vol=0.4),
           *[dict(kind='click', t=round(TIMES['ra02_flash'][0] + 0.12 + 0.2 * k + 0.18, 3), vol=0.3) for k in range(4)],   # the cold-open chalk scratches
           dict(kind='ting', t=ws_('hero', 0, dt=0.15), vol=0.4), dict(kind='ting', t=ws_('thief', 0, dt=0.15), vol=0.4), dict(kind='ting', t=ws_('ghost', 0, dt=0.15), vol=0.4),
           dict(kind='click', t=ws_('pillow', 1), vol=0.35),
           dict(kind='click', t=ws_('point', 4), vol=0.4), dict(kind='chime', t=ws_('comes', 4), vol=0.4), dict(kind='click', t=ws_('gone', 4), vol=0.5),
           dict(kind='ting', t=ws_('hat', 6), vol=0.35), dict(kind='click', t=ws_('tree', 6), vol=0.45),
           dict(kind='chime', t=ws_('gold', 7), vol=0.5),
           dict(kind='click', t=ws_('empty', 8), vol=0.45), dict(kind='ting', t=ws_('mask', 8), vol=0.45),
           dict(kind='click', t=ws_('six', 13), vol=0.35),
           dict(kind='click', t=ws_('tugged', 17), vol=0.4), dict(kind='ting', t=ws_('arrows', 17), vol=0.3), dict(kind='click', t=ws_('poking', 17), vol=0.45),
           dict(kind='ting', t=ws_('floated', 22), vol=0.4), *[dict(kind='click', t=round(ws_('drew', 22) + 0.12 + 0.22 * k, 3), vol=0.35) for k in range(5)],
           dict(kind='chime', t=ws_('hit', 25), vol=0.5),
           dict(kind='click', t=ws_('thief', 28, dt=0.05), vol=0.8), dict(kind='ting', t=ws_('thief', 28, dt=0.07), vol=0.45),
           dict(kind='ting', t=ws_('squeak', 30), vol=0.6),
           dict(kind='click', t=ws_('fell', 31), vol=0.5), dict(kind='click', t=ws_('barking', 31), vol=0.5),
           dict(kind='click', t=ws_('knocked', 32), vol=0.85),
           dict(kind='chime', t=ws_('popped', 33), vol=0.5),
           dict(kind='ting', t=ws_('shrugged', 34), vol=0.4),
           dict(kind='chime', t=ws_('because', 36), vol=0.4)]
    lab = lambda t0, t1, txt, col='#ffffff', size=92: dict(t0=round(t0, 2), t1=round(t1, 2), y=0.16, lines=[dict(text=txt, size=size, color=col)])  # noqa: E731
    cards = [lab(0.0, TIMES['ra02_flash'][0], 'WHO?', RED, 130),   # the hook frame card
             lab(ws_('suspect', 13, dt=-0.05), ws_('he', 13, dt=-0.1), 'SUSPECT #1', '#c8b8ff', 100),
             lab(ws_('suspect', 14, dt=-0.05), ws_('the', 14, dt=-0.1), 'SUSPECT #2', '#ff9ad0', 100),
             lab(ws_('shrugged', 34, dt=-0.1), ws_('at', 34, dt=-0.1), 'Forgive Owen? \U0001F91D or \U0001F6AB', '#ffffff', 96)]   # owner: the either/or beat
    E = dict(name='role', fps=FPS, size=[1080, 1920], lines=[L['text'] for _, L in sorted(LINES.items())],
             voice=dict(segments=[[0.0, END]]), shots=shots, tail=TAIL, sfx=sfx,
             music=dict(volume=0.16, start=0), captions=dict(y=0.6, size=104, colors=KEYWORDS), cards=cards)
    json.dump(E, open(f'{RENDER}/shots/edit_role.json', 'w'), indent=1)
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
