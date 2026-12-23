import math
#!/usr/bin/env python3
"""Effects + weight test: a rock titan lands, then punches through a brick wall. python3 shots/bvg_src/make_titan_test.py"""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); W = json.load(open(os.path.join(R, "shots/chicken/ch15_every_video.json")))["actors"][0]
STRIP = "^(Bunt|Flag|Pennant|String|Rope|Bench|BigDoor|Garland|Gate|Belfry|Clock|Vous|BellYoke|FarBld)"
SC = 2.3; wear = dict(W["wear"], skin="#565d6b", hair="#565d6b", hairTip="#565d6b", acc="#565d6b", acc2="#565d6b", top={"style": "tee", "color": "#565d6b", "trim": "#565d6b"}, pants={"style": "slacks", "color": "#565d6b"}, shoes={k: "#565d6b" for k in ("color", "sole", "toe", "stripe", "lace")})
parts = lambda a: [{"id": f"{a}_{i}", "asset": f"titan/{n}", "free": True, "hold": f"{a}.{l}", "grip": g, "gripRot": [0, 0, 0], "size": z} for i, (n, l, g, z) in enumerate([("head", "Head", [0, 0.58, -0.05], 1.08), ("torso", "Torso", [0, 0, 0], 1), ("arm", "LeftArm", [0.3, 0, 0], 1), ("arm", "RightArm", [-0.3, 0, 0], 1), ("leg", "LeftLeg", [0.12, -1, 0], 1), ("leg", "RightLeg", [-0.12, -1, 0], 1)])]
titan = lambda anim, pos, rot: dict(W, id="titan", wear=wear, scale=SC, rigOnly=True, breath=1.2, legLen=3, pos=pos, rotY=rot, idle=0, blink=False, hairMotion=False, shadow=False, poses=[{"t": 0, "pose": "stand"}], faces=[{"t": 0, "face": "neutral"}], look=[{"t": 0, "yaw": 0, "pitch": 0}], move=[{"t": 0, "pos": pos, "rotY": rot}], anim=up(anim))
def up(an): return [dict(k, pos=[k["pos"][0], k["pos"][1] + SC, k["pos"][2]]) for k in an]  # the armour legs are one unit longer
def kid(anim, pos, rot, face): k = dict(W, id="kai", pos=pos, rotY=rot, poses=[{"t": 0, "pose": "stand"}], faces=face, look=[{"t": 0, "yaw": 0, "pitch": 0}], anim=anim); k.pop("move", None); k["suit"] = True; return k
K = lambda t, ease="io", **k: dict(t=t, ease=ease, **k)
def suit(a, look):  # the worn kit for one actor
    return [{"id": f"{a}_{i}", "asset": f"hero/{look}_{n}", "free": True, "hold": f"{a}.{l}", "grip": g, "gripRot": [0, r, 0], "size": 1} for i, (n, l, g, r) in enumerate([("hair", "Head", [0, .6, 0], 0), ("torso", "Torso", [0, 0, 0], 0), ("arm", "LeftArm", [-.13, -.45, 0], 0), ("arm", "RightArm", [.13, -.45, 0], 0), ("leg", "LeftLeg", [0, -.9, 0], 0), ("leg", "RightLeg", [0, -.9, 0], 0)])]
