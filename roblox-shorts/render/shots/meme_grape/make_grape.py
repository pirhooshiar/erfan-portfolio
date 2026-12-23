#!/usr/bin/env python3
"""Meme dub "grape": writes shots/meme_grape/j*.json (+ edit_grape.json and words_grape.json) from one global timeline.

    python3 shots/meme_grape/make_grape.py [--stt stt.json]

The dub keeps the original audio of a viral school-pledge interview (an animated version was the owner's reference)
and acts it out with our own Roblox cast (cast/meme grape_*): a DEADPAN teacher in a black hijab holds a green mic out
from the left of frame to one kid at a time in front of a woven reed wall. Her flat "Great" sounds like "GRAPE" (the
joke: the assembler puts a big "GRAAAPE" on each one). Only her last "Great" breaks into a big laugh.

Audio (source seconds -> edit seconds), see AUDIO: the cold room noise before the first word is trimmed, the
"and destroy India" line (src 14.74-17.24) is CUT (kid-safe channel), and the dropout before kid 3 (src 20.42-20.62)
is closed up. Speaker of every word = SPEAKERS (checked by ear-free means: the reference animation's mouths, pitch and
MFCC timbre distance; "Pilot." at src 5.1 is kid 1, "Inshallah" is the teacher).
Everything that moves is written ONCE on the edit timeline; each shot is a slice [t0, t1) of it.
"""
import argparse
import copy
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
W = json.load(open(os.path.join(ROOT, "cast", "meme", "meme_wear.json")))
FPS = 30

# (src t0, src t1, edit t0)
AUDIO = [(0.70, 14.74, 0.00), (17.24, 20.42, 14.04), (20.62, 36.62, 17.22)]
END = 33.22

# who speaks, by SOURCE time (word start)
SPEAKERS = [(0.0, 5.0, "shades"), (5.0, 5.8, "shades"),      # "Pilot." (5.10) is the kid again: his mouth, his timbre
            (5.8, 7.9, "teacher"), (7.9, 14.8, "army"), (17.2, 20.6, "teacher"), (20.6, 27.0, "white"),
            (27.0, 27.7, "teacher"), (27.7, 34.4, "glasses"), (34.4, 99, "teacher")]

KIDS = ["shades", "army", "white", "glasses"]
ASSET = {"teacher": "grape_teacher", "shades": "grape_shades", "army": "grape_army", "white": "grape_white", "glasses": "grape_glasses"}
SPOT = [0.0, 0, -30.0]       # the kid's mark
TEACH = [-2.55, 0, -30.05]   # the teacher, side-on to the kid (faces +X)


def src_to_edit(t):
    for a, b, e in AUDIO:
        if a - 1e-6 <= t <= b + 1e-6:
            return round(e + t - a, 3)
    return None


def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1 and not w.endswith("le"):
        n -= 1
    return max(1, n)


def load_words(stt):
    d = json.load(open(stt))
    out = []
    for x in d.get("words", d):
        if x.get("type", "word") != "word" or x["text"].startswith("["):
            continue
        seg = next(((sa, sb, e) for sa, sb, e in AUDIO if sa - 1e-6 <= x["start"] <= sb), None)
        if seg is None:
            continue  # cut words
        a, b = round(seg[2] + x["start"] - seg[0], 3), round(seg[2] + min(x["end"], seg[1]) - seg[0], 3)  # a held word clipped by the cut
        who = next(s for t0, t1, s in SPEAKERS if t0 <= x["start"] < t1)
        out.append({"text": x["text"], "src": [x["start"], x["end"]], "t": [a, max(b, a + 0.12)], "who": who, "syl": syllables(x["text"])})
    return out


# ---- the laugh at the end (no word in Scribe): src 35.84-36.25 -> edit
LAUGH = (32.44, 32.86)

