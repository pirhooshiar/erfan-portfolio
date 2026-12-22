#!/usr/bin/env python3
"""Meme dub "pledge": writes shots/meme_pledge/g*.json (+ edit_pledge.json) from one global timeline.

    python3 shots/meme_pledge/make_pledge.py

The dub keeps the original audio of a viral school-pledge clip (two parts, ~23 s with a 1 s cold open) and acts it
out with new one-off characters (cast/meme: a teacher in a black hijab with a hand mic, three kids, students in green).
Everything that moves is written ONCE on the global (edit) timeline below: poses, faces, looks, talk ranges and the
teacher's spot; each shot is a slice [t0, t1) of it (keys before t0 collapse into the t=0 key), so cuts stay continuous.
Talk ranges come from the Scribe word timings, mapped onto the edit timeline (AUDIO below).
Set: honey/square re-dressed as a school courtyard (brick school front, green/white flags + bunting, plants).
"""
import copy
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
W = json.load(open(os.path.join(ROOT, "cast", "meme", "meme_wear.json")))
FPS = 30

# ---- audio: source ranges (s) -> edit timeline. Cold open = the held "Pakistaaan".
AUDIO = [(21.45, 22.45, 0.00), (12.15, 14.00, 1.15), (15.45, 17.20, 3.35), (18.85, 28.40, 5.40), (33.95, 41.30, 15.25)]
END = 22.9

# word timings on the edit timeline (talk ranges), who says what
TALK = {
    "shout": [(0.05, 0.35), (5.45, 6.45), (6.51, 7.97), (8.05, 8.4)],  # the held "staaan" is one open shout face
    "pilot": [(1.28, 1.86), (1.98, 2.94), (3.48, 4.98)],
    "teacher": [(10.29, 11.02), (11.10, 12.75), (13.49, 14.31), (14.39, 14.81), (19.42, 20.06), (20.34, 21.10), (21.14, 22.46)],
    "cricket": [(15.36, 16.48), (16.52, 17.60), (17.66, 19.02)],
}
KIDS = {"pilot": -4.8, "shout": 0.0, "cricket": 4.8}
KZ = -29.5


def teacher_spot(t):
    """(kid she is with, facing) on the edit timeline."""
    if t < 1.1:
        return "shout"
    if t < 5.4:
        return "pilot"
    if t < 15.25:
        return "shout"
    return "cricket"


# global tracks: (t, value)
POSES = {
    "teacher": [(0, "mic_out"), (2.35, "stand"), (3.3, "mic_out"), (10.15, "mic_self"), (12.85, "mic_out"), (14.35, "mic_clap"), (15.25, "mic_out"), (19.25, "mic_self"),
                (21.45, "mic_clap")],
    "shout": [(0, "fist_heart"), (1.1, "stand"), (5.4, "stand"), (6.6, "shout_fists"), (7.85, "fist_heart"), (9.9, "stand"),
              (14.35, "clap"), (15.25, "stand"), (20.4, "clap"), (22.15, "stand"), (22.55, "fist_heart")],
    "pilot": [(0, "stand"), (2.35, "plane"), (3.3, "walkie"), (5.3, "stand"), (14.35, "clap"), (15.25, "stand"), (20.4, "clap")],
    "cricket": [(0, "bat_rest"), (16.75, "bat_up"), (19.1, "bat_rest"), (20.45, "bat_up")],
}
FACES = {
    "teacher": [(0, "happy"), (1.1, "happy"), (2.4, "huge_shock"), (3.3, "happy"), (4.95, "sweat_nervous"), (5.4, "happy"), (8.1, "huge_shock"), (9.75, "teary"), (12.9, "happy"),
                (14.38, "squint_laugh"), (15.25, "happy"), (19.35, "starry"), (20.3, "sparkle_eyes")],
    "shout": [(0, "cheering"), (1.1, "smile_small"), (5.4, "determined"), (6.5, "fired_up"), (8.0, "cheering"), (9.7, "smirk_cool"),
              (14.35, "squint_laugh"), (15.25, "smile_small"), (20.4, "happy"), (22.1, "fired_up")],
    "pilot": [(0, "smile_small"), (1.15, "happy"), (2.4, "starry"), (3.3, "skeptical"), (4.4, "confused"), (5.35, "smile_small"),
              (8.1, "huge_shock"), (9.8, "smile_small"), (14.35, "squint_laugh"), (15.25, "smile_small")],
    "cricket": [(0, "smile_small"), (15.25, "happy"), (16.7, "fired_up"), (19.2, "blush_shy"), (20.4, "starry")],
}
LOOKS = {  # head: yaw (+ = turns to the actor's left), pitch (+ = down)
    "teacher": [(0, 0, 4), (10.2, 0, 0), (13.45, 0, 2), (13.6, 0, 14), (13.8, 0, 0), (14.0, 0, 12), (14.2, 0, 0), (15.25, 0, 4), (19.3, 0, -4)],
    "shout": [(0, 0, -16), (1.1, 0, 0), (5.4, 0, 0), (7.9, 0, -14), (9.8, 0, 0), (22.4, 0, -10)],
    "pilot": [(0, 0, 0), (3.3, 12, -16), (5.3, 0, 0)],
    "cricket": [(0, 0, 0), (16.7, 0, -6), (19.2, 0, 4), (20.4, 0, -8)],
}