RUN = [{"seed": 4 + i, "n": n, "x": x, "z": z, "dir": d, "umbrella": 0, "palette": "fair", "speed": [8, 10.5], "jitter": 2.2, "poses": ["cheer", "stand"], "face": "huge_shock"} for i, (n, x, z, d) in enumerate([(5, -9.6, [-34, 10], -1), (5, 9.6, [-40, -4], -1), (3, 4.6, [-50, -12], -1), (3, -4.6, [-50, -12], -1)])]
def shot(name, dur, props, actors, cam, imp): json.dump({"name": name, "duration": dur, "fps": 60, "size": [1080, 1920], "set": "titan/city", "light": "city_day", "ground": False, "dress": False, "saturation": 0.14, "props": props, "actors": actors, "walkers": RUN, "impacts": imp, "camera": dict(cam, handheld=0.12, bokeh=0)}, open(os.path.join(R, "shots/titan", name + ".json"), "w"), indent=1)
STAND = dict(Torso=[4, 0, 0], LeftArm=[-6, 0, 14], RightArm=[-6, 0, -14], LeftLeg=[0, 0, 9], RightLeg=[0, 0, -9], Head=[0, 0, 0], hip=0.08)
CR = dict(Torso=[20, 0, 0], LeftArm=[-18, 0, 46], RightArm=[-18, 0, -46], LeftLeg=[-14, 0, 20], RightLeg=[10, 0, -20], Head=[-20, 0, 0], hip=0.9)
AIR = dict(Torso=[-6, 0, 0], LeftArm=[-150, 0, 34], RightArm=[-150, 0, -34], LeftLeg=[-26, 0, 14], RightLeg=[8, 0, -14], Head=[10, 0, 0], hip=0.0)
# 1. the landing: falls fast, one squashed frame block, holds the crouch, then rises with a small overshoot
Z = 2.0; L = 0.5
a = [K(0, pos=[0, 34, Z], rotY=0, **AIR), K(L, "in", pos=[0, 0, Z], rotY=0, **dict(AIR, Torso=[8, 0, 0], hip=.15)), K(L + .07, "out", pos=[0, 0, Z], rotY=0, **CR), K(L + .42, "io", pos=[0, 0, Z], rotY=0, **dict(CR, hip=.85, Torso=[17, 0, 0])),
     K(L + .95, "back", pos=[0, 0, Z], rotY=0, **dict(STAND, Head=[14, 0, 0])), K(2.2, "io", pos=[0, 0, Z], rotY=0, **dict(STAND, Torso=[7, 0, 0], Head=[17, 0, 0]))]
kp, S0 = [-1.9, 0, 12.5], dict(Torso=[0, 0, 0], LeftArm=[-4, 0, 1], RightArm=[-4, 0, -1], LeftLeg=[0, 0, 0], RightLeg=[0, 0, 0], Head=[-16, 0, 0], hip=0)
b = [K(0, pos=kp, rotY=172, **S0), K(L, pos=kp, rotY=172, **dict(S0, Head=[-6, 0, 0])), K(L + .16, "out", pos=[kp[0], 1.5, kp[2] + .5], rotY=172, **dict(S0, LeftArm=[-140, 0, 40], RightArm=[-140, 0, -40], LeftLeg=[-26, 0, 8], RightLeg=[14, 0, -8], Torso=[-8, 0, 0])),
     K(L + .36, "in", pos=[kp[0], 0, kp[2] + .9], rotY=172, **dict(S0, LeftArm=[-90, 0, 40], RightArm=[-90, 0, -40], Torso=[4, 0, 0], hip=.1)), K(L + .44, "out", pos=[kp[0], 0, kp[2] + .9], rotY=172, **dict(S0, LeftArm=[-50, 0, 26], RightArm=[-50, 0, -26], Torso=[10, 0, 0], hip=.45)), K(L + .75, "back", pos=[kp[0], 0, kp[2] + .9], rotY=172, **dict(S0, Head=[-22, 0, 0], Torso=[-7, 0, 0]))]
shot("tt1_land", 1.9, parts("titan") + suit("kai", "storm"), [titan(a, [0, 0, Z], 0), kid(b, kp, 172, [{"t": 0, "face": "huge_shock"}])],
     {"keys": [{"t": 0, "pos": [.8, 2.2, 27], "target": [0, 7.6, 2], "fov": 50}, {"t": 1.9, "pos": [.2, 2.5, 25.4], "target": [0, 7.0, 2], "fov": 50, "ease": "inOutSine"}]},
     [dict(t=L, kind="stomp", pos=[0, .5, Z + 1.5], size=2.1, colors=["#b9a78c", "#d3c2a4", "#8f806a"], dust="#fffaf0", seed=3, spread=[6, .3, 4], shake=.55)])
