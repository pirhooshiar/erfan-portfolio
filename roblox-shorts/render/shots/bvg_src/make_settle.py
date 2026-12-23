#!/usr/bin/env python3
""""Let's Settle This" (boys vs girls at Steal An Egg): writes shots/settle/*.json + shots/edit_settle.json.
Same neon arena, heroes and helpers as the battle pair (make_bvg.py); every shot starts on a word of the approved voice.
The narrator is off screen, so no mouth moves."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from make_bvg import FPS, ROOT, SIGN_Z, actor, arena_props, cam, lit, shot_base
VO = "/tmp/claude-0/s/300375406314/scratchpad/settle/"
W = [w for w in json.load(open(VO + "stt_final.json"))["words"] if w["type"] == "word"]
CUTS = [("sa01_heist", 0), ("sa02_snatch", 3), ("sa03_girls_said", 7), ("sa04_boys_said", 12), ("sa05_sneak", 16), ("sa06_caught", 22),
        ("sa07_ohno", 24), ("sa08_charge", 27), ("sa09_back2back", 30), ("sa10_b", 33), ("sa11_g", 39), ("sa12_count", 45),
        ("sa13_like", 49), ("sa14_loser_kai", 57), ("sa15_loser_mia", 63), ("sa16_zero", 69), ("sa17_who", 75)]
END = 18.7
RED = "#ff2030"


def red(pos, phase=0.0, inten=120, dur=2.0, hz=3.2):
    ks, t = [], 0.0
    while t <= dur + 0.05:
        ks.append({"t": round(t, 3), "v": round(0.35 + 0.65 * (0.5 + 0.5 * math.sin(2 * math.pi * (hz * t + phase))), 2)}); t += 1 / 30 * 2
    return {"pos": pos, "color": RED, "intensity": inten, "dist": 26, "keys": ks}


def egg(**kw): return dict({"id": "egg", "asset": "bvg/gold_egg", "free": True}, **kw)
def eggl(pos, i=22): return {"pos": pos, "color": "#ffc040", "intensity": i, "dist": 9}
def sirens(*pp): return [{"id": f"siren{i}", "asset": "bvg/siren", "pos": list(p)} for i, p in enumerate(pp)]


def desk(who, S, press, dur):
    """who slams the giant B / G button"""
    dz, dy = 1.4, 2.89
    k = [(0, dy), (press - 0.04, dy), (press + 0.03, dy - 0.22), (press + 0.22, dy - 0.22), (press + 0.34, dy), (9, dy)]
    ps = arena_props([{"id": "desk", "asset": "bvg/desk_" + ("b" if S < 0 else "g"), "pos": [0, 0, dz], "size": 0.7},
                      {"id": "btn", "asset": "bvg/" + ("btn_like" if S < 0 else "btn_pink"), "size": 0.78, "pos": [0, dy, dz],
                       "keys": [{"t": round(t, 3), "pos": [0, y, dz]} for t, y in k]}])
    ac = [actor("hero", who, [0, 0, -0.35], 0, poses=[{"t": 0, "pose": "point_up"}, {"t": press - 0.08, "pose": "slam_r", "blend": 0.1}, {"t": press + 0.4, "pose": "cheer", "blend": 0.14}],
                faces=[{"t": 0, "face": "fired_up"}, {"t": press + 0.35, "face": "cheering"}], look=[{"t": 0, "yaw": 0, "pitch": 6}, {"t": press + 0.4, "yaw": 0, "pitch": -4}])]
    pals = ["theo", "zack"] if S < 0 else ["nova", "mia_winter"]
    for j, p in enumerate(pals):
        ac.append(actor("pal%d" % j, p, [(-1) ** j * 3.5, 0, -2.6], (-1) ** j * -10, poses=[{"t": 0, "pose": "fists_pump" if j else "cheer"}],
                        faces=[{"t": 0, "face": "cheering" if j else "squint_laugh"}], phase=0.4 * j))
    return ps, ac


def build():
    out = []
    t0s = [0.0 if i == 0 else math.floor((W[i]["start"] - 0.04) * FPS) / FPS for _, i in CUTS] + [END]
    rng = random.Random(4)
    for n, (name, wi) in enumerate(CUTS):
        t0, t1 = t0s[n], t0s[n + 1]
        d = round((round(t1 * FPS) - round(t0 * FPS)) / FPS, 4)
        w = lambda i: round(W[i]["start"] - t0, 3)
        s = shot_base(name, d); s["t_start"], s["t_end"] = round(t0, 4), round(t1, 4)
        c = s["camera"]; s["qc"] = {"main": "mia"}; k = name[:4]
        if k == "sa01":  # the heist: Kai sprints at us with the egg over his head, alarms red, Mia right behind him
            s["props"] = arena_props([egg(hold="kai.Torso", grip=[0, 0.35, 1.75], gripRot=[0, 0, 0], size=0.85)] + sirens((-5, 0, 2), (5, 0, 2), (-5, 0, 10), (5, 0, 10)))
            s["props"].append({"id": "guard", "asset": "bvg/monster", "size": 1.7, "pos": [0.9, 0, -7], "keys": [{"t": round(d * q / 6, 3), "pos": [1.0, 0.7 * (q % 2), -7.5 + 1.75 * q], "rot": [8, 0, 7 * (-1) ** q]} for q in range(7)]})
            s["actors"] = [actor("kai", "kai", [-0.7, 0, -1], 0, poses=[{"t": 0, "pose": "run_over"}], faces=[{"t": 0, "face": "cheering"}, {"t": 0.42, "face": "huge_shock"}],
                                 move=[{"t": 0, "pos": [-0.9, 0, -1]}, {"t": d, "pos": [-0.9, 0, 9.5]}], look=[{"t": 0, "yaw": 0, "pitch": -8}, {"t": 0.4, "yaw": 0, "pitch": -8}, {"t": 0.52, "yaw": 34, "pitch": -8}]),
                           actor("mia", "mia", [2.4, 0, -4], 0, poses=[{"t": 0, "pose": "run"}, {"t": 0.4, "pose": "jump", "blend": 0.12}], faces=[{"t": 0, "face": "fired_up"}, {"t": 0.4, "face": "evil_grin"}],
                                 move=[{"t": 0, "pos": [2.9, 0, -4]}, {"t": 0.4, "pos": [2.5, 0, 3.4]}, {"t": 0.6, "pos": [1.8, 1.6, 7.0]}, {"t": d, "pos": [1.2, 1.9, 9.3]}], look=[{"t": 0, "yaw": -8, "pitch": -6}])]
            c["keys"] = [lit(0, [0.7, 3.4, 11.4], [0.7, 4.5, -1], 46), lit(d, [0.6, 3.4, 21.4], [0.5, 4.5, 9.4], 46)]
            c["shake"] = [{"t": 0, "amp": 0.10, "dur": d}, {"t": 0.42, "amp": 0.25, "dur": 0.3}]
            s["lights"] += [red([-5, 6, 6], 0, dur=d), red([5, 6, 6], 0.5, dur=d)]; s["qc"] = {"main": "kai", "ignore": ["body_overlap", "actor_overlap"]}
        elif k == "sa02":  # she has it, he face-plants
            s["props"] = arena_props([egg(hold="mia.Torso", grip=[0, 0.35, 1.75], gripRot=[0, 0, 0], size=0.85)] + sirens((-5, 0, 6), (5, 0, 6), (-5, 0, 13), (5, 0, 13), (-5, 0, 20), (5, 0, 20)))
            s["actors"] = [actor("mia", "mia", [0.8, 0, 8], 0, poses=[{"t": 0, "pose": "run_over"}], faces=[{"t": 0, "face": "squint_laugh"}],
                                 move=[{"t": 0, "pos": [1.0, 0, 7.5]}, {"t": d, "pos": [1.0, 0, 7.5 + min(10.5 * d, 13.5)]}], look=[{"t": 0, "yaw": -6, "pitch": -8}]),
                           actor("kai", "kai", [-2.0, 0, 6.5], 0, poses=[{"t": 0, "pose": "fall"}, {"t": 0.3, "pose": "dive", "blend": 0.12}], faces=[{"t": 0, "face": "huge_shock"}],
                                 move=[{"t": 0, "pos": [-3.5, 0.8, 6.0]}, {"t": 0.35, "pos": [-3.5, 0.0, 8.8]}, {"t": d, "pos": [-3.5, 0.0, 9.6], "stop": True}], look=[{"t": 0, "yaw": 0, "pitch": -30}])]
            c["keys"] = [lit(0, [0.0, 3.4, 19.4], [0.0, 4.2, 7.5], 46), lit(d, [0.3, 3.4, 18.6 + min(10.5 * d, 13.5)], [0.4, 4.2, 7.5 + min(10.5 * d, 13.5)], 46)]
            c["shake"] = [{"t": 0, "amp": 0.10, "dur": d}, {"t": 0.32, "amp": 0.2, "dur": 0.3}]
            s["lights"] += [red([-5, 6, 14], 0, dur=d), red([5, 6, 20], 0.5, dur=d)]; s["qc"]["ignore"] = ["feet_floor", "feet_sink"]
        elif k == "sa03":  # the girls, egg in her arms, laughing at him
            s["props"] = arena_props([egg(pos=[1.45, 2.75, 1.5], size=0.72, rot=[0, 0, -8])])
            s["actors"] = [actor("mia", "mia", [1.4, 0, 0], -8, poses=[{"t": 0, "pose": "carry"}], faces=[{"t": 0, "face": "smirk_cool"}, {"t": 0.45, "face": "squint_laugh"}],
                                 look=[{"t": 0, "yaw": 0, "pitch": -4, "roll": 0}, {"t": 0.4, "yaw": -10, "pitch": -8, "roll": 8}]),
                           actor("nova", "nova", [-1.7, 0, -2.0], 14, poses=[{"t": 0, "pose": "point"}], faces=[{"t": 0, "face": "squint_laugh"}], phase=0.3),
                           actor("g3", "mia_winter", [4.4, 0, -2.2], -14, poses=[{"t": 0, "pose": "clap"}], faces=[{"t": 0, "face": "cheering"}], phase=0.7)]
            c["keys"] = [cam("mia.Head", 0, 10.2, yaw=-6, pitch=3, fov=34, off=(-0.1, -0.7, 0)), cam("mia.Head", d, 8.6, yaw=-2, pitch=3, fov=34, off=(0, -0.6, 0))]
            s["lights"].append(eggl([1.4, 3.2, 3.2]))
        elif k == "sa04":  # the boys
            s["props"] = arena_props()
            s["actors"] = [actor("kai", "kai", [-1.4, 0, 0], 8, poses=[{"t": 0, "pose": "cross_arms"}, {"t": 0.34, "pose": "point", "blend": 0.13}], faces=[{"t": 0, "face": "chill_smirk"}, {"t": 0.34, "face": "evil_grin"}],
                                 look=[{"t": 0, "yaw": 0, "pitch": -4}, {"t": 0.35, "yaw": 6, "pitch": -4, "roll": -8}]),
                           actor("theo", "theo", [-4.6, 0, -2.0], 14, poses=[{"t": 0, "pose": "cheer_one"}], faces=[{"t": 0, "face": "squint_laugh"}], phase=0.5),
                           actor("zack", "zack", [1.7, 0, -2.0], -14, poses=[{"t": 0, "pose": "fists_pump"}], faces=[{"t": 0, "face": "squint_laugh"}], phase=0.2)]
            c["keys"] = [cam("kai.Head", 0, 10.0, yaw=8, pitch=3, fov=34, off=(0, -0.7, 0)), cam("kai.Head", d, 8.2, yaw=4, pitch=3, fov=34, off=(0, -0.5, 0))]; s["qc"]["main"] = "kai"
        elif k == "sa05":  # she tiptoes off with an egg
            a, b = (4.6, -4.4), (0.6, -0.4); L = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); yaw = math.degrees(math.atan2(*u))
            pts = [round(q * d / 6, 3) for q in range(7)]
            at = lambda t: (a[0] + (b[0] - a[0]) * t / d, a[1] + (b[1] - a[1]) * t / d)
            s["props"] = arena_props([{"id": "ped", "asset": "bvg/pedestal", "pos": [6.6, 0, -6.2]},
                                      egg(hold="mia.Torso", grip=[0, 0.3, 1.65], gripRot=[0, 0, 0], size=0.78)])
            s["actors"] = [actor("mia", "mia", [a[0], 0, a[1]], yaw, poses=[{"t": 0, "pose": "sneak"}], faces=[{"t": 0, "face": "sweat_nervous"}, {"t": d * 0.62, "face": "evil_grin"}],
                                 move=[{"t": 0, "pos": [a[0], 0, a[1]], "rotY": yaw}, {"t": d, "pos": [b[0], 0, b[1]], "rotY": yaw}],
                                 look=[{"t": 0, "yaw": 0, "pitch": -4}, {"t": 0.3, "yaw": 48, "pitch": -4}, {"t": 0.75, "yaw": 48, "pitch": -4}, {"t": 0.95, "yaw": 20, "pitch": -4}])]
            c["keys"] = [lit(0, [1.6, 4.0, 9.2], [3.9, 3.3, -3.8], 42), lit(d, [-0.4, 3.8, 11.6], [0.3, 3.2, -0.6], 42)]
            s["lights"].append(eggl([2, 4.5, 1.5], 26))
        elif k == "sa06":  # CAUGHT: the cage slams down, the alarms go red
            hit = w(23) + 0.05
            s["props"] = arena_props([egg(hold="mia.Torso", grip=[0, 0.3, 1.65], gripRot=[0, 0, 0], size=0.78), {"id": "cage", "asset": "bvg/cage", "size": 0.92, "pos": [0.6, 14, 0], "keys": [{"t": 0, "pos": [0.6, 15, 0]}, {"t": hit - 0.2, "pos": [0.6, 13, 0]}, {"t": hit, "pos": [0.6, 0, 0], "ease": "inQuad"}, {"t": hit + 0.07, "pos": [0.6, 0.35, 0]}, {"t": hit + 0.14, "pos": [0.6, 0, 0]}, {"t": 9, "pos": [0.6, 0, 0]}]}] + sirens((-6.6, 0, -4), (5.8, 0, -4)))
            s["props"].append({"id": "guard", "asset": "bvg/monster", "size": 1.35, "pos": [-3.6, 0, -1.6], "keys": [{"t": 0, "pos": [-3.6, -12, -1.6], "rot": [0, 26, 0]}, {"t": hit - 0.12, "pos": [-3.6, -12, -1.6], "rot": [0, 26, 0]}, {"t": hit + 0.08, "pos": [-3.6, 0.7, -1.6], "rot": [6, 26, 0], "ease": "outCubic"}, {"t": hit + 0.2, "pos": [-3.6, 0, -1.6], "rot": [0, 26, 5]}, {"t": 9, "pos": [-3.6, 0, -1.6], "rot": [0, 26, -5]}]})
            s["actors"] = [actor("mia", "mia", [0.6, 0, 0], 0, poses=[{"t": 0, "pose": "carry"}], faces=[{"t": 0, "face": "evil_grin"}, {"t": hit - 0.06, "face": "huge_shock", "lift": 1}], look=[{"t": 0, "yaw": 0, "pitch": -2}, {"t": hit - 0.05, "yaw": 0, "pitch": -12}])]
            c["keys"] = [lit(0, [-0.6, 4.6, 18.6], [-0.7, 3.9, 0], 46), lit(d, [-0.6, 4.4, 17.0], [-0.7, 3.9, 0], 46)]
            c["shake"] = [{"t": hit, "amp": 0.38, "dur": 0.45}]
            s["lights"] += [red([-4, 7, 4], 0, 150, d), red([5, 7, 4], 0.5, 150, d)]
            s["bursts"] = [{"t": hit, "pos": [0.6, 0.4, 2.4], "color": "#ffffff", "n": 40, "size": 0.4, "spread": 5, "life": 0.5}]; s["qc"]["ignore"] = ["actor_in_geometry", "prop_overlap", "body_prop"]
        elif k == "sa07":  # both grab the same egg, nose to nose
            sw = [(0, 0), (0.2, 0.35), (0.4, -0.35), (0.6, 0.3), (d, -0.1)]
            mv = lambda x, r: [{"t": t, "pos": [round(x + o, 3), 0, 0], "rotY": r} for t, o in sw]
            s["props"] = arena_props([egg(size=0.8, keys=[{"t": t, "pos": [o, 3.05, 0.25], "rot": [0, 0, round(-o * 40)]} for t, o in sw])])
            s["actors"] = [actor("kai", "kai", [-2.35, 0, 0], 78, poses=[{"t": 0, "pose": "grab_front"}], faces=[{"t": 0, "face": "gritted"}], move=mv(-2.35, 78), look=[{"t": 0, "yaw": -32, "pitch": 0}]),
                           actor("mia", "mia", [2.35, 0, 0], -78, poses=[{"t": 0, "pose": "grab_front"}], faces=[{"t": 0, "face": "rage"}], move=mv(2.35, -78), look=[{"t": 0, "yaw": 32, "pitch": 0}])]
            c["keys"] = [lit(0, [0, 4.4, 14.6], [0, 3.8, 0], 42), lit(d, [0, 4.4, 13.0], [0, 3.9, 0], 42)]
            c["shake"] = [{"t": 0, "amp": 0.16, "dur": d}]; s["lights"].append(eggl([0, 3.6, 2.6], 30)); s["qc"]["ignore"] = ["feet_slide", "body_overlap"]
        elif k == "sa08":  # the two teams charge
            s["props"] = arena_props([{"id": "ped", "asset": "bvg/pedestal", "pos": [0, 0, 0.6]}, egg(pos=[0, 3.45, 0.6])] + sirens((-11, 0, -8), (11, 0, -8)))
            s["actors"] = []
            for j, (b, g, z) in enumerate([("kai", "mia", 1.6), ("theo", "nova", -1.2), ("zack", "mia_winter", -3.9), ("leo", "nova_royal", -5.7)]):
                for who, S in ((b, -1), (g, 1)):
                    x0, x1 = 5.0 + j * 0.9, 2.6 + j * 0.9
                    s["actors"].append(actor(who, who, [S * x0, 0, z], -S * 70, poses=[{"t": 0, "pose": "run"}], faces=[{"t": 0, "face": ["fired_up", "shouting", "rage", "fired_up"][j]}], phase=round(rng.random(), 2),
                                             move=[{"t": 0, "pos": [S * x0, 0, z], "rotY": -S * 70}, {"t": d, "pos": [S * x1, 0, z], "rotY": -S * 70}], look=[{"t": 0, "yaw": S * 26, "pitch": 0}]))
            c["keys"] = [lit(0, [0, 6.0, 21.0], [0, 4.0, -1], 50), lit(d, [0, 5.4, 17.5], [0, 3.8, -1], 50)]
            c["shake"] = [{"t": 0, "amp": 0.14, "dur": d}]; s["lights"] += [eggl([0, 4.5, 3.4], 34)]; s["qc"]["ignore"] = ["body_overlap"]
        elif k == "sa09":  # back to back under the VS sign, push in
            s["props"] = arena_props()
            s["actors"] = [actor("kai", "kai", [-2.5, 0, 0], -28, poses=[{"t": 0, "pose": "cross_arms"}], faces=[{"t": 0, "face": "fired_up"}, {"t": w(32), "face": "rage"}], look=[{"t": 0, "yaw": 24, "pitch": 0}]),
                           actor("mia", "mia", [2.5, 0, 0], 28, poses=[{"t": 0, "pose": "cross_arms"}], faces=[{"t": 0, "face": "smirk_cool"}, {"t": w(32), "face": "rage"}], look=[{"t": 0, "yaw": -24, "pitch": 0}])]
            c["keys"] = [lit(0, [0, 3.4, 20.0], [0, 5.2, 0], 42), lit(d, [0, 3.8, 15.4], [0, 4.6, 0], 42)]
            c["shake"] = [{"t": w(32), "amp": 0.22, "dur": 0.4}]
            s["bursts"] = [{"t": w(32), "pos": [x, 5, -2], "color": col, "n": 50, "size": 0.45, "spread": 7, "life": 0.9} for x, col in ((-4, "#3f86ff"), (4, "#ff4fae"))]
        elif k in ("sa10", "sa11"):
            S, who, wd = (-1, "kai", 34) if k == "sa10" else (1, "mia", 40)
            pr = w(wd); s["props"], s["actors"] = desk(who, S, pr, d); s["qc"] = {"main": "hero", "ignore": ["prop_overlap", "body_prop"]}
            c["keys"] = [lit(0, [S * 1.2, 7.0, 17.0], [0, 3.0, 0], 42), lit(pr, [S * 0.6, 6.6, 15.4], [0, 3.0, 0], 42), lit(d, [-S * 0.6, 6.0, 13.8], [0, 3.0, 0], 42)]
            c["shake"] = [{"t": pr + 0.03, "amp": 0.3, "dur": 0.35}]
            s["bursts"] = [{"t": pr + 0.04, "pos": [0, 3.6, 2.0], "color": "#3f86ff" if S < 0 else "#ff4fae", "n": 50, "size": 0.45, "spread": 6, "life": 0.8}]
        elif k == "sa12":  # the meters race
            def fk(x, hs): return {"pos": [x, 1, SIGN_Z + 1.2], "keys": [{"t": round(d * q / (len(hs) - 1), 3), "pos": [x, h, SIGN_Z + 1.2]} for q, h in enumerate(hs)]}
            s["props"] = arena_props(fills=(fk(-3.9, [1, 4.2, 4.6, 8.4]), fk(3.9, [1, 2.4, 6.8, 8.4])))
            s["actors"] = [actor("kai", "kai", [-3.4, 0, -3.0], 16, poses=[{"t": 0, "pose": "fists_pump"}], faces=[{"t": 0, "face": "shouting"}], look=[{"t": 0, "yaw": 0, "pitch": -4}]),
                           actor("mia", "mia", [3.4, 0, -3.0], -16, poses=[{"t": 0, "pose": "cheer"}], faces=[{"t": 0, "face": "shouting"}], look=[{"t": 0, "yaw": 0, "pitch": -4}], phase=0.5)]
            c["keys"] = [lit(0, [0, 6.4, 14.5], [0, 7.0, -6], 56), lit(d, [0, 6.6, 12.0], [0, 7.2, -6], 56)]
        elif k == "sa13":  # both mash the buttons
            dz, dy = 1.4, 2.89; step = 0.26
            def mash(x, ph):
                ks, t = [{"t": 0, "pos": [x, dy, dz]}], 0.1 + ph
                while t < d + 0.3:
                    ks += [{"t": round(t, 3), "pos": [x, dy, dz]}, {"t": round(t + 0.05, 3), "pos": [x, dy - 0.22, dz]}, {"t": round(t + 0.13, 3), "pos": [x, dy, dz]}]; t += step
                return ks
            s["props"] = arena_props([{"id": "desk", "asset": "bvg/btn_desk", "pos": [0, 0, dz], "size": 0.7}, {"id": "like", "asset": "bvg/btn_like", "size": 0.7, "pos": [-1.54, dy, dz], "keys": mash(-1.54, 0)},
                                      {"id": "sub", "asset": "bvg/btn_pink", "size": 0.7, "pos": [1.54, dy, dz], "keys": mash(1.54, 0.13)}])
            def slam(ph, arm):
                ks, t, up = [{"t": 0, "pose": "point_up" if arm == "slam_r" else "finger_up"}], 0.1 + ph, "point_up" if arm == "slam_r" else "finger_up"
                while t < d: ks += [{"t": round(t, 3), "pose": arm, "blend": 0.06}, {"t": round(t + 0.13, 3), "pose": "cheer_one", "blend": 0.08}]; t += step * 2
                return ks
            s["actors"] = [actor("kai", "kai", [-1.9, 0, -0.5], 4, poses=slam(0, "slam_r"), faces=[{"t": 0, "face": "rage"}], look=[{"t": 0, "yaw": 0, "pitch": 6}]),
                           actor("mia", "mia", [1.9, 0, -0.5], -4, poses=slam(0.13, "slam_r"), faces=[{"t": 0, "face": "fired_up"}], look=[{"t": 0, "yaw": 0, "pitch": 6}])]
            c["keys"] = [lit(0, [0, 7.6, 16.6], [0, 3.4, 0], 42), lit(d, [0, 7.0, 13.8], [0, 3.3, 0], 42)]; c["shake"] = [{"t": 0.1, "amp": 0.14, "dur": d}]
            s["bursts"] = [{"t": round(0.12 + 0.13 * q, 2), "pos": [-1.54 if q % 2 == 0 else 1.54, 3.5, 1.6], "color": "#3f86ff" if q % 2 == 0 else "#ff4fae", "n": 14, "size": 0.4, "spread": 4, "life": 0.6} for q in range(9)]
            s["qc"] = {"main": "mia", "ignore": ["prop_overlap", "body_prop"]}
        elif k in ("sa14", "sa15"):  # the loser at the microphone (one of each: nobody has lost yet)
            who = "kai" if k == "sa14" else "mia"; S = -1 if who == "kai" else 1
            s["props"] = arena_props([{"id": "stage", "asset": "bvg/loser_stage", "pos": [0, 0, 0]}, {"id": "mic", "asset": "bvg/mic", "pos": [S * -0.75, 0.6, 1.5], "size": 1.0}], sign=False)
            s["actors"] = [actor("hero", who, [0, 0.6, 0], 0, poses=[{"t": 0, "pose": "sad" if who == "kai" else "shrug_sad"}], faces=[{"t": 0, "face": "sweat_nervous"}, {"t": d * 0.55, "face": "gritted"}],
                                 look=[{"t": 0, "yaw": -S * 22, "pitch": 6}, {"t": 0.35, "yaw": S * 14, "pitch": 4}, {"t": 0.8, "yaw": -S * 10, "pitch": 10}])]
            c["keys"] = [cam("hero.Head", 0, 13.2, yaw=S * 8, pitch=0, fov=40, off=(0, 0.2, 0)), cam("hero.Head", d, 10.2, yaw=S * 3, pitch=1, fov=40, off=(0, 0.1, 0))]
            s["lights"] += [{"pos": [0, 11, 5], "color": "#ffffff", "intensity": 60, "dist": 24}]; s["qc"] = {"main": "hero", "ignore": ["feet_floor", "feet_sink", "prop_overlap"]}
        elif k == "sa16":  # 0 : 0
            z = -6.5
            s["props"] = arena_props([{"id": "sb", "asset": "bvg/score_b", "pos": [-3.3, 5.0, z]}, {"id": "sg", "asset": "bvg/score_g", "pos": [3.3, 5.0, z]}], sign=False)
            s["actors"] = [actor("kai", "kai", [-2.4, 0, -1.6], 150, poses=[{"t": 0, "pose": "hands_hips"}], faces=[{"t": 0, "face": "skeptical"}, {"t": 0.6, "face": "fired_up"}], move=[{"t": 0, "pos": [-2.4, 0, -1.6], "rotY": 150}, {"t": 0.45, "pos": [-2.4, 0, -1.6], "rotY": 150}, {"t": 0.75, "pos": [-2.4, 0, -1.6], "rotY": 14}, {"t": d, "pos": [-2.4, 0, -1.6], "rotY": 14}]),
                           actor("mia", "mia", [2.4, 0, -1.6], -150, poses=[{"t": 0, "pose": "hands_hips"}], faces=[{"t": 0, "face": "skeptical"}, {"t": 0.6, "face": "fired_up"}], move=[{"t": 0, "pos": [2.4, 0, -1.6], "rotY": -150}, {"t": 0.45, "pos": [2.4, 0, -1.6], "rotY": -150}, {"t": 0.75, "pos": [2.4, 0, -1.6], "rotY": -14}, {"t": d, "pos": [2.4, 0, -1.6], "rotY": -14}])]
            c["keys"] = [lit(0, [0, 5.6, 17.6], [0, 7.4, -5], 52), lit(d, [0, 5.6, 15.2], [0, 7.2, -5], 52)]; c["shake"] = [{"t": w(72), "amp": 0.14, "dur": 0.3}, {"t": w(74), "amp": 0.18, "dur": 0.3}]
            s["qc"]["ignore"] = ["face_back"]
        else:  # who's better? both point at YOU, the egg drops in between -> the chase starts again
            drop = 0.62
            s["props"] = arena_props([egg(size=0.9, pos=[0, 14, 1.6], keys=[{"t": 0, "pos": [0, 15, 1.6], "rot": [0, 0, 0]}, {"t": drop - 0.3, "pos": [0, 12, 1.6], "rot": [0, 0, 0]}, {"t": drop, "pos": [0, 1.1, 1.6], "rot": [0, 0, 10], "ease": "inQuad"},
                                                {"t": drop + 0.2, "pos": [0, 2.9, 1.6], "rot": [0, 0, -14], "ease": "outQuad"}, {"t": drop + 0.42, "pos": [0, 1.2, 1.6], "rot": [0, 0, 6], "ease": "inQuad"}, {"t": 9, "pos": [0, 1.2, 1.6], "rot": [0, 0, 6]}])])
            s["actors"] = [actor("kai", "kai", [-2.7, 0, 0], 8, poses=[{"t": 0, "pose": "point"}, {"t": drop, "pose": "recoil", "blend": 0.12}, {"t": drop + 0.3, "pose": "reach_down", "blend": 0.14}], faces=[{"t": 0, "face": "fired_up"}, {"t": drop, "face": "huge_shock"}, {"t": drop + 0.28, "face": "evil_grin"}], look=[{"t": 0, "yaw": 0, "pitch": -4}, {"t": drop + 0.05, "yaw": 26, "pitch": 14}]),
                           actor("mia", "mia", [2.7, 0, 0], -8, poses=[{"t": 0, "pose": "point"}, {"t": drop, "pose": "recoil", "blend": 0.12}, {"t": drop + 0.3, "pose": "reach_down", "blend": 0.14}], faces=[{"t": 0, "face": "fired_up"}, {"t": drop, "face": "huge_shock"}, {"t": drop + 0.28, "face": "evil_grin"}], look=[{"t": 0, "yaw": 0, "pitch": -4}, {"t": drop + 0.05, "yaw": -26, "pitch": 14}])]
            c["keys"] = [lit(0, [0, 4.8, 18.4], [0, 4.0, 0], 42), lit(d, [0, 4.6, 16.6], [0, 3.7, 0], 42)]; c["shake"] = [{"t": drop, "amp": 0.24, "dur": 0.35}]
            s["lights"].append(eggl([0, 4, 4.2], 26))
        c.setdefault("focus", f"{s['qc']['main']}.Head"); c["focusRange"] = 5.0; c["bokeh"] = 1.4
        out.append(s)
    return out


if __name__ == "__main__":
    od = os.path.join(ROOT, "shots", "settle"); os.makedirs(od, exist_ok=True)
    ss = build()
    for s in ss: json.dump(s, open(f"{od}/{s['name']}.json", "w"), indent=1)
    json.dump({"end": END, "shots": [{"file": s["name"] + ".mp4", "t0": s["t_start"], "frames": round(s["duration"] * FPS)} for s in ss]}, open(os.path.join(ROOT, "shots", "edit_settle.json"), "w"), indent=1)
    print(len(ss), sum(round(s["duration"] * FPS) for s in ss)); print(*[f"{s['name']}:{round(s['duration']*FPS)}" for s in ss])