SKINS = ["#a86f48", "#9c6844", "#b07850", "#8d5a3a", "#c08a5e", "#7d4c2f", "#b98055", "#93603d"]


def keys_at(track, t0, t1, fmt):
    """Slice a global track to shot time: the last key at/before t0 becomes t=0, keys inside follow."""
    out, last = [], None
    for k in track:
        if k[0] <= t0 + 1e-6:
            last = k
        elif k[0] < t1:
            out.append(k)
    seq = ([last] if last else []) + out
    return [fmt(round(max(0.0, k[0] - t0), 3), k) for k in seq]


def show_at(iv, t0, t1):
    """Global show windows -> shot time (a prop with no window in this shot gets an empty, never-shown window)."""
    w = [[round(max(a, t0) - t0, 3), round(min(b, t1) - t0, 3)] for a, b in iv if b > t0 and a < t1]
    return w or [[-2, -1]]


def talk_at(who, t0, t1):
    return [[round(max(a, t0) - t0, 3), round(min(b, t1) - t0, 3)] for a, b in TALK.get(who, []) if b > t0 and a < t1]


def lead(who, t0, t1):
    asset = {"teacher": "pledge_teacher", "pilot": "pledge_pilot", "shout": "pledge_shout", "cricket": "pledge_cricket"}[who]
    a = {"id": who, "asset": W[asset]["asset"], "wear": W[asset]["wear"], "blink": True, "idle": 1.0}
    if who == "teacher":
        k = teacher_spot(t0)
        a["pos"], a["rotY"] = [round(KIDS[k] - 2.5, 3), 0, -30.15], 90
        if 2.35 <= t0 < 3.3:  # the pilot's plane arms: she leans out of the way
            a["pos"] = [round(KIDS[k] - 3.6, 3), 0, -30.15]
        if 10.15 <= t0 < 12.85:  # she steps forward and turns to the crowd to echo the line
            a["pos"], a["rotY"] = [round(KIDS[k] - 2.2, 3), 0, -27.8], 28
        if 19.1 <= t0 < 21.45:  # "Wow." - she steps forward and turns to the crowd for the World Cup line
            a["pos"], a["rotY"] = [round(KIDS[k] - 2.8, 3), 0, -27.6], 35
        a["props"] = [{"asset": "cast/props/news_mic", "on": "RightArm", "offset": [0, -1.55, 0.5], "rot": [180, 0, 0],
                       "show": show_at([(0, 10.03), (12.85, 19.13), (21.45, 99)], t0, t1)},
                      {"asset": "cast/props/news_mic", "on": "RightArm", "offset": [0, -1.15, -0.35], "rot": [90, 0, 0],
                       "show": show_at([(10.03, 12.85), (19.13, 21.45)], t0, t1)}]
    else:
        a["pos"], a["rotY"] = [KIDS[who], 0, KZ], 0
        if who == "cricket":
            a["props"] = [{"asset": "meme/cricket_bat", "on": "LeftArm", "offset": [0, -1.5, 0.12], "rot": [-30, 0, 0],
                           "show": show_at([(0, 16.63), (18.98, 20.33)], t0, t1)},
                          {"asset": "meme/cricket_bat", "on": "LeftArm", "offset": [0, -1.5, 0.0], "rot": [180, 0, 0],
                           "show": show_at([(16.63, 18.98), (20.33, 99)], t0, t1)}]
    a["poses"] = keys_at(POSES[who], t0, t1, lambda t, k: {"t": t, "pose": k[1], "blend": 0.25})
    a["faces"] = keys_at(FACES[who], t0, t1, lambda t, k: {"t": t, "face": k[1]})
    a["look"] = keys_at(LOOKS[who], t0, t1, lambda t, k: {"t": t, "yaw": k[1], "pitch": k[2]})
    tk = talk_at(who, t0, t1)
    if tk:
        a["talk"] = tk
    return a