# 2. the punch: long wind-up, a 5-frame strike, the wall bursts away from the fist, the body follows through and settles
TX, TZ = -5.6, 0; P = .62; WP = [3.9, 0, 0]
G0 = dict(STAND, Torso=[2, 0, 0]); WU = dict(Torso=[-8, -48, 0], LeftArm=[-62, 0, 18], RightArm=[46, 0, -34], LeftLeg=[-22, 0, 10], RightLeg=[20, 0, -12], Head=[4, 44, 0], hip=.42)
HIT = dict(Torso=[16, 20, 0], LeftArm=[34, 0, 32], RightArm=[-104, 0, 4], LeftLeg=[-34, 0, 10], RightLeg=[30, 0, -10], Head=[-12, -14, 0], hip=.5)
c = [K(0, pos=[TX - 1, 0, TZ], rotY=90, **G0), K(.36, "out", pos=[TX - 2, 0, TZ], rotY=90, **WU), K(.52, "io", pos=[TX - 2.2, 0, TZ], rotY=90, **dict(WU, Torso=[-10, -53, 0], hip=.5)), K(P, "slam", pos=[TX + 2.0, 0, TZ], rotY=90, **HIT),
     K(P + .12, "out", pos=[TX + 2.6, 0, TZ], rotY=90, **dict(HIT, Torso=[20, 27, 0], hip=.62)), K(P + .5, "io", pos=[TX + 2.7, 0, TZ], rotY=90, **dict(HIT, Torso=[18, 24, 0], hip=.58)), K(P + 1.1, "back", pos=[TX + 2.4, 0, TZ], rotY=90, **dict(STAND, Head=[0, -30, 0]))]