# ---- global tracks on the EDIT timeline: (t, value)
POSES = {
    "teacher": [(0, "mic_out"), (4.98, "mic_self"), (7.15, "mic_out"), (14.06, "mic_self"), (17.3, "mic_out"), (23.5, "mic_self"),
                (24.42, "mic_out"), (31.05, "mic_self")],
    "shades": [(0, "stand"), (1.55, "hands_hips"), (4.35, "fist_up")],
    "army": [(0, "stand"), (11.3, "fist_heart"), (13.4, "fist_up")],
    "white": [(0, "shout_fists"), (19.6, "point"), (21.4, "shout_fists"), (22.6, "fist_heart")],
    "glasses": [(0, "stand"), (27.6, "shrug"), (29.1, "talk_hands"), (30.2, "stand")],
}
FACES = {  # teacher: ONE bored face (half-lidded, flat mouth, auto blinks); the laugh only at the very end
    "teacher": [(0, "deadpan"), (5.6, "deadpan_side"), (6.3, "deadpan"), (15.6, "deadpan_side"), (16.3, "deadpan"),
                (31.5, "deadpan_side"), (32.1, "deadpan"), (32.42, "laugh_glow")],
    "shades": [(0, "gritted"), (0.2, "angry"), (3.4, "gritted"), (4.38, "shouting"), (4.95, "gritted")],
    "army": [(0, "happy"), (7.4, "determined"), (10.4, "determined_grin"), (11.2, "fired_up"), (12.3, "sparkle_eyes"), (13.0, "teary")],
    "white": [(0, "angry"), (17.5, "yell_angry"), (23.4, "rage")],
    "glasses": [(0, "happy"), (24.45, "grin"), (27.3, "nervous_sweat"), (28.95, "sweat_nervous"), (30.2, "grin"), (30.8, "squint_laugh")],
}
LOOKS = {  # head yaw (+ = to the actor's left), pitch (+ = down)
    "teacher": [(0, 0, 4), (5.0, 0, 0), (7.15, 0, 4), (14.06, 0, 0), (17.3, 0, 4), (23.5, 0, 0), (24.42, 0, 4), (31.05, 0, 0), (32.42, 0, -10)],
    "shades": [(0, -14, -2), (4.35, -6, -8)],
    "army": [(0, -12, 0), (11.2, -4, -10), (13.0, -2, -14)],
    "white": [(0, -10, -4), (20.5, -4, -8)],
    "glasses": [(0, -12, 0), (27.4, 6, 8), (28.9, -4, -4), (30.2, -12, 0)],
}


def keys_at(track, t0, t1, fmt):
    out, last = [], None
    for k in track:
        if k[0] <= t0 + 1e-6:
            last = k
        elif k[0] < t1:
            out.append(k)
    seq = ([last] if last else []) + out
    return [fmt(round(max(0.0, k[0] - t0), 3), k) for k in seq]


def show_at(iv, t0, t1):
    w = [[round(max(a, t0) - t0, 3), round(min(b, t1) - t0, 3)] for a, b in iv if b > t0 and a < t1]
    return w or [[-2, -1]]


def talk_at(words, who, t0, t1):
    r = []
    for w in words:
        if w["who"] != who:
            continue
        a, b = w["t"]
        if b > t0 and a < t1:
            r.append([round(max(a, t0) - t0, 3), round(min(b, t1) - t0, 3), w["syl"]])
    if who == "teacher" and LAUGH[1] > t0 and LAUGH[0] < t1:  # the laugh: open-mouth flaps
        r.append([round(max(LAUGH[0], t0) - t0, 3), round(min(LAUGH[1], t1) - t0, 3)])
    return r


def pose_at(track, t):
    return [p for tt, p in track if tt <= t + 1e-6][-1]


def mic_windows():
    """Mic held out to the kid (mic_out) vs held at her own chin (mic_self), from the pose track."""
    out, slf = [], []
    tr = POSES["teacher"] + [(99, None)]
    for (a, p), (b, _) in zip(tr, tr[1:]):
        (out if p == "mic_out" else slf).append((a, b))
    return out, slf


def actor(who, words, t0, t1, kid=None):
    a = {"id": who, "asset": W[ASSET[who]]["asset"], "wear": copy.deepcopy(W[ASSET[who]]["wear"]), "blink": True, "idle": 0.8}
    if who == "teacher":
        a["pos"], a["rotY"] = list(TEACH), 90
        a["idle"] = 0.45  # calm: barely sways
        if pose_at(POSES["teacher"], t0) == "mic_self":
            a["rotY"] = 64  # her close-ups: turned three-quarters to camera, mic at her own chin
        mo, ms = mic_windows()
        a["props"] = [{"asset": "meme/green_mic", "on": "RightArm", "offset": [0, -1.55, 0.5], "rot": [180, 0, 0], "show": show_at(mo, t0, t1)},
                      {"asset": "meme/green_mic", "on": "RightArm", "offset": [0, -1.15, -0.35], "rot": [90, 0, 0], "show": show_at(ms, t0, t1)}]
    else:
        a["pos"], a["rotY"] = list(SPOT), -12
    a["poses"] = keys_at(POSES[who], t0, t1, lambda t, k: {"t": t, "pose": k[1], "blend": 0.25})
    a["faces"] = keys_at(FACES[who], t0, t1, lambda t, k: {"t": t, "face": k[1]})
    a["look"] = keys_at(LOOKS[who], t0, t1, lambda t, k: {"t": t, "yaw": k[1], "pitch": k[2]})
    tk = talk_at(words, who, t0, t1)
    if tk:
        a["talk"] = tk
    return a


