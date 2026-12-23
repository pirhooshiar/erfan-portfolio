#!/usr/bin/env python3
""""Let's Settle This" v3: the losers turn into CHICKENS. Writes shots/chicken/*.json + shots/edit_chicken.json at 60 fps.
Reuses the shots of make_settle.py with new timing, plus the chicken-suit shots."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_settle as M
from make_bvg import ROOT, actor, arena_props, cam, lit, shot_base
FPS = 60
V = [w for w in json.load(open("/tmp/claude-0/s/300375406314/scratchpad/settle/ch/stt.json"))["words"] if w["type"] == "word"]
END = 18.2
T = lambda i: V[i]["start"]
CUTS = [("ch01_boy_chicken", 0, None), ("ch02_girl_chicken", 3, None), ("ch03_boys_say", 4, "sa04"), ("ch04_sneak", 6, "sa05"), ("ch05_caught", 12, "sa06"),
        ("ch06_girls_say", 14, "sa03"), ("ch07_heist", 16, "sa01"), ("ch08_snatch", 19, "sa02"), ("ch09_charge", 23, "sa08"), ("ch10_b", 27, "sa10"),
        ("ch11_g", 33, "sa11"), ("ch12_like", 39, "sa13"), ("ch13_losers", 44, None), ("ch14_chickens", 47, None), ("ch15_every_video", 48, None),
        ("ch16_whole_week", 51, None), ("ch17_zero", 55, "sa16"), ("ch18_feathers", 61, None)]
WORDS = {"sa06": {23: 13}, "sa10": {34: 28}, "sa11": {40: 34}, "sa16": {72: 58, 74: 60}}  # old word index -> new word index
PARTS = (("chk_hood", "Head", [0, 0.96, 0], 1.16), ("chk_body", "Torso", [0, 0, 0], 1.04), ("chk_wing", "LeftArm", [0, 0, 0], 1), ("chk_wing", "RightArm", [0, 0, 0], 1),
         ("chk_leg", "LeftLeg", [0, -0.22, 0], 1), ("chk_leg", "RightLeg", [0, -0.22, 0], 1))
def suit(a): return [{"id": f"{a}_{n}{i}", "asset": f"bvg/{n}", "free": True, "hold": f"{a}.{p}", "grip": g, "gripRot": [0, 0, 0], "size": z} for i, (n, p, g, z) in enumerate(PARTS)]
def puff(t, pos, n=60, sp=7, life=1.0): return {"t": t, "pos": pos, "color": "#ffffff", "n": n, "size": 0.42, "spread": sp, "life": life}
def flap(d, a="arms_wide", b="recoil", step=0.24): return [{"t": round(q * step, 3), "pose": a if q % 2 else b, "blend": 0.12} for q in range(int(d / step) + 1)]
def hop(x, z, d, h=0.5, step=0.36, ry=0):
    ks, t = [], 0.0
    while t <= d + step: ks += [{"t": round(t, 3), "pos": [x, 0, z], "rotY": ry}, {"t": round(t + step / 2, 3), "pos": [x, h, z], "rotY": ry}]; t += step
    return ks


def duo(s, d, chick, laugh):  # one is a chicken, the other one is crying with laughter
    s["props"] = arena_props(suit("chick"), sign=False)
    s["actors"] = [actor("chick", chick, [-2.0, 0, 0.4], 8, poses=flap(d), faces=[{"t": 0, "face": "huge_shock"}], move=hop(-2.0, 0.4, d, ry=8)),
                   actor("laugh", laugh, [3.0, 0, -0.8], -24, poses=[{"t": 0, "pose": "point"}], faces=[{"t": 0, "face": "squint_laugh"}], look=[{"t": 0, "yaw": -14, "pitch": -4, "roll": 0}, {"t": 0.4, "yaw": -14, "pitch": -10, "roll": 8}])]
    s["camera"]["keys"] = [lit(0, [0.1, 4.2, 16.8], [0.1, 4.1, 0], 44), lit(d, [0.1, 4.0, 14.6], [0.1, 4.1, 0], 44)]
    s["bursts"] = [puff(0.0, [-2.0, 3.4, 1.0])]
    s["qc"] = {"main": "chick"}


def build():
    t0s = [0.0 if i == 0 else round(int((T(i) - 0.04) * FPS) / FPS, 4) for _, i, _ in CUTS] + [END]; out = []
    for n, (name, wi, old) in enumerate(CUTS):
        t0, t1 = t0s[n], t0s[n + 1]; d = round(t1 - t0, 4); w = lambda i: round(T(i) - t0, 3)
        if old:
            full = [c for c, _ in SETTLE if c.startswith(old)][0]
            M.CUTS = [(full, 0)]; M.W = [{"start": 0.0, "end": 0.1}] * 90; M.END = d
            for o, nw in WORDS.get(old, {}).items(): M.W[o] = {"start": w(nw), "end": w(nw) + 0.2}
            s = M.build()[0]; s["name"] = name; s["duration"] = d
        else:
            s = shot_base(name, d); s["qc"] = {"main": "chick"}; c = s["camera"]
            if n == 0: duo(s, d, "kai", "mia")
            elif n == 1: duo(s, d, "mia", "kai")
            elif name == "ch13_losers":  # both wait under the LOSER sign
                s["props"] = arena_props([{"id": "stage", "asset": "bvg/loser_stage", "pos": [0, 0, 0]}], sign=False)
                s["actors"] = [actor(a, a, [x, 0.6, 0.4], 0, poses=[{"t": 0, "pose": p}], faces=[{"t": 0, "face": "sweat_nervous"}, {"t": w(46), "face": "huge_shock"}], look=[{"t": 0, "yaw": -x * 14, "pitch": 0}, {"t": w(46), "yaw": 0, "pitch": 12}], phase=x) for a, x, p in (("kai", -1.8, "sad"), ("mia", 1.8, "shrug_sad"))]
                c["keys"] = [lit(0, [0, 4.8, 19.0], [0, 5.9, 0], 42), lit(d, [0, 4.6, 16.4], [0, 5.8, 0], 42)]; s["qc"] = {"main": "kai"}
            elif name == "ch14_chickens":
                s["props"] = arena_props([{"id": "stage", "asset": "bvg/loser_stage", "pos": [0, 0, 0]}] + suit("kai") + suit("mia"), sign=False)
                s["actors"] = [actor(a, a, [x, 0.6, 0.4], 0, poses=flap(d, step=0.2), faces=[{"t": 0, "face": "huge_shock"}], phase=x) for a, x in (("kai", -2.5), ("mia", 2.5))]
                c["keys"] = [lit(0, [0, 4.6, 19.0], [0, 5.8, 0], 42), lit(d, [0, 4.4, 17.2], [0, 5.5, 0], 42)]; c["shake"] = [{"t": 0, "amp": 0.3, "dur": 0.35}]
                s["bursts"] = [puff(0, [x, 3.6, 1.2]) for x in (-2, 2)]; s["qc"] = {"main": "kai"}
            elif name == "ch15_every_video":  # chicken Kai runs from the guard with the egg
                s["props"] = arena_props([M.egg(hold="kai.Torso", grip=[0, 0.25, 1.95], gripRot=[0, 0, 0], size=0.8), {"id": "guard", "asset": "bvg/monster", "size": 1.45, "pos": [1.6, 0, -7],
                    "keys": [{"t": round(d * q / 8, 3), "pos": [1.6, 0.7 * (q % 2), -7 + 1.15 * q], "rot": [8, 0, 6 * (-1) ** q]} for q in range(9)]}] + suit("kai"))
                s["actors"] = [actor("kai", "kai", [-1, 0, -1], 0, poses=[{"t": 0, "pose": "run_over"}], faces=[{"t": 0, "face": "huge_shock"}], move=[{"t": 0, "pos": [-1.2, 0, -1]}, {"t": d, "pos": [-1.2, 0, 8.4]}], look=[{"t": 0, "yaw": 0, "pitch": -6}])]
                c["keys"] = [lit(0, [0.3, 3.8, 12.4], [0.3, 4.6, -1], 46), lit(d, [0.3, 3.8, 21.6], [0.3, 4.6, 8.4], 46)]
                s["bursts"] = [puff(0.0, [-1.2, 4, 0], 30, 5), puff(d * 0.5, [-1.2, 4, 4.5], 30, 5)]; s["lights"] += [M.red([-5, 6, 6], 0, dur=d), M.red([5, 6, 6], 0.5, dur=d)]; s["qc"] = {"main": "kai"}
            elif name == "ch16_whole_week":  # a whole flock, boys and girls
                xs = (("theo", -2.6, 1.2), ("nova", 2.6, 1.2), ("zack", -5.2, -3.2), ("leo", 0, -3.2), ("nova_royal", 5.2, -3.2)); s["props"] = arena_props(sum((suit(a) for a, _, _ in xs), []), sign=False)
                s["actors"] = [actor(a, a, [x, 0, z], -x * 2, poses=flap(d, step=0.22), faces=[{"t": 0, "face": ("huge_shock", "gritted", "rage")[j % 3]}], move=hop(x, z, d, 0.6, 0.34 + 0.03 * j, -x * 2), phase=j * 0.3) for j, (a, x, z) in enumerate(xs)]
                c["keys"] = [lit(0, [0, 6.6, 22.0], [0, 4.4, -1], 47), lit(d, [0, 6.0, 19.6], [0, 4.4, -1], 47)]; s["bursts"] = [puff(0.05, [x, 4, 0], 40) for x in (-3, 3)]; s["qc"] = {"main": "theo"}
            else:  # who's growing feathers? they point at you, feathers rain, they check their own arms
                f = w(64); s["props"] = arena_props()
                s["actors"] = [actor(a, a, [x, 0, 0], -x * 3, poses=[{"t": 0, "pose": "point"}, {"t": f, "pose": "recoil", "blend": 0.12}], faces=[{"t": 0, "face": "evil_grin"}, {"t": f, "face": "huge_shock"}], look=[{"t": 0, "yaw": 0, "pitch": -4}, {"t": f + 0.05, "yaw": -x * 9, "pitch": 4}]) for a, x in (("kai", -2.5), ("mia", 2.5))]
                c["keys"] = [lit(0, [0, 4.8, 17.6], [0, 4.6, 0], 42), lit(d, [0, 4.4, 14.6], [0, 4.4, 0], 42)]; c["shake"] = [{"t": f, "amp": 0.2, "dur": 0.3}]
                s["bursts"] = [puff(f, [x, 3.6, 1.0], 60, 7, 0.9) for x in (-2.5, 2.5)]; s["qc"] = {"main": "kai"}
            c.setdefault("focus", f"{s['qc']['main']}.Head"); c["focusRange"] = 6.0; c["bokeh"] = 1.2
            s["qc"]["ignore"] = ["prop_overlap", "body_prop", "actor_in_geometry", "feet_floor", "feet_sink", "feet_slide"]
        for k in s["camera"].get("shake", []): k["amp"] = round(k["amp"] * 0.5, 3)  # the owner wants it smooth: half the shake
        s["fps"], s["t_start"], s["t_end"] = FPS, t0, t1; out.append(s)
    return out


SETTLE = list(M.CUTS)
if __name__ == "__main__":
    od = os.path.join(ROOT, "shots", "chicken"); os.makedirs(od, exist_ok=True); ss = build()
    for s in ss: json.dump(s, open(f"{od}/{s['name']}.json", "w"), indent=1)
    json.dump({"end": END, "fps": FPS, "shots": [{"file": s["name"] + ".mp4", "t0": s["t_start"], "frames": round(s["duration"] * FPS)} for s in ss]}, open(os.path.join(ROOT, "shots", "edit_chicken.json"), "w"), indent=1)
    print(len(ss), sum(round(s["duration"] * FPS) for s in ss)); print(*[f"{s['name']}:{round(s['duration'] * FPS)}" for s in ss])