TC = [5.0, 0, 0]; HID = [TC[0], -60, 0]; F = P + .02  # tower: base stays, middle bursts, the top tips towards the camera and crashes
def piece(n, keys): return {"id": n, "asset": "titan/" + n, "size": 1, "pos": keys[0]["pos"], "rot": keys[0]["rot"], "free": True, "keys": keys}
k = lambda t, y, z, rx, rz=0, x=0, **o: dict(t=t, pos=[TC[0] + x, y, z], rot=[rx, 0, rz], ease="linear", **o)
top = [k(0, 7.5, 0, 0), k(P, 7.5, 0, 0)]; LAND = P + .92
for i in range(1, 23): u = i / 22; top.append(k(P + (LAND - P) * u, 7.5 - 4.7 * u ** 2.4, 5.0 * u ** 1.4, 46 * u ** 1.6, -74 * u ** 1.7, 1.2 * u))
top += [k(LAND + .1, 3.15, 5.3, 43, -78, 1.35), k(LAND + .2, 2.8, 5.5, 46, -82, 1.4), k(9, 2.8, 5.5, 46, -82, 1.4)]
tower = [piece("tower_base", [k(0, 0, 0, 0), k(9, 0, 0, 0)]), piece("tower_mid", [k(0, 0, 0, 0), k(P - .001, 0, 0, 0), dict(k(P, 0, 0, 0), pos=HID, cut=True), dict(k(9, 0, 0, 0), pos=HID)]), piece("tower_top", top)]
br = ["#c96a4a", "#c96a4a", "#d8a35c", "#8f5a4c", "#fbf6ea"]
shot("tt2_smash", 2.5, parts("titan") + suit("kai", "storm") + tower, [titan(c, [TX, 0, TZ], 90), kid([K(0, pos=[2.6, 0, 15], rotY=168, **S0), K(P, pos=[2.6, 0, 15], rotY=168, **dict(S0, Head=[-10, 0, 0])), K(P + .14, "out", pos=[2.4, 0, 15.2], rotY=168, **dict(S0, LeftArm=[-168, 0, 16], RightArm=[-168, 0, -16], Torso=[16, 0, 0], Head=[10, 0, 0], hip=.4)), K(LAND, pos=[1.9, 0, 15.6], rotY=168, **dict(S0, LeftArm=[-165, 0, 16], RightArm=[-165, 0, -16], Torso=[14, 0, 0], Head=[4, 0, 0], hip=.35)), K(LAND + .16, "out", pos=[1.0, .9, 16.4], rotY=160, **dict(S0, LeftArm=[-120, 0, 50], RightArm=[-120, 0, -50], LeftLeg=[-30, 0, 8], RightLeg=[16, 0, -8], Torso=[-10, 0, 0])), K(LAND + .36, "in", pos=[.5, 0, 16.9], rotY=160, **dict(S0, LeftArm=[-60, 0, 30], RightArm=[-60, 0, -30], hip=.3)), K(2.5, "back", pos=[.5, 0, 16.9], rotY=160, **dict(S0, Head=[-20, 0, 0]))], [2.6, 0, 15], 168, [{"t": 0, "face": "huge_shock"}])],
     {"keys": [{"t": 0, "pos": [9.4, 2.6, 30], "target": [-.2, 7.6, 0], "fov": 52}, {"t": P, "pos": [9.6, 2.4, 28.6], "target": [.1, 7.4, 0], "fov": 52, "ease": "inOutSine"}, {"t": 2.5, "pos": [9.0, 2.2, 28.0], "target": [1.4, 6.4, 1], "fov": 52, "ease": "inOutSine"}]},
     [dict(t=P, kind="smash", pos=[4.0, 5.6, .8], size=1.9, shape="brick", colors=br, chunks=130, chunkSize=.72, dust="#fff4e6", seed=5, spread=[2.2, 3.4, 4.4], dir=[.9, .3, .55], power=1.0), dict(t=P + .02, kind="step", pos=[TX + 4, 0, 2.5], size=2.2, dust="#fffaf0", seed=8, colors=["#b9a78c"], shake=0),
      dict(t=LAND, kind="stomp", pos=[7.0, .4, 6.4], size=2.4, colors=["#c96a4a", "#3f8088", "#fbf6ea", "#d8a35c"], shape="brick", chunks=44, chunkSize=.7, dust="#fff4e6", dustN=44, seed=11, spread=[4, .4, 3.5], shake=.6)])

lift = lambda a: dict(a, pos=[a["pos"][0], 6, 13], anim=[dict(k, pos=[k["pos"][0], 6, 13]) for k in a["anim"]])  # second row
# design sheet: both heroes, front and back
P0 = dict(S0, Head=[0, 0, 0]); hero = lambda i, x, r, f, an={}: dict(kid([K(0, pos=[x, 0, 14], rotY=r, **dict(P0, **an))], [x, 0, 14], r, [{"t": 0, "face": f}]), id=i)
shot("hero_sheet", .5, suit("h1", "storm") + suit("h2", "ember"), [hero("h1", -2.1, 12, "smirk", dict(LeftArm=[-6, 0, 0], RightArm=[6, 0, 0])), hero("h2", 2.1, -12, "fired_up", dict(LeftArm=[6, 0, 0], RightArm=[-6, 0, 0]))],
     {"keys": [{"t": 0, "pos": [0, 3.4, 31], "target": [0, 2.7, 14], "fov": 38}]}, [])
# clothing check: close-up turntable (one full turn in 2 s) with the arms and legs swinging through their whole range. Look at EVERY frame of the contact sheet before showing a character
for look in ("storm", "ember"):
    turn = [K(q * .25, "io", pos=[0, 0, 14], rotY=q * 45, **dict(P0, LeftArm=[(-150, -80, 0, 45)[q % 4], 0, 1], RightArm=[(45, 0, -80, -150)[q % 4], 0, -1], LeftLeg=[(-35, 0, 35, 0)[q % 4], 0, 0], RightLeg=[(35, 0, -35, 0)[q % 4], 0, 0], Head=[(0, 14, 0, -14)[q % 4], 0, 0])) for q in range(9)]
    shot(f"turn_{look}", 2.0, suit("kai", look), [kid(turn, [0, 0, 14], 0, [{"t": 0, "face": "smirk"}])], {"keys": [{"t": 0, "pos": [0, 3.9, 25], "target": [0, 2.9, 14], "fov": 34}]}, [])