def students(t0, t1):
    rnd = random.Random(7)
    out = []
    rows = [(-33.2, [-9.25 + 3.7 * i for i in range(6)]), (-34.75, [-7.4 + 3.7 * i for i in range(5)])]
    n = 0
    for z, xs in rows:
        for x in xs:
            kind = rnd.choice(["pledge_student_a", "pledge_student_b", "pledge_student_c", "pledge_student_a", "pledge_student_c"])
            wear = copy.deepcopy(W[kind]["wear"])
            wear["skin"] = rnd.choice(SKINS)
            if kind == "pledge_student_b" and rnd.random() < 0.5:
                wear["top"]["color"] = "#2a9a58"
            cel = "clap_in" if n % 2 == 0 else "cheer_one"  # neighbours never both clap (arms stay clear)
            clap_t = [(0, "stand"), (14.4 + rnd.uniform(0, 0.15), cel), (15.3, "stand"), (20.4 + rnd.uniform(0, 0.2), cel)]
            face_t = [(0, rnd.choice(["smile_small", "happy", "neutral"])), (8.1, rnd.choice(["huge_shock", "awe", "shocked"])),
                      (9.9, "smile_small"), (14.4, "happy"), (15.3, "smile_small"), (20.4, rnd.choice(["happy", "cheering", "starry"]))]
            a = {"id": f"st{n:02d}", "asset": W[kind]["asset"], "wear": wear, "pos": [round(x + 0 * rnd.uniform(-0.1, 0.1), 2), 0, round(z + rnd.uniform(-0.15, 0.15), 2)],
                 "rotY": round(rnd.uniform(-4, 4), 1), "blink": True, "idle": 1.0,
                 "poses": keys_at(clap_t, t0, t1, lambda t, k: {"t": t, "pose": k[1], "blend": 0.3}),
                 "faces": keys_at(face_t, t0, t1, lambda t, k: {"t": t, "face": k[1]}),
                 "look": [{"t": 0, "yaw": round(rnd.uniform(-10, 10), 1), "pitch": 0}]}
            out.append(a)
            n += 1
    return out


SET_PROPS = [
    {"id": "flagL", "asset": "meme/flag_pole", "pos": [-11, 0, -35], "swing": {"axis": "y", "amp": 2.5, "hz": 0.35}},
    {"id": "flagR", "asset": "meme/flag_pole", "pos": [11, 0, -35], "rot": [0, 180, 0], "swing": {"axis": "y", "amp": 2.5, "hz": 0.3}},
    {"id": "flagL2", "asset": "meme/flag_pole", "pos": [-14.5, 0, -27], "rot": [0, 30, 0], "swing": {"axis": "y", "amp": 2.5, "hz": 0.33}},
    {"id": "flagR2", "asset": "meme/flag_pole", "pos": [14.5, 0, -27], "rot": [0, 150, 0], "swing": {"axis": "y", "amp": 2.5, "hz": 0.37}},
    {"id": "buntA", "asset": "meme/bunting_gw", "pos": [-8, 7.4, -37.6]},
    {"id": "buntB", "asset": "meme/bunting_gw", "pos": [8, 7.4, -37.6]},
    {"id": "buntC", "asset": "meme/bunting_gw", "pos": [0, 9.8, -26], "size": 1.5},
    {"id": "potL", "asset": "meme/plant_pot", "pos": [-12.6, 0, -30.4]},
    {"id": "potR", "asset": "meme/plant_pot", "pos": [12.6, 0, -30.4]},
    {"id": "potL2", "asset": "meme/plant_pot", "pos": [-5.2, 0, -36.2]},
    {"id": "potR2", "asset": "meme/plant_pot", "pos": [5.2, 0, -36.2]},
]


