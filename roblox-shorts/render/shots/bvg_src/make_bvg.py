#!/usr/bin/env python3
"""Boys vs Girls battle pair: writes shots/bvg_girls/b*.json + shots/bvg_boys/b*.json (+ shots/edit_bvg_<v>.json).

    python3 shots/bvg_src/make_bvg.py [--pics]      # --pics: render the two screen pictures first (render.js)

Two ~14 s Shorts with the SAME neon arena and beats, mirrored. GIRLS: Mia (cast/bvg/bvg_mia: holographic jacket, giant
bow) is the hero on the pink side (x > 0); BOYS: Kai (cast/bvg/bvg_kai: lightning jacket, blue cap) on the blue side
(x < 0). The other hero is "the other side" in the tug-of-war, the smirk, the VS meters and the jab gag.
The voices are approved and final (scratchpad bvg/<v>_vo_v5.mp3, Scribe words <v>_v4.stt.json); every shot starts on a
word (CUTS = word indices) and everything is written once on the video timeline, each shot is a slice [t0, t1).
Only the hero's mouth moves (she / he is the one talking to camera). Captions, comment bubbles and the whip are added
by assemble_bvg.py.
"""
import argparse
import copy
import json
import math
import os
import random
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
SCR = "/tmp/claude-0/s/300375406314/scratchpad/bvg"
FPS = 30
HW = json.load(open(os.path.join(ROOT, "assets", "cast", "bvg", "wear.json")))
V2 = json.load(open(os.path.join(ROOT, "assets", "cast", "v2", "index.json")))
TAIL = 0.4

VERSIONS = {
    "girls": dict(hero="mia", other="kai", S=1, stt="girls_v4.stt.json", vo="girls_vo_v5.mp3",
                  # shot starts: word index (into the Scribe word list) per beat
                  cuts=dict(b01=0, b02=1, b03=5, b04=9, b05=11, b06=14, b08=20, b09=25, b10=30, b11=38, b12=41, b13=45,
                            b14=47, b15=50, b16=53)),
    "boys": dict(hero="kai", other="mia", S=-1, stt="boys_v4.stt.json", vo="boys_vo_v5.mp3",
                 cuts=dict(b01=0, b02=1, b03=5, b04=8, b05=11, b06=14, b08=20, b09=24, b10=27, b11=35, b12=38, b13=42,
                           b14=44, b15=47, b16=50)),
}
NAMES = dict(b01="hook", b02="tug", b03="smirk", b04="shock", b05="bad", b06="prove", b07="mean", b08="jab1", b09="jab2",
             b10="screens", b11="meters", b12="loser", b13="deleted", b14="buttons", b15="comment", b16="go")
CHAR = {"mia": "bvg_mia", "kai": "bvg_kai"}
CROWD = ["blokko", "theo", "leo", "nova", "zack", "tim", "milo"]
ARENA_LIGHTS = [{"pos": [-9, 9, 5], "color": "#4a7bff", "intensity": 70, "dist": 34},
                {"pos": [9, 9, 5], "color": "#ff4fae", "intensity": 70, "dist": 34},
                {"pos": [0, 12, 14], "color": "#f2e8ff", "intensity": 40, "dist": 40}]
SIGN_Z = -9.0
SCREEN = {"b": [-3.45, 2.0, -9.6], "g": [3.45, 2.0, -9.6]}   # screen_b (Kai) on the blue side, screen_g (Mia) pink


# ------------------------------------------------------------------ words
def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1 and not w.endswith("le"):
        n -= 1
    return max(1, n)


def load_words(stt):
    d = json.load(open(os.path.join(SCR, stt)))
    return [{"text": x["text"], "t": [x["start"], max(x["end"], x["start"] + 0.1)], "syl": syllables(x["text"])}
            for x in d.get("words", d) if x.get("type", "word") == "word"]


def audio_len(vo):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(SCR, vo)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


# ------------------------------------------------------------------ helpers
def actor(aid, who, pos, rotY=0, poses=None, faces=None, look=None, talk=None, **kw):
    if who in CHAR:
        e = HW[CHAR[who]]
    else:
        e = V2[who]
    a = {"id": aid, "asset": e["asset"], "wear": copy.deepcopy(e["wear"]), "pos": list(pos), "rotY": rotY, "blink": True, "idle": 0.9,
         "poses": poses or [{"t": 0, "pose": "stand"}], "faces": faces or [{"t": 0, "face": "happy"}]}
    if look:
        a["look"] = look
    if talk:
        a["talk"] = talk
    a.update(kw)
    return a


def talk_for(words, t0, t1):
    r = []
    for w in words:
        a, b = w["t"]
        if b > t0 and a < t1:
            r.append([round(max(a, t0) - t0, 3), round(min(b, t1) - t0, 3), w["syl"]])
    return r


def cam(look, t, d, yaw=0, pitch=4, fov=30, off=(0, 0.5, 0), **kw):
    k = {"t": round(t, 3), "look": look, "off": list(off), "orbit": [yaw, pitch, d], "fov": fov}
    k.update(kw)
    return k


def lit(t, pos, target, fov, **kw):
    k = {"t": round(t, 3), "pos": list(pos), "target": list(target), "fov": fov}
    k.update(kw)
    return k