# the run: weight in every step (contact squash, airborne stretch, lean, counter-swinging arms), sand off each foot, a gust from the titan's stomps, camera racing ahead
ST, N, SPD = .17, 14, 12.5; run, dust = [], []; zk = lambda t: -7 + SPD * t
for q in range(N * 2 + 1):  # even = contact, odd = passing / airborne
    t = q * ST / 2; s = 1 if (q // 2) % 2 == 0 else -1; wob = .35 * math.sin(t * 2.1)
    if q % 2 == 0: k = dict(Torso=[21, 9 * s, -3 * s], LeftArm=[70 * s - 12, 0, 9], RightArm=[-70 * s - 12, 0, -9], LeftLeg=[-46 * s, 0, 1], RightLeg=[46 * s, 0, -1], Head=[-17, -8 * s, 2 * s], hip=.2); y = 0; dust.append(dict(t=round(t, 3), kind="step", pos=[wob - .45 * s, .2, zk(t) + .9], size=.95, dustN=13, chunks=5, colors=["#c9b594", "#a8916f"], dust="#dcc195", dir=[.35, .25, -1], seed=20 + q, shake=.05))
    else: k = dict(Torso=[15, 0, 0], LeftArm=[-14, 0, 15], RightArm=[-14, 0, -15], LeftLeg=[10 * s, 0, 1], RightLeg=[-10 * s, 0, -1], Head=[-12, 0, 0], hip=0); y = .5
    run.append(K(t, "out" if q % 2 else "in", pos=[wob, y, zk(t)], rotY=0, **k))
END = 2.1; TZ0, tw = -30, []
for q in range(6):  # the titan strides behind: one heavy step every .42 s
    t = q * .42; s = 1 if q % 2 else -1; tw.append(K(t, "slam" if q else "io", pos=[4.2, 0, TZ0 + 17 * t], rotY=0, **dict(Torso=[16, 12 * s, 0], LeftArm=[44 * s - 20, 0, 24], RightArm=[-44 * s - 20, 0, -24], LeftLeg=[-32 * s, 0, 5], RightLeg=[32 * s, 0, -5], Head=[2, -8 * s, 0], hip=.35)))
    if q: dust.append(dict(t=round(t, 3), kind="stomp", pos=[4.2 - 2 * s, .4, TZ0 + 17 * t + 2], size=1.7, colors=["#b9a78c", "#d3c2a4", "#8f806a"], dust="#e6d2ae", seed=60 + q, spread=[5, .3, 4], shake=.3))
gusts = [dict(kind="gust", t=.05, dur=2.6, pos=[0, 0, zk(0) - 6], follow=SPD, box=[22, 7, 17], dir=[1, 0, .05], speed=24, color="#dcc195", n=2.6, seed=4, shake=0)]
RUN = [dict(r, x=r["x"] * 1.1) for r in RUN]
shot("run_gust", END, parts("titan") + suit("kai", "storm"), [titan(tw, [4.2, 0, TZ0], 0), kid(run, [0, 0, -7], 0, [{"t": 0, "face": "gasp"}])],
     {"keys": [{"t": 0, "pos": [2.6, 1.5, zk(0) + 9.5], "target": [.5, 4.3, zk(0)], "fov": 52}, {"t": END, "pos": [-1.2, 1.3, zk(END) + 8.2], "target": [.3, 4.0, zk(END)], "fov": 56, "ease": "linear"}]}, dust + gusts)