def cam_look(who, part="Head", yaw=0, pitch=0, dist=6, fov=30, t=0, off=None, **kw):
    k = {"t": t, "look": f"{who}.{part}", "orbit": [yaw, pitch, dist], "fov": fov}
    if off:
        k["off"] = off
    k.update(kw)
    return k


# ---- the shots: (name, t0, t1, camera keys (shot time), extra)
def mid2(kid, t, d=9.0, yaw=8, pitch=4, fov=30, dx=0.0):
    """Teacher + kid two-shot, framed between them at chest/head height."""
    return {"t": t, "look": f"{kid}.Head", "off": [-1.25 + dx, -0.6, 0], "orbit": [yaw, pitch, d], "fov": fov}


SHOTS = [
    ("g01_hook", 0.00, 1.15, [cam_look("shout", yaw=36, pitch=-15, dist=7.4, fov=34, off=[0, -0.4, 0]),
                              cam_look("shout", yaw=34, pitch=-14, dist=5.8, fov=34, off=[0, -0.3, 0], t=1.15)], {"shake": [{"t": 0.0, "amp": 0.1, "dur": 0.9}]}),
    ("g02_pilot", 1.15, 2.40, [mid2("pilot", 0, d=16.0, yaw=22), mid2("pilot", 1.25, d=14.5, yaw=24)], {}),
    ("g03_plane", 2.40, 3.30, [cam_look("pilot", part="Torso", yaw=-6, pitch=3, dist=12.5, fov=34, off=[0, 0.2, 0]),
                               cam_look("pilot", part="Torso", yaw=-4, pitch=3, dist=11.0, fov=34, off=[0, 0.2, 0], t=0.9)], {}),
    ("g04_grow", 3.30, 4.55, [cam_look("pilot", yaw=32, pitch=0, dist=6.6, fov=30), cam_look("pilot", yaw=30, pitch=0, dist=5.6, fov=30, t=1.25)], {}),
    ("g05_wait", 4.55, 5.40, [cam_look("teacher", yaw=52, pitch=14, dist=6.8, fov=30), cam_look("teacher", yaw=54, pitch=14, dist=6.2, fov=30, t=0.85)], {}),
    ("g06_love", 5.40, 6.50, [mid2("shout", 0, d=15.0, yaw=20), mid2("shout", 1.1, d=13.8, yaw=22)], {}),
    ("g07_sacrifice", 6.50, 8.05, [cam_look("shout", yaw=34, pitch=-2, dist=7.0, fov=30), cam_look("shout", yaw=32, pitch=-2, dist=5.6, fov=30, t=1.55)], {}),
    ("g08_paki", 8.05, 8.90, [cam_look("shout", part="Torso", yaw=10, pitch=-10, dist=13.0, fov=36, off=[0, 1.2, 0]),
                              cam_look("shout", part="Torso", yaw=8, pitch=-18, dist=7.6, fov=36, off=[0, 1.0, 0], t=0.35, ease="outCubic"),
                              cam_look("shout", part="Torso", yaw=8, pitch=-18, dist=7.2, fov=36, off=[0, 1.0, 0], t=0.85)],
     {"shake": [{"t": 0.3, "amp": 0.16, "dur": 0.55}]}),
    ("g09_staaan", 8.90, 9.75, [cam_look("shout", yaw=28, pitch=-6, dist=4.6, fov=30), cam_look("shout", yaw=28, pitch=-6, dist=3.7, fov=30, t=0.85)],
     {"shake": [{"t": 0.0, "amp": 0.14, "dur": 0.85}]}),
    ("g10_moved", 9.75, 10.30, [cam_look("teacher", yaw=52, pitch=14, dist=6.4, fov=30), cam_look("teacher", yaw=52, pitch=14, dist=5.8, fov=30, t=0.55)], {}),
    ("g11_echo", 10.30, 11.55, [cam_look("teacher", yaw=24, pitch=-4, dist=7.2, fov=30), cam_look("teacher", yaw=22, pitch=-4, dist=6.2, fov=30, t=1.25)], {}),
    ("g12_echo_wide", 11.55, 12.85, [{"t": 0, "pos": [-1.0, 4.8, -11.0], "target": [-0.8, 3.0, -31], "fov": 38},
                                    {"t": 1.3, "pos": [-1.0, 4.7, -12.6], "target": [-0.8, 3.0, -31], "fov": 38}], {}),
    ("g13_spirit", 12.85, 14.35, [mid2("shout", 0, d=13.0, yaw=24, pitch=3), mid2("shout", 1.5, d=12.0, yaw=26, pitch=3)], {}),
    ("g14_great", 14.35, 15.25, [{"t": 0, "pos": [0.5, 5.4, -9.5], "target": [0.0, 3.0, -31.5], "fov": 40},
                                 {"t": 0.9, "pos": [0.5, 5.3, -10.8], "target": [0.0, 3.0, -31.5], "fov": 40}], {}),
    ("g15_cricket", 15.25, 16.75, [mid2("cricket", 0, d=16.0, yaw=22), mid2("cricket", 1.5, d=14.6, yaw=24)], {}),
    ("g16_cricketer", 16.75, 17.66, [cam_look("cricket", part="Torso", yaw=20, pitch=-10, dist=12.0, fov=34, off=[0, 1.0, 0]),
                                     cam_look("cricket", part="Torso", yaw=18, pitch=-10, dist=10.0, fov=34, off=[0, 1.0, 0], t=0.91)], {}),
    ("g17_proud", 17.66, 19.10, [cam_look("cricket", yaw=32, pitch=-8, dist=6.6, fov=30), cam_look("cricket", yaw=30, pitch=-8, dist=5.6, fov=30, t=1.44)], {}),
    ("g18_wow", 19.10, 20.25, [cam_look("teacher", yaw=40, pitch=-2, dist=8.0, fov=30), cam_look("teacher", yaw=40, pitch=-2, dist=5.8, fov=30, t=0.45, ease="outCubic"),
                               cam_look("teacher", yaw=40, pitch=-2, dist=5.6, fov=30, t=1.15)], {}),
    ("g19_worldcup", 20.25, 21.45, [mid2("cricket", 0, d=19.0, yaw=-4, pitch=6, fov=38), mid2("cricket", 1.2, d=17.5, yaw=-2, pitch=6, fov=38)], {}),
    ("g20_country", 21.45, 22.20, [cam_look("cricket", yaw=34, pitch=-12, dist=7.4, fov=32, off=[0, 0.1, 0]),
                                   cam_look("cricket", yaw=32, pitch=-12, dist=6.4, fov=32, off=[0, 0.1, 0], t=0.75)], {}),
    ("g21_loop", 22.20, 22.90, [cam_look("shout", yaw=-28, pitch=-17, dist=8.0, fov=34, off=[0, -0.4, 0]),
                                cam_look("shout", yaw=-28, pitch=-16, dist=6.8, fov=34, off=[0, -0.4, 0], t=0.7)], {}),
]