def arena_props(extra=None, fills=None, sign=True):
    """The arena's fixed furniture: the VS sign (+ meter fills, parked low). Screen shots leave the sign out (the
    screens stand where it stands)."""
    fb, fp = fills or ({"pos": [-3.9, 0.0, SIGN_Z + 1.2]}, {"pos": [3.9, 0.0, SIGN_Z + 1.2]})
    ps = [{"id": "sign", "asset": "bvg/vs_sign", "pos": [0, 0, SIGN_Z]},
          dict({"id": "fill_b", "asset": "bvg/fill_b"}, **fb), dict({"id": "fill_p", "asset": "bvg/fill_p"}, **fp)]
    return (ps if sign else []) + (extra or [])


def screens(z=-9.6, hide=None):
    out = []
    for w in ("b", "g"):
        p = {"id": f"screen_{w}", "asset": f"bvg/screen_{w}", "pos": [SCREEN[w][0], SCREEN[w][1], z]}
        if hide == w:
            p = dict(p, keys=hide_keys(p["pos"]))
        out.append(p)
    return out


HIDE_AT = None


def hide_keys(pos):
    t = HIDE_AT
    return [{"t": 0, "pos": pos}, {"t": t, "pos": pos}, {"t": t + 0.001, "pos": [pos[0], -60, pos[2]]}, {"t": 9, "pos": [pos[0], -60, pos[2]]}]


def shot_base(name, dur, light="frost_runway", set_="bvg/arena", lights=None):
    s = {"name": name, "duration": round(dur, 4), "fps": FPS, "size": [1080, 1920], "light": light, "ground": False,
         "saturation": 0.12, "lightScale": 1.0, "props": [], "actors": [], "lights": copy.deepcopy(ARENA_LIGHTS if lights is None else lights),
         "camera": {"keys": [], "handheld": 0.35, "bokeh": 2, "focusRange": 3.0}}
    if set_:
        s["set"] = set_
    return s