SET_PROPS = [
    {"id": "wall", "asset": "meme/woven_wall", "pos": [0, 0, -33.4]},
    {"id": "plantL", "asset": "meme/leafy_plant", "pos": [-5.4, 0, -32.6], "rot": [0, 20, 0]},
    {"id": "plantR", "asset": "meme/leafy_plant", "pos": [3.4, 0, -32.3], "rot": [0, 160, 0], "size": 0.9},
    {"id": "plantL2", "asset": "meme/leafy_plant", "pos": [-9.4, 0, -32.5], "size": 1.1},
    {"id": "plantR2", "asset": "meme/leafy_plant", "pos": [7.4, 0, -32.4], "rot": [0, 70, 0]},
    {"id": "flagL", "asset": "meme/flag_pole", "pos": [-7.2, 0, -32.7], "size": 0.8, "swing": {"axis": "y", "amp": 2.5, "hz": 0.35}},
    {"id": "flagR", "asset": "meme/flag_pole", "pos": [5.8, 0, -32.6], "rot": [0, 180, 0], "size": 0.8, "swing": {"axis": "y", "amp": 2.5, "hz": 0.3}},
]


def kid_mid(kid, t, d=8.6, yaw=-6, pitch=5, fov=30, dx=-0.2, dy=-0.7):
    """Medium of the kid: head in the upper third, the teacher's arm + green mic coming in from the left of frame."""
    return {"t": t, "look": f"{kid}.Head", "off": [dx, dy, 0], "orbit": [yaw, pitch, d], "fov": fov}


def kid_cu(kid, t, d=5.2, yaw=-6, pitch=7, fov=30, dx=-0.3, dy=-0.25, **kw):
    k = {"t": t, "look": f"{kid}.Head", "off": [dx, dy, 0], "orbit": [yaw, pitch, d], "fov": fov}
    k.update(kw)
    return k


def t_cu(t, d=6.2, yaw=58, pitch=2, fov=30, dy=-0.05, **kw):
    """Teacher's deadpan close-up (she is turned to rotY 64 in her shots): the whole hijab, face, mic at her chin.
    look teacher.Head is the NECK joint: at d >= 5 the hijab crown stays in frame and her face rides above the captions."""
    k = {"t": t, "look": "teacher.Head", "off": [0, dy, 0], "orbit": [yaw, pitch, d], "fov": fov}
    k.update(kw)
    return k