def frames(t):
    return int(round(t * FPS))


def make():
    edit = {"fps": FPS, "size": [1080, 1920], "audio": AUDIO, "end": END, "shots": []}
    for name, t0, t1, cam, extra in SHOTS:
        n = frames(t1) - frames(t0)
        dur = n / FPS
        actors = [lead(w, t0, t1) for w in ("teacher", "pilot", "shout", "cricket")] + students(t0, t1)
        focus = cam[0].get("look", "shout.Head")
        shot = {"name": name, "duration": round(dur, 4), "fps": FPS, "size": [1080, 1920], "set": "honey/square", "light": "sunny_day",
                "ground": False, "dress": False, "t_start": t0, "t_end": t1, "saturation": -0.08, "lightScale": 0.82,
                "setStrip": "^(Cup|Canopy|Comb|HoneyPot|WaterJug|ClothHex|RoofFlag|Goat|GPicket|GRail|Hay|Mayor)",
                "props": copy.deepcopy(SET_PROPS), "actors": actors,
                "qc": {"ignore": ["talk_constant", "mouth_budget"]},  # a dub: mouths follow every line of the original audio
                "camera": {"keys": cam, "handheld": 0.35, "focus": focus if "." in focus else "shout.Head", "bokeh": 3, "focusRange": 3.0}}
        if extra.get("shake"):
            shot["camera"]["shake"] = extra["shake"]
        json.dump(shot, open(os.path.join(HERE, f"{name}.json"), "w"), indent=1)
        edit["shots"].append({"file": f"{name}.mp4", "t0": t0, "t1": t1, "frames": n})
    json.dump(edit, open(os.path.join(HERE, "edit_pledge.json"), "w"), indent=1)
    print(len(SHOTS), "shots,", sum(s["frames"] for s in edit["shots"]), "frames")


if __name__ == "__main__":
    make()
