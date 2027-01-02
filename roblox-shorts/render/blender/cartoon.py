"""Cartoon acting for the block people: mouths that follow the recorded voice, blinks with half-closed lids, wind-up and overshoot, bouncy walks and runs, cars that lean, brake and roll on turning wheels"""
import json, math
import joints as J, villain_world as VW
X = VW.X
VIS = ("m0", "m1", "m2", "m3", "m4", "ee", "ff", "o1", "o2")
def kinds(*base): return tuple(b + l + "+" + v for b in base for l in ("", "+half", "+blink") for v in VIS)
STY = dict(bounce=dict(half=.74, st=.57, lift=.24, bob=.10, arms=40, elbow=34, toe=34, lean=3), sprint=dict(half=1.02, st=.37, lift=.52, bob=.12, arms=60, elbow=86, toe=46, lean=14), stagger=dict(half=.42, st=.62, lift=.12, bob=.05, arms=10, elbow=20, toe=14, lean=7))
def ease(u): u = max(0.0, min(1.0, u)); return u * u * u * (u * (6 * u - 15) + 10)
def e_(t, a, b): return ease((t - a) / (b - a))
def spring(t, t0, d=.30, over=.14, wind=.10):
    """0 -> 1 from t0: a small wind-up the other way, a quick move, past the mark and back (d = the time of the move)"""
    u = (t - t0) / d
    if u <= -.45: return 0.0
    if u < 0: return -wind * math.sin(math.pi * (u + .45) / .9) ** 1 * (1 if u < 0 else 0)
    if u < 1: return -wind * (1 - ease(u * 2.2)) + (1 + over) * ease(u)
    return 1 + over * math.exp(-(u - 1) * 3.2) * math.cos((u - 1) * 5.2)
def mix(a, b, k):
    if isinstance(a, dict): return {q: mix(a.get(q, J.cast.REST.get(q, 0)), b.get(q, J.cast.REST.get(q, 0)), k) for q in {**a, **b}}
    return tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k
def chain(*steps):
    """[(weight, pose)]: start from the first pose and lean toward each next one by its weight"""
    p = dict(steps[0][1])
    for k, q in steps[1:]: p = mix(p, {**p, **q}, k)
    return p
# ---------------------------------------------------------------- talking
VO = dict(words=[], env=[])
def voice(f): VO.update(json.load(open(f)))
def mouth(who, f):
    f = int(f * 20 + .5) / 20; w = [q for q in VO["words"] if q[0] == who and q[2] - .03 <= f <= q[3] + .04]
    if not w: return "m0"
    _, tx, a, b = w[-1]; s = [c for c in tx.lower() if c.isalpha()]; c = s[max(0, min(len(s) - 1, int((f - a) / max(.05, b - a) * len(s))))]; i = int(f * 60); ev = VO["env"][max(0, i - 1):i + 3] or [0]; o = max(ev) / .17
    if c in "mbp" and o < .8: return "m0"
    if c in "fv": return "ff"
    if c in "ouw": return "o2" if o > .62 else "o1"
    if c in "eiyszx": return "ee" if o < 1.0 else "m2"
    return "m4" if o > 1.05 else "m3" if o > .68 else "m2" if o > .34 else "m1"
def face(who, base, f, every=2.6, m=None):
    u = (f + len(who) * .83) % every; l = ("+blink" if "+b" in base and .017 <= u < .134 else "" if "+b" in base else "+half") if u < .034 or .117 <= u < .15 else "+blink" if u < .117 else ""; return base + l + "+" + (m or mouth(who, f))
def talk(who, f, k=1.0):  # the head and the shoulders go with the voice
    i = int(f * 60); ev = VO["env"][max(0, i - 7):i + 4] or [0]; on = any(q[0] == who and q[2] - .1 < f < q[3] + .12 for q in VO["words"]); o = min(1.2, sum(ev) / len(ev) / .12) if on else 0; return dict(h=-5 * o * k, r=3.2 * k * math.sin(f * 5.1) * (1 if on else .3), dz=.035 * o * k)
# ---------------------------------------------------------------- walking
def go(d, style, ph=0.0, **k):
    q = {**J_STY, **STY}[style]; p = J.gait(d, ph=ph, **q); w = 2 * math.pi * (d / (2 * q.get("half", .66) / q.get("st", .62)) + ph); b = q.get("bob", .04); p["sq"] = .22 * b * math.cos(2 * w - .2); h = p["head"]; p["head"] = (h[0] + 34 * b * math.sin(2 * w - 1.1), h[1], h[2] + 14 * b * math.sin(w - .6)); p.update(k); return p
J_STY = {}
# ---------------------------------------------------------------- driving
def wheels(P): return [c for c in P.children if c.name.split(".")[0] == "w"]
def drive(P, path, t, size, slide=0.0, dt=1 / 60, x0=0.0):
    """path(t) -> (x, y); the nose follows the road, the body leans out of a turn and dips when it brakes; slide = extra degrees of tail-out"""
    v = lambda u: tuple((a - b) / (2 * dt) for a, b in zip(path(u + dt), path(u - dt))); p = path(t); vx, vy = v(t); sp = math.hypot(vx, vy)
    d = 0.0; n = 24
    for i in range(n): a, b = path(t * i / n), path(t * (i + 1) / n); d += math.hypot(a[0] - b[0], a[1] - b[1])
    h = lambda u: (lambda q: math.atan2(q[0], -q[1]) if math.hypot(*q) > .25 else None)(v(u)); a = h(t); u = t
    while a is None and u > 0: u -= .02; a = h(u)
    a = a or 0.0; a1 = h(max(0, t - .07)); yr = 0 if a1 is None or sp < .4 else ((a - a1 + math.pi) % (2 * math.pi) - math.pi) / .07; acc = (sp - math.hypot(*v(max(0, t - .07)))) / .07
    P.location = (x0 + p[0], p[1], 0); P.rotation_euler = (math.radians(max(-4, min(4, -acc * .06))), math.radians(max(-6, min(6, yr * sp * .10))), a + math.radians(slide))
    for c in wheels(P): fr = c.location.y < 0; c.rotation_euler = (d / (.5 * size), 0, max(-.5, min(.5, yr * .25 - math.radians(slide) * .8)) if fr else 0)
    return p, sp, a