# ------------------------------------------------------------------ the beats
def build(vname, V, words, total):
    S, H, O = V["S"], V["hero"], V["other"]
    cuts = V["cuts"]
    keys = sorted(cuts, key=lambda k: cuts[k])
    t0s = {k: (0.0 if cuts[k] == 0 else round(math.floor((words[cuts[k]]["t"][0] - 0.04) * FPS) / FPS, 4)) for k in keys}
    end = round(math.ceil((total + TAIL) * FPS) / FPS, 4)
    rng = random.Random(7 if S > 0 else 11)
    hx = S * 1.4             # the hero's mark on her / his own colour
    hrot = -S * 12           # turned a little towards the middle
    hero_col, other_col = ("#ff4fae", "#3f86ff") if S > 0 else ("#3f86ff", "#ff4fae")
    hw, ow = ("g", "b") if S > 0 else ("b", "g")  # hero's / other's screen
    out = []
    for i, k in enumerate(keys):
        t0 = t0s[k]
        t1 = t0s[keys[i + 1]] if i + 1 < len(keys) else end
        dur = round((round(t1 * FPS) - round(t0 * FPS)) / FPS, 4)
        name = f"b{vname[0]}{k[1:]}_{NAMES[k]}"
        tk = talk_for(words, t0, t1)
        s = shot_base(name, dur)
        s["t_start"], s["t_end"] = t0, t1
        s["qc"] = {"main": "hero"}
        cam_ = s["camera"]

        def W(idx):  # word start, shot-local
            return round(words[idx]["t"][0] - t0, 3)

        if k == "b01":  # "Girls!" - arms wide, fast push-in
            s["props"] = arena_props()
            s["actors"] = [actor("hero", H, [hx, 0, 0], hrot, poses=[{"t": 0, "pose": "arms_wide"}, {"t": dur - 0.12, "pose": "point", "blend": 0.12}],
                                 faces=[{"t": 0, "face": "fired_up"}], talk=tk, look=[{"t": 0, "yaw": S * 8, "pitch": -4}])]
            cam_["keys"] = [cam("hero.Head", 0, 13.5, yaw=-S * 6, pitch=2, fov=34, off=(0, -0.6, 0)),
                            cam("hero.Head", dur, 9.8, yaw=-S * 4, pitch=2, fov=34, off=(0, -0.5, 0))]
            cam_["shake"] = [{"t": 0.05, "amp": 0.12, "dur": 0.35}]
        elif k == "b02":  # "this is a BATTLE" - tug of war: over the other's shoulder, the hero pulling towards camera-ish
            bt = W(4)
            hp, op = (S * 0.7, -3.0), (-S * 1.2, 2.6)          # hero far (faces the camera side), the other near (back to us)
            dx, dz = hp[0] - op[0], hp[1] - op[1]
            L_ = math.hypot(dx, dz)
            ux, uz = dx / L_, dz / L_                            # unit vector other -> hero
            th = math.degrees(math.atan2(-uz, ux))               # rope (along +X) turned onto the axis
            mid = ((hp[0] + op[0]) / 2, (hp[1] + op[1]) / 2)
            offs = [(0, 0), (bt, 0.45), (bt + 0.12, -0.3), (dur, 0.6)]
            def along(p, d):
                return [round(p[0] + ux * d, 3), round(p[1] + uz * d, 3)]
            s["props"] = arena_props([{"id": "rope", "asset": "bvg/rope", "size": 0.62, "rot": [0, th, 0],
                                       "keys": [{"t": t, "pos": [along(mid, d)[0], 2.75, along(mid, d)[1]], "rot": [0, th, 0]} for t, d in offs]}])
            pull = [{"t": 0, "pose": "tug_pull"}]
            hr = math.degrees(math.atan2(-ux, -uz))
            orr = math.degrees(math.atan2(ux, uz))
            def mv(p, r):
                out = [{"t": t, "pos": [along(p, d)[0], 0, along(p, d)[1]], "rotY": round(r, 1)} for t, d in offs]
                out[-1]["stop"] = True
                return out
            s["actors"] = [actor("hero", H, [hp[0], 0, hp[1]], round(hr, 1), poses=pull, faces=[{"t": 0, "face": "fired_up"}, {"t": bt, "face": "rage"}],
                                 talk=tk, move=mv(hp, hr), look=[{"t": 0, "yaw": 0, "pitch": 2}]),
                           actor("other", O, [op[0], 0, op[1]], round(orr, 1), poses=pull, faces=[{"t": 0, "face": "gritted"}],
                                 move=mv(op, orr), look=[{"t": 0, "yaw": 0, "pitch": 0}])]
            cam_["keys"] = [lit(0, [S * 4.4, 4.4, 10.5], [-S * 0.2, 3.2, -1.2], 44), lit(dur, [S * 3.9, 4.2, 9.2], [-S * 0.2, 3.2, -1.2], 44)]
            cam_["shake"] = [{"t": bt, "amp": 0.2, "dur": 0.4}]
            s["qc"]["ignore"] = ["face_back"]
        elif k == "b03":  # "The boys are saying..." - the other side smirking
            s["props"] = arena_props()
            s["actors"] = [actor("other", O, [-S * 1.4, 0, 0], S * 14, poses=[{"t": 0, "pose": "cross_arms"}],
                                 faces=[{"t": 0, "face": "smirk_cool"}, {"t": 0.35, "face": "chill_smirk"}],
                                 look=[{"t": 0, "yaw": 0, "pitch": 0, "roll": 0}, {"t": 0.4, "yaw": S * 10, "pitch": -6, "roll": -S * 8}])]
            cam_["keys"] = [cam("other.Head", 0, 7.6, yaw=S * 8, pitch=3, fov=30, off=(0, -0.2, 0)),
                            cam("other.Head", dur, 6.6, yaw=S * 12, pitch=3, fov=30, off=(0, -0.15, 0))]
            s["qc"]["main"] = "other"
        elif k == "b04":  # "girls are..." - the hero shocked
            s["props"] = arena_props()
            s["actors"] = [actor("hero", H, [hx, 0, 0], hrot, poses=[{"t": 0, "pose": "recoil"}],
                                 faces=[{"t": 0, "face": "huge_shock", "lift": 1.0}], talk=tk, look=[{"t": 0, "yaw": 0, "pitch": -6}])]
            cam_["keys"] = [cam("hero.Head", 0, 8.0, yaw=-S * 10, pitch=4, fov=30, off=(0, -0.2, 0)),
                            cam("hero.Head", 0.18, 6.4, yaw=-S * 10, pitch=4, fov=30, off=(0, -0.1, 0), ease="outCubic"),
                            cam("hero.Head", dur, 6.0, yaw=-S * 10, pitch=4, fov=30, off=(0, -0.1, 0))]
            cam_["interp"] = "segment"
            cam_["shake"] = [{"t": 0.02, "amp": 0.1, "dur": 0.3}]
        elif k == "b05":  # "BAD at Roblox" - angry
            s["props"] = arena_props()
            s["actors"] = [actor("hero", H, [hx, 0, 0], hrot, poses=[{"t": 0, "pose": "shout_fists"}, {"t": W(13), "pose": "hands_hips"}],
                                 faces=[{"t": 0, "face": "rage"}], talk=tk, look=[{"t": 0, "yaw": 0, "pitch": 2}])]
            cam_["keys"] = [cam("hero.Head", 0, 10.5, yaw=S * 6, pitch=6, fov=32, off=(0, -0.9, 0)),
                            cam("hero.Head", dur, 8.6, yaw=S * 4, pitch=6, fov=32, off=(0, -0.8, 0))]
            cam_["shake"] = [{"t": 0.0, "amp": 0.16, "dur": 0.45}]
        elif k == "b06":  # "Let's PROVE them wrong" - angry push-in + shake
            pr = W(15)
            s["props"] = arena_props()
            mn = W(18)  # "I mean..." - the side-eye smirk before the jab
            s["actors"] = [actor("hero", H, [hx, 0, 0], hrot, poses=[{"t": 0, "pose": "hands_hips"}, {"t": pr - 0.05, "pose": "point", "blend": 0.12},
                                                                    {"t": mn, "pose": "shrug", "blend": 0.15}],
                                 faces=[{"t": 0, "face": "rage", "lift": -0.6}, {"t": mn, "face": "smirk_cool"}], talk=tk,
                                 look=[{"t": 0, "yaw": 0, "pitch": 4}, {"t": mn, "yaw": -S * 14, "pitch": -2, "roll": S * 6}])]
            cam_["keys"] = [cam("hero.Head", 0, 6.4, yaw=-S * 4, pitch=5, fov=30, off=(0, -0.1, 0)),
                            cam("hero.Head", pr, 5.6, yaw=-S * 4, pitch=5, fov=30, off=(0, -0.05, 0)),
                            cam("hero.Head", pr + 0.16, 4.5, yaw=-S * 3, pitch=4, fov=30, off=(0, 0.05, 0), ease="outCubic"),
                            cam("hero.Head", dur, 4.3, yaw=-S * 3, pitch=4, fov=30, off=(0, 0.05, 0))]
            cam_["interp"] = "segment"
            cam_["shake"] = [{"t": pr, "amp": 0.2, "dur": 0.5}]
        elif k == "b07_unused":  # "I mean..." - side-eye smirk
            s["props"] = arena_props()
            s["actors"] = [actor("hero", H, [hx, 0, 0], hrot, poses=[{"t": 0, "pose": "shrug"}],
                                 faces=[{"t": 0, "face": "smirk_cool"}], talk=tk, look=[{"t": 0, "yaw": -S * 14, "pitch": -4, "roll": S * 6}])]
            cam_["keys"] = [cam("hero.Head", 0, 7.0, yaw=S * 14, pitch=3, fov=30, off=(0, -0.3, 0)),
                            cam("hero.Head", dur, 6.4, yaw=S * 16, pitch=3, fov=30, off=(0, -0.3, 0))]
        elif k in ("b08", "b09") and vname == "girls":
            if k == "b08":  # "they RAGE QUIT every time" - he flips his gamer desk
                fl = 0.3
                s["props"] = arena_props([{"id": "gdesk", "asset": "bvg/gamer_desk",
                                           "keys": [{"t": 0, "pos": [-6, 0, -2.4], "rot": [0, 0, 0]}, {"t": fl, "pos": [-6, 0, -2.4], "rot": [0, 0, 0]},
                                                    {"t": fl + 0.3, "pos": [-6.6, 2.6, 0.2], "rot": [100, 20, -25], "ease": "outCubic"},
                                                    {"t": dur, "pos": [-7.2, 0.6, 2.4], "rot": [175, 35, -40]}]}])
                s["actors"] = [actor("other", O, [-5.2, 0, -4.2], 0, poses=[{"t": 0, "pose": "reach_down"}, {"t": fl, "pose": "cheer", "blend": 0.12}],
                                     faces=[{"t": 0, "face": "rage"}, {"t": fl, "face": "shouting"}], look=[{"t": 0, "yaw": 0, "pitch": 10}, {"t": fl, "yaw": 0, "pitch": -8}])]
                cam_["keys"] = [lit(0, [-3.4, 5.0, 10.5], [-6, 3.4, -3.4], 42), lit(dur, [-3.6, 4.8, 9.4], [-6, 3.4, -3.4], 44)]
                cam_["shake"] = [{"t": fl, "amp": 0.22, "dur": 0.5}]
                s["qc"] = {"main": "other", "ignore": ["prop_overlap", "body_overlap"]}
            else:  # "they fall off an obby" - he misses the jump and drops into the void
                s.pop("set")
                s["light"] = "sky_day"
                s["lights"] = []
                s["saturation"] = 0.2
                s["props"] = [{"id": "obby", "asset": "bvg/obby", "pos": [0, 0, 0]}]
                j0, j1 = 0.12, 0.5
                s["actors"] = [actor("other", O, [-2.5, 1.2, 0], 70,
                                     move=[{"t": 0, "pos": [-2.9, 1.2, 0]}, {"t": j0, "pos": [-2.2, 1.2, 0]}, {"t": j0 + 0.2, "pos": [-0.6, 3.3, 0]},
                                           {"t": j1, "pos": [0.3, 1.0, 0.5]}, {"t": dur, "pos": [0.5, -11, 1.4], "ease": "inQuad"}],
                                     poses=[{"t": 0, "pose": "run"}, {"t": j0, "pose": "jump", "blend": 0.1}, {"t": j1, "pose": "fall", "blend": 0.1}],
                                     faces=[{"t": 0, "face": "fired_up"}, {"t": j1 - 0.08, "face": "huge_shock", "lift": 1}],
                                     look=[{"t": 0, "yaw": 0, "pitch": 0}, {"t": j1, "yaw": -20, "pitch": 20}])]
                s["actors"][0]["polish"] = {"roblox": False}
                cam_["keys"] = [lit(0, [-2.0, 5.6, 15.5], [-2.0, 3.8, 0], 40), lit(j0 + 0.2, [-0.6, 6.4, 15.0], [-0.5, 4.6, 0], 40),
                                lit(j1, [0.2, 4.6, 14.5], [0.3, 2.6, 0], 40), lit(dur, [0.6, -0.5, 14.5], [0.7, -3.5, 0], 44)]
                cam_["shake"] = [{"t": j1, "amp": 0.08, "dur": 0.3}]
                cam_["bokeh"] = 1
                s["qc"] = {"main": "other", "ignore": ["feet_floor", "feet_sink", "sky_share"]}
        elif k in ("b08", "b09"):  # boys: "they SCREAM in every single horror game"
            s.pop("set")
            s["light"] = "night_room"
            s["saturation"] = 0.1
            lamp = {"pos": [0, 7.6, -4], "color": "#ffcf7a", "intensity": 30, "dist": 22,
                    "keys": [{"t": 0, "v": 1}, {"t": 0.08, "v": 0.3}, {"t": 0.14, "v": 1}, {"t": 0.4, "v": 0.5}, {"t": 0.46, "v": 1}]}
            s["lights"] = [lamp, {"pos": [0, 6, 6], "color": "#8fa6ff", "intensity": 14, "dist": 26}]
            if k == "b08":
                drop = W(21) + 0.04   # the monster drops on "scream"
                s["props"] = [{"id": "hall", "asset": "bvg/hallway", "pos": [0, 0, 0]},
                              {"id": "monster", "asset": "bvg/monster", "keys": [{"t": 0, "pos": [2.1, 12.5, -7.4], "rot": [0, -25, 0]},
                                                                                {"t": drop, "pos": [2.1, 12.5, -7.4]},
                                                                                {"t": drop + 0.13, "pos": [2.1, 0.0, -7.4], "rot": [0, -25, 0], "ease": "inQuad"},
                                                                                {"t": dur, "pos": [2.0, 0.15, -7.2], "rot": [0, -32, 6]}]}]
                s["actors"] = [actor("other", O, [-0.5, 0, -7.5], 0,
                                     move=[{"t": 0, "pos": [-0.5, 0, -7.8]}, {"t": drop, "pos": [-0.5, 0, -7.2]},
                                           {"t": drop + 0.12, "pos": [-1.2, 1.0, -6.6]}, {"t": dur, "pos": [-1.4, 0, -6.4], "stop": True}],
                                     poses=[{"t": 0, "pose": "walk"}, {"t": drop, "pose": "recoil", "blend": 0.08}],
                                     faces=[{"t": 0, "face": "sweat_nervous"}, {"t": drop + 0.02, "face": "huge_shock", "lift": 1}],
                                     look=[{"t": 0, "yaw": 0, "pitch": 2}, {"t": drop + 0.03, "yaw": -18, "pitch": -4}])]
                cam_["keys"] = [lit(0, [0, 4.4, 3.5], [0, 3.2, -7.5], 40), lit(dur, [0, 4.2, 2.2], [0, 3.2, -7.2], 40)]
                cam_["shake"] = [{"t": drop + 0.13, "amp": 0.22, "dur": 0.45}]
                s["qc"] = {"main": "other", "ignore": ["feet_floor", "prop_overlap"]}
            else:
                s["props"] = [{"id": "hall", "asset": "bvg/hallway", "pos": [0, 0, 0]},
                              {"id": "monster", "asset": "bvg/monster", "pos": [1.7, 0.1, -9.0],
                               "keys": [{"t": 0, "pos": [1.7, 0.1, -9.0], "rot": [0, -20, 4]}, {"t": 0.3, "pos": [1.6, 0.4, -8.8], "rot": [0, -14, -5]},
                                        {"t": 0.6, "pos": [1.7, 0.1, -8.9], "rot": [0, -22, 5]}, {"t": dur, "pos": [1.6, 0.3, -8.8], "rot": [0, -16, -4]}]}]
                s["actors"] = [actor("other", O, [-0.6, 0, -5.4], 14, poses=[{"t": 0, "pose": "arms_wide"}],
                                     faces=[{"t": 0, "face": "huge_shock", "lift": 1}], look=[{"t": 0, "yaw": 0, "pitch": -6}])]
                cam_["keys"] = [cam("other.Head", 0, 8.4, yaw=-10, pitch=4, fov=34, off=(0.5, -1.0, 0)),
                                cam("other.Head", dur, 6.8, yaw=-8, pitch=4, fov=34, off=(0.45, -0.8, 0))]
                cam_["shake"] = [{"t": 0.0, "amp": 0.14, "dur": dur}]
                s["qc"] = {"main": "other"}
        elif k == "b10":  # "I made the same video for the boys" - both screens, hero in front
            s["props"] = arena_props(screens(), sign=False)
            s["actors"] = [actor("hero", H, [S * 0.3, 0, -3.2], -S * 6, poses=[{"t": 0, "pose": "talk_hands"}, {"t": 0.7, "pose": "point_side"}],
                                 faces=[{"t": 0, "face": "happy"}, {"t": 0.7, "face": "smirk_cool"}], talk=tk,
                                 look=[{"t": 0, "yaw": 0, "pitch": -4}])]
            cam_["keys"] = [lit(0, [0, 7.2, 22.0], [0, 6.6, -6], 46), lit(dur, [0, 6.6, 17.5], [0, 6.2, -6], 46)]
        elif k == "b11":  # "Most likes WINS" - the meters fill
            wn = W(cuts["b11"] + 2)
            hi, lo = 9.6, 7.9
            fill = lambda top: [{"t": 0, "pos": [0, 1.0, 0]}, {"t": wn + 0.15, "pos": [0, top, 0], "ease": "outCubic"}, {"t": dur, "pos": [0, top + 0.2, 0]}]
            def fk(x, top):
                return {"pos": [x, 1.0, SIGN_Z + 1.2], "keys": [dict(k_, pos=[x, k_["pos"][1], SIGN_Z + 1.2]) for k_ in fill(top)]}
            fb, fp = (fk(-3.9, lo), fk(3.9, hi)) if S > 0 else (fk(-3.9, hi), fk(3.9, lo))
            s["props"] = arena_props(fills=(fb, fp))
            s["actors"] = [actor("hero", H, [S * 3.6, 0, -3.2], -S * 18, poses=[{"t": 0, "pose": "point_up"}, {"t": wn, "pose": "cheer", "blend": 0.15}],
                                 faces=[{"t": 0, "face": "fired_up"}, {"t": wn, "face": "cheering"}], talk=tk, look=[{"t": 0, "yaw": 0, "pitch": -4}]),
                           actor("other", O, [-S * 3.6, 0, -3.2], S * 18, poses=[{"t": 0, "pose": "cross_arms"}],
                                 faces=[{"t": 0, "face": "skeptical"}], look=[{"t": 0, "yaw": S * 20, "pitch": 0}])]
            cam_["keys"] = [lit(0, [0, 6.4, 14.0], [0, 7.0, -6], 56), lit(dur, [0, 6.8, 11.5], [0, 7.4, -6], 56)]
            cam_["shake"] = [{"t": wn, "amp": 0.14, "dur": 0.4}]
        elif k == "b12":  # "and the losers' video gets..." - the other side's screen
            sx = SCREEN[ow][0]
            s["props"] = arena_props(screens(), sign=False)
            s["actors"] = [actor("hero", H, [sx + S * 4.0, 0, -6.0], -S * 30, poses=[{"t": 0, "pose": "point_side"}],
                                 faces=[{"t": 0, "face": "evil_grin"}], talk=tk, look=[{"t": 0, "yaw": -S * 10, "pitch": -2}])]
            cam_["keys"] = [lit(0, [sx + S * 1.8, 6.4, 9.0], [sx + S * 1.6, 6.4, -8], 48), lit(dur, [sx + S * 1.4, 6.6, 6.5], [sx + S * 1.2, 6.8, -8], 48)]
        elif k == "b13":  # "DELETED" - the screen shatters into flying pieces
            global HIDE_AT
            HIDE_AT = W(cuts["b13"] + 1)
            sx, sy, sz = SCREEN[ow]
            s["props"] = arena_props(screens(hide=ow), sign=False)
            n = 0
            for gy in range(6):
                for gx in range(4):
                    x0 = sx + (gx - 1.5) * 1.5 + rng.uniform(-0.2, 0.2)
                    y0 = sy + 5.7 + (gy - 2.5) * 1.75 + rng.uniform(-0.2, 0.2)
                    z0 = sz - 0.2
                    vx, vy, vz = (x0 - sx) * rng.uniform(1.6, 3.2) + rng.uniform(-1, 1), rng.uniform(1.0, 5.0), rng.uniform(5.0, 13.0)
                    if (x0 - sx) * S > 0:  # the hero's side: fly up and out over her, not through her
                        vx, vy = vx * 0.25, vy + 4.0
                    T = dur - HIDE_AT
                    pts = []
                    for q in range(4):
                        u = q / 3 * T
                        pts.append({"t": round(HIDE_AT + u, 3), "pos": [round(x0 + vx * u, 3), round(y0 + vy * u - 6.0 * u * u, 3), round(z0 + vz * u, 3)],
                                    "rot": [round(rng.uniform(200, 700) * u, 1), round(rng.uniform(-500, 500) * u, 1), round(rng.uniform(-400, 400) * u, 1)]})
                    hidden = {"t": 0, "pos": [x0, -60, z0], "rot": [0, 0, 0]}
                    pre = {"t": round(HIDE_AT - 0.001, 3), "pos": [x0, -60, z0], "rot": [0, 0, 0]}
                    s["props"].append({"id": f"shard{n}", "asset": f"bvg/shard_{'p' if ow == 'g' else 'b'}", "size": round(rng.uniform(1.0, 1.7), 2),
                                       "keys": [hidden, pre] + pts})
                    n += 1
            s["bursts"] = [{"t": HIDE_AT, "pos": [sx, sy + 5.7, sz + 0.5], "color": other_col, "n": 60, "size": 0.7, "spread": 6, "life": 0.6},
                           {"t": HIDE_AT, "pos": [sx, sy + 5.7, sz + 0.5], "color": "#ffffff", "n": 30, "size": 0.5, "spread": 4, "life": 0.5}]
            s["actors"] = [actor("hero", H, [sx + S * 4.0, 0, -6.0], -S * 30, poses=[{"t": 0, "pose": "point_side"}, {"t": 0.1, "pose": "cheer", "blend": 0.1}],
                                 faces=[{"t": 0, "face": "evil_grin"}, {"t": 0.12, "face": "squint_laugh"}], talk=tk,
                                 look=[{"t": 0, "yaw": -S * 10, "pitch": -2}])]
            cam_["keys"] = [lit(0, [sx + S * 1.6, 6.6, 7.6], [sx + S * 1.2, 6.8, -8], 50), lit(dur, [sx + S * 1.8, 6.4, 9.8], [sx + S * 1.4, 6.6, -8], 52)]
            cam_["shake"] = [{"t": HIDE_AT, "amp": 0.3, "dur": 0.45}]
            s["qc"]["ignore"] = ["actor_in_geometry"]  # shards fly past her on purpose
        elif k == "b14":  # "Hit like, subscribe" - big buttons
            lk, sb = W(cuts["b14"] + 1), W(cuts["b14"] + 2)
            dz, dy = 1.4, 2.89
            def press(t):
                return [{"t": 0, "pos": [0, dy, dz]}, {"t": t - 0.04, "pos": [0, dy, dz]}, {"t": t + 0.03, "pos": [0, dy - 0.22, dz]},
                        {"t": t + 0.22, "pos": [0, dy - 0.22, dz]}, {"t": t + 0.34, "pos": [0, dy, dz]}, {"t": 9, "pos": [0, dy, dz]}]
            def at(x, kk):
                return [dict(q, pos=[x, q["pos"][1], q["pos"][2]]) for q in kk]
            s["props"] = arena_props([{"id": "desk", "asset": "bvg/btn_desk", "pos": [0, 0, dz], "size": 0.7},
                                      {"id": "like", "asset": "bvg/btn_like", "size": 0.7, "pos": [-1.54, dy, dz], "keys": at(-1.54, press(lk))},
                                      {"id": "sub", "asset": "bvg/btn_sub", "size": 0.7, "pos": [1.54, dy, dz], "keys": at(1.54, press(sb))}])
            s["actors"] = [actor("hero", H, [0, 0, -0.35], 0,
                                 poses=[{"t": 0, "pose": "stand"}, {"t": lk, "pose": "slam_r", "blend": 0.1}, {"t": sb, "pose": "slam_l", "blend": 0.1},
                                        {"t": sb + 0.35, "pose": "cheer", "blend": 0.15}],
                                 faces=[{"t": 0, "face": "fired_up"}, {"t": sb + 0.3, "face": "cheering"}], talk=tk, look=[{"t": 0, "yaw": 0, "pitch": 6}])]
            cam_["keys"] = [lit(0, [0, 8.6, 16.5], [0, 3.2, 0], 44), lit(lk, [0, 8.2, 15.4], [0, 3.2, 0], 44),
                            lit(sb, [0, 8.0, 14.6], [0, 3.2, 0], 44), lit(dur, [0, 7.8, 14.0], [0, 3.2, 0], 44)]
            cam_["shake"] = [{"t": lk + 0.03, "amp": 0.12, "dur": 0.25}, {"t": sb + 0.03, "amp": 0.14, "dur": 0.3}]
            s["qc"]["ignore"] = ["prop_overlap", "body_prop"]
        elif k in ("b15", "b16"):  # comment + "Let's GO!" - the crowd of our characters cheering, hero centre
            go = k == "b16"
            s["props"] = arena_props()
            spots = [(-6.9, -0.6), (-2.4, -3.4), (2.4, -3.4), (-4.6, -5.5), (0.0, -6.0), (6.9, -0.6), (4.6, -5.5)]
            crowd = []
            other_spot = (-S * 2.9, -1.2)
            for j, (cid, (x, z)) in enumerate(zip(CROWD, spots)):
                pz = (["cheer", "fist_up", "fists_pump", "cheer", "fists_pump", "cheer", "cheer_one"] if go else
                      ["clap", "happy_bounce", "cheer_one", "clap", "happy_bounce", "clap", "clap"])[j]
                crowd.append(actor(f"c_{cid}", cid, [x, 0, z], round(-x * 3), poses=[{"t": 0, "pose": pz}],
                                   faces=[{"t": 0, "face": ["cheering", "happy", "squint_laugh", "starry"][j % 4]}], phase=round(rng.random(), 2), idle=1.0,
                                   blink=True))
            crowd.append(actor("other", O, [other_spot[0], 0, other_spot[1]], S * 14, poses=[{"t": 0, "pose": "fist_up" if go else "clap"}],
                               faces=[{"t": 0, "face": "cheering" if go else "happy"}], phase=0.3))
            hero = actor("hero", H, [S * 0.4, 0, 0.2], 0,
                         poses=[{"t": 0, "pose": "point" if not go else "fist_up"}] + ([{"t": 0.55, "pose": "fists_pump", "blend": 0.12}] if go else
                                                                                      [{"t": 0.5, "pose": "cheer_one", "blend": 0.15}]),
                         faces=[{"t": 0, "face": "cheering" if go else "fired_up"}], talk=tk, look=[{"t": 0, "yaw": 0, "pitch": -6}])
            s["actors"] = [hero] + crowd
            if go:
                cam_["keys"] = [cam("hero.Head", 0, 15.0, yaw=0, pitch=6, fov=40, off=(-S * 0.4, -1.4, 0)),
                                cam("hero.Head", 0.25, 11.0, yaw=0, pitch=6, fov=40, off=(-S * 0.4, -1.2, 0), ease="outCubic"),
                                cam("hero.Head", dur, 10.0, yaw=0, pitch=6, fov=40, off=(-S * 0.4, -1.1, 0))]
                cam_["interp"] = "segment"
                cam_["shake"] = [{"t": 0.05, "amp": 0.25, "dur": 0.6}]
                cols = ["#ff4fae", "#3f86ff", "#ffd23a", "#ffffff"]
                s["bursts"] = [{"t": 0.08 + 0.12 * q, "pos": [(-1) ** q * (2 + q), 7 + q * 0.6, -2], "color": cols[q % 4], "n": 50, "size": 0.45,
                                "spread": 7, "life": 1.2} for q in range(5)]
            else:
                cam_["keys"] = [cam("hero.Head", 0, 17.0, yaw=S * 6, pitch=8, fov=40, off=(-S * 0.4, -1.8, 0)),
                                cam("hero.Head", dur, 15.0, yaw=S * 3, pitch=8, fov=40, off=(-S * 0.4, -1.7, 0))]
            s["qc"]["ignore"] = ["body_overlap"]
        else:
            raise SystemExit(f"no beat {k}")
        if not cam_.get("focus"):
            m = s["qc"]["main"]
            cam_["focus"] = f"{m}.Head"
        out.append(s)
    return out, end