# (name, t0, t1, kid on the mark, camera keys in shot time, extra)
SHOTS = [
    ("j01_pledge", 0.00, 2.30, "shades", [kid_mid("shades", 0, d=9.2), kid_mid("shades", 2.3, d=8.4)], {}),
    ("j02_help", 2.30, 4.38, "shades", [kid_cu("shades", 0, d=6.4), kid_cu("shades", 2.08, d=5.7)], {}),
    ("j03_pilot", 4.38, 4.98, "shades", [kid_cu("shades", 0, d=4.6, dy=-0.2), kid_cu("shades", 0.6, d=4.1, dy=-0.2)],
     {"shake": [{"t": 0.02, "amp": 0.1, "dur": 0.45}]}),
    ("j04_yeah", 4.98, 7.15, "shades", [t_cu(0, d=6.6), t_cu(2.17, d=5.9)], {}),
    ("j05_army", 7.15, 10.40, "army", [kid_mid("army", 0, d=9.2), kid_mid("army", 3.25, d=8.2)], {}),
    ("j06_save", 10.40, 14.06, "army", [kid_cu("army", 0, d=6.4), kid_cu("army", 2.4, d=5.2), kid_cu("army", 3.66, d=4.5)], {}),
    ("j07_strong", 14.06, 16.30, "army", [t_cu(0, d=6.8), t_cu(2.24, d=6.1)], {}),
    ("j08_great2", 16.30, 17.30, "army", [t_cu(0, d=5.4), t_cu(1.0, d=5.0)], {}),
    ("j09_open", 17.30, 20.30, "white", [kid_mid("white", 0, d=9.0), kid_mid("white", 3.0, d=8.0)], {"shake": [{"t": 0.3, "amp": 0.05, "dur": 0.4}]}),
    ("j10_proud", 20.30, 23.50, "white", [kid_cu("white", 0, d=6.2), kid_cu("white", 3.2, d=5.0)],
     {"shake": [{"t": 2.4, "amp": 0.07, "dur": 0.5}]}),
    ("j11_great3", 23.50, 24.42, "white", [t_cu(0, d=5.6), t_cu(0.92, d=5.2)], {}),
    ("j12_homes", 24.42, 27.30, "glasses", [kid_mid("glasses", 0, d=9.0), kid_mid("glasses", 2.88, d=8.2)], {}),
    ("j13_uh", 27.30, 28.98, "glasses", [kid_cu("glasses", 0, d=6.2), kid_cu("glasses", 1.68, d=5.6)], {}),
    # "by, by": quick comedic zooms on each stammer (src 32.54 / 33.24 -> 29.14 / 29.84)
    ("j14_byby", 28.98, 30.30, "glasses", [kid_cu("glasses", 0, d=5.6), kid_cu("glasses", 0.12, d=5.6),
                                          kid_cu("glasses", 0.24, d=4.0, ease="outCubic"), kid_cu("glasses", 0.8, d=3.9),
                                          kid_cu("glasses", 0.9, d=2.9, dy=-0.15, ease="outCubic"), kid_cu("glasses", 1.32, d=2.85, dy=-0.15)],
     {"interp": "segment", "shake": [{"t": 0.18, "amp": 0.06, "dur": 0.3}, {"t": 0.88, "amp": 0.07, "dur": 0.3}]}),
    ("j15_giving", 30.30, 31.05, "glasses", [kid_cu("glasses", 0, d=5.4), kid_cu("glasses", 0.75, d=5.0)], {}),
    ("j16_inshallah", 31.05, 32.16, "glasses", [t_cu(0, d=6.4), t_cu(1.11, d=5.7)], {}),
    # the break: red-tinted punch-in on her laugh (tint + zoom pulse are added in the assembler)
    ("j17_laugh", 32.16, END, "glasses", [t_cu(0, d=5.6), t_cu(0.22, d=4.4, dy=0.1, ease="outCubic"), t_cu(1.06, d=4.2, dy=0.1)],
     {"interp": "segment", "shake": [{"t": 0.2, "amp": 0.12, "dur": 0.9}]}),
]


def frames(t):
    return int(round(t * FPS))


def make(stt):
    words = load_words(stt)
    json.dump(words, open(os.path.join(HERE, "words_grape.json"), "w"), indent=1)
    edit = {"fps": FPS, "size": [1080, 1920], "audio": AUDIO, "end": END, "laugh": LAUGH, "shots": []}
    for name, t0, t1, kid, cam, extra in SHOTS:
        n = frames(t1) - frames(t0)
        focus = cam[0]["look"]
        actors = [actor("teacher", words, t0, t1)]
        if not focus.startswith("teacher"):  # her close-ups: the kid stays off the set (his arm crept into frame)
            actors.append(actor(kid, words, t0, t1))
        shot = {"name": name, "duration": round(n / FPS, 4), "fps": FPS, "size": [1080, 1920], "set": "honey/square", "light": "sunny_day",
                "ground": False, "dress": False, "t_start": t0, "t_end": t1, "saturation": -0.04, "lightScale": 0.86,
                "setStrip": "^(Cup|Canopy|Comb|HoneyPot|WaterJug|ClothHex|RoofFlag|Goat|GPicket|GRail|Hay|Mayor)",
                "props": copy.deepcopy(SET_PROPS), "actors": actors,
                "qc": {"ignore": ["talk_constant", "mouth_budget"], "main": focus.split(".")[0]},  # a dub: mouths follow the original audio
                "camera": {"keys": cam, "handheld": 0.3, "focus": focus, "bokeh": 3, "focusRange": 3.0}}
        if extra.get("shake"):
            shot["camera"]["shake"] = extra["shake"]
        if extra.get("interp"):
            shot["camera"]["interp"] = extra["interp"]
        json.dump(shot, open(os.path.join(HERE, f"{name}.json"), "w"), indent=1)
        edit["shots"].append({"file": f"{name}.mp4", "t0": t0, "t1": t1, "frames": n})
    json.dump(edit, open(os.path.join(HERE, "edit_grape.json"), "w"), indent=1)
    print(len(SHOTS), "shots,", sum(s["frames"] for s in edit["shots"]), "frames,", len(words), "words")
    for w in words:
        print(f'{w["t"][0]:6.2f}-{w["t"][1]:6.2f}  {w["who"]:8s} {w["text"]}')


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stt", default="/tmp/claude-0/s/300375406314/scratchpad/meme2/stt.json")
    make(ap.parse_args().stt)