# ------------------------------------------------------------------ screen pictures
def pics():
    """Render each hero's 'video' picture (render.js, Three.js) and put a real-font label on it -> scratchpad bvg/pic."""
    from PIL import Image, ImageDraw, ImageFont
    od = os.path.join(SCR, "pic")
    os.makedirs(od, exist_ok=True)
    for w, who, S, face, pose, col, label in (("g", "mia", 1, "sparkle_eyes", "hands_hips", (255, 79, 174), "GIRLS"),
                                              ("b", "kai", -1, "smirk_cool", "cross_arms", (63, 134, 255), "BOYS")):
        sh = shot_base(f"pic_{w}", 0.1)
        sh["size"] = [608, 1080]
        sh["props"] = []
        sh["actors"] = [actor("hero", who, [S * 1.4, 0, 0], -S * 14, poses=[{"t": 0, "pose": pose}], faces=[{"t": 0, "face": face}], blink=False)]
        sh["camera"] = {"keys": [cam("hero.Head", 0, 8.0, yaw=-S * 10, pitch=4, fov=34, off=(0, -0.9, 0))], "handheld": 0, "bokeh": 0}
        sp = os.path.join(od, f"pic_{w}.json")
        json.dump(sh, open(sp, "w"))
        subprocess.run(["node", os.path.join(ROOT, "render.js"), sp, "--out", sp.replace(".json", ".mp4"), "--frames", "0-0", "--stills", "0"], check=True,
                       env=dict(os.environ, RENDER_NODE_MODULES=os.path.join(ROOT, "node_modules")))
        im = Image.open(sp.replace(".json", "_f000.png")).convert("RGB")
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 120)
        tw = d.textlength(label, font=f)
        d.rounded_rectangle([(608 - tw) / 2 - 30, 860, (608 + tw) / 2 + 30, 1010], 30, fill=col)
        d.text(((608 - tw) / 2, 868), label, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(30, 20, 50))
        im.save(os.path.join(od, f"screen_{w}.png"))
        print("picture", os.path.join(od, f"screen_{w}.png"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pics", action="store_true")
    a = ap.parse_args()
    if a.pics:
        pics()
        return
    for vname, V in VERSIONS.items():
        words = load_words(V["stt"])
        total = audio_len(V["vo"])
        shots, end = build(vname, V, words, total)
        od = os.path.join(ROOT, "shots", f"bvg_{vname}")
        os.makedirs(od, exist_ok=True)
        for f in os.listdir(od):
            if f.endswith(".json"):
                os.remove(os.path.join(od, f))
        edit = {"name": f"bvg_{vname}", "fps": FPS, "size": [1080, 1920], "voice": V["vo"], "end": end, "hero": V["hero"], "side": V["S"],
                "cuts": {k: words[i]["text"] for k, i in V["cuts"].items()}, "shots": []}
        for s in shots:
            json.dump(s, open(os.path.join(od, s["name"] + ".json"), "w"), indent=1)
            edit["shots"].append({"file": s["name"] + ".mp4", "t0": s["t_start"], "t1": s["t_end"], "frames": int(round(s["duration"] * FPS))})
        json.dump(edit, open(os.path.join(ROOT, "shots", f"edit_bvg_{vname}.json"), "w"), indent=1)
        json.dump(words, open(os.path.join(HERE, f"words_{vname}.json"), "w"), indent=1)
        print(vname, len(shots), "shots,", sum(x["frames"] for x in edit["shots"]), "frames,", f"{end:.2f} s")
        for e in edit["shots"]:
            print(f"   {e['file']:22s} {e['t0']:6.2f}-{e['t1']:6.2f} {e['frames']:3d} f")


if __name__ == "__main__":
    main()
