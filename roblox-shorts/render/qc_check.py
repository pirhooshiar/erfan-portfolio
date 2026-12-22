#!/usr/bin/env python3
"""Glitch checker: run it on a shot folder BEFORE rendering (no Blender needed).

    python3 qc_check.py shots/honey                 # whole episode (+ shots/edit_honey.json if it exists)
    python3 qc_check.py shots/honey/hb01_roof.json  # one or more shots
    options: --static (JSON rules only, no browser)   --force (re-probe)   --strict (exit 1 on errors)
             --media out/<ep> (after the render: flash / frozen / foreign last frames, colour jumps; see continuity.py)
             --only check1,check2   --json out.json   --md out.md   --rules qc_rules.json   --workers 3

HOW TO USE IT (every episode):
  1. Before the PC renders: run it on the episode folder, fix every ERROR, look at every WARN (the report says the
     shot, the frames, the issue and the fix). A WARN that is on purpose gets waived in the shot JSON:
         "qc": {"ignore": ["face_back"], "hug": [["blokko", "mom"]], "main": "kai"}
  2. AFTER every episode: add each new glitch the owner or QC found, so it can't happen twice:
       - a line in studio/brain/LESSONS.md -> "Glitch log" (glitch, cause, fix rule), and
       - a rule in qc_rules.json: tune a built-in check in "checks", or add a plain JSON rule to "patterns":
         {"id": "no_x", "path": "actors[].poses[].pose", "regex": "^x$", "severity": "warn", "issue": "...", "fix": "..."}
         path walks the shot JSON ("a[].b" = every item of list a); match with "regex", "eq", "gt" or "lt";
         "per": "episode" + "max": N counts matches over the whole episode (e.g. the mouth budget).
       - a new measurement needs code: web/qc.html measures (Three.js), this file judges (thresholds from the rules).
  3. Re-run until clean, then render.

How it works: qc_probe.js opens every shot in headless Chromium (web/qc.html: the same Three.js stage the renders and
the Blender bake use, at tiny size) and measures camera vs set/props (BVH ray casts), body-part boxes vs each other and
vs the set, feet vs the floor, faces vs the camera, sky fraction, and luminance of 3 tiny renders. This script applies
the rules. Probes are cached in out/qc/probe/<episode>/ until a shot or web/*.js changes.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SEV_RANK = {"error": 0, "warn": 1, "info": 2}


# ------------------------------------------------------------------ helpers
def load(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def key_at(keys, t, field="t"):
    """The last key at or before t (keys sorted by t)."""
    k = keys[0] if keys else None
    for x in keys or []:
        if x.get(field, 0) <= t + 1e-9:
            k = x
    return k


def ranges(frames, gap):
    """[3,4,5,9] -> [(3,5),(9,9)] merging gaps <= gap."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap:
            out[-1][1] = f
        else:
            out.append([f, f])
    return [tuple(r) for r in out]


def walk_path(obj, path):
    """Values at a simple path: 'actors[].move[].ease', 'camera.keys[].ease', 'polish'. Yields (value, where)."""
    parts = path.split(".")

    def rec(o, i, where):
        if i == len(parts):
            yield o, where
            return
        p = parts[i]
        lst = p.endswith("[]")
        name = p[:-2] if lst else p
        if name:
            if not isinstance(o, dict) or name not in o:
                return
            o = o[name]
        if lst:
            if not isinstance(o, list):
                return
            for j, x in enumerate(o):
                tag = x.get("id") if isinstance(x, dict) and "id" in x else j
                yield from rec(x, i + 1, where + [f"{name}[{tag}]"])
        else:
            yield from rec(o, i + 1, where + ([name] if name else []))

    yield from rec(obj, 0, [])


def matches(v, rule):
    if "regex" in rule:
        return isinstance(v, (str, int, float)) and re.search(rule["regex"], str(v)) is not None
    if "eq" in rule:
        return v == rule["eq"]
    if "gt" in rule:
        return isinstance(v, (int, float)) and v > rule["gt"]
    if "lt" in rule:
        return isinstance(v, (int, float)) and v < rule["lt"]
    return v is not None


# ------------------------------------------------------------------ report
class Report:
    def __init__(self, rules, only):
        self.rules, self.only, self.items = rules, only, []

    def add(self, shot, check, f0, f1, fps, issue, fix=None, severity=None, waived=()):
        if self.only and check not in self.only:
            return
        if check in waived:
            return
        c = self.rules["checks"].get(check, {})
        self.items.append({
            "shot": shot, "check": check, "severity": severity or c.get("severity", "warn"),
            "frames": [f0, f1] if f0 is not None else None,
            "time": [round(f0 / fps, 2), round((f1 + 1) / fps, 2)] if f0 is not None else None,
            "issue": issue, "fix": fix or c.get("fix", ""),
        })


# ------------------------------------------------------------------ static (shot JSON) checks
def static_checks(rep, shots, edit, rules, ep):
    chk = rules["checks"]
    pats = rules.get("patterns", [])
    for name, s in shots.items():
        fps = s.get("fps", 30)
        waived = set((s.get("qc") or {}).get("ignore", []))
        n = round(s["duration"] * fps)
        if s["duration"] < chk["too_short"]["min_dur"]:
            rep.add(name, "too_short", 0, n - 1, fps, f"shot is {s['duration']:.2f} s long", waived=waived)
        for a in s.get("actors", []):
            for r in a.get("talk") or []:
                share = (min(r[1], s["duration"]) - max(r[0], 0)) / s["duration"]
                if share >= chk["talk_constant"]["max_share"] and s["duration"] > 1.0:
                    rep.add(name, "talk_constant", 0, n - 1, fps, f"{a['id']} lip-flaps {share:.0%} of the shot", waived=waived)
        for p in pats:
            if p.get("per") == "episode" or (p.get("shots") and not re.search(p["shots"], name)):
                continue
            for v, where in walk_path(s, p["path"]):
                if matches(v, p):
                    rep.add(name, p["id"], None, None, fps, p.get("issue", p["id"]).format(value=v, count=1, max=p.get("max")) + f" ({'.'.join(where)})",
                            fix=p.get("fix"), severity=p.get("severity", "warn"), waived=waived)
    for p in pats:  # episode budgets
        if p.get("per") != "episode":
            continue
        hits = []
        for name, s in shots.items():
            if p.get("shots") and not re.search(p["shots"], name):
                continue
            hits += [f"{name}:{'.'.join(w)}" for v, w in walk_path(s, p["path"]) if matches(v, p)]
        if p.get("count") == "shots":  # count shots that match, not matches
            hits = list(dict.fromkeys(h.split(":")[0] for h in hits))
        if len(hits) > p.get("max", 0):
            rep.add(f"[{ep}]", p["id"], None, None, 30, p.get("issue", p["id"]).format(count=len(hits), max=p.get("max"), value="")
                    + ": " + ", ".join(h.split(":")[0] for h in hits), fix=p.get("fix"), severity=p.get("severity", "warn"))
    if edit:
        for e in edit.get("shots", []):
            nm = os.path.splitext(e["file"])[0]
            if nm not in shots:
                rep.add(nm, "edit_missing_shot", None, None, 30, f"edit_{ep}.json cuts to {e['file']} but there is no {nm}.json")
            elif e.get("dur", 1) < chk["too_short"]["min_dur"]:
                rep.add(nm, "too_short", None, None, 30, f"cut is {e['dur']:.2f} s in the edit", waived=set((shots[nm].get("qc") or {}).get("ignore", [])))


# ------------------------------------------------------------------ continuity (same place = same look)
CONT_CHECK = {"light": "continuity_look", "lights": "continuity_lights", "crowd": "continuity_extras", "walkers": "continuity_extras"}


def continuity_checks(rep, folder, media=None):
    """continuity.py on the episode, in edit order: every value the continuity lock would change is a finding."""
    sys.path.insert(0, ROOT)
    import continuity as C
    ep, items = C.episode_order(folder)
    changes, scenes, _ = C.plan(items)
    fix = f"python3 continuity.py {os.path.relpath(folder, ROOT)} --write (or mark a deliberate change: \"cont\": {{\"break\": true}} / {{\"keep\": true}})"
    fps = {n: s.get("fps", 30) for n, _, s in items}
    waived = {n: set((s.get("qc") or {}).get("ignore", [])) for n, _, s in items}
    for n, field, old, new, why in changes:
        chk = CONT_CHECK.get(field, "continuity_grade")
        issue = why if field in ("lights", "crowd", "walkers") else f"{field} {old} -> {new}: {why}"
        rep.add(n, chk, None, None, fps[n], issue, fix=fix, waived=waived[n])
    for run in C.runs_of(items):  # a short look segment at the edge of a run: maybe a time jump, maybe a flicker
        looks = [s.get("light") for _, _, s in run]
        for i in range(1, len(run)):
            if looks[i] != looks[i - 1] and not C.cont(run[i][2]).get("break"):
                n = run[i][0]
                rep.add(n, "continuity_look_change", None, None, fps[n],
                        f"look changes {looks[i - 1]} -> {looks[i]} at the same place ({C.location(run[i][2]).split('|')[0]}) "
                        f"after {run[i - 1][0]}", waived=waived[n])
    if media:
        ef = os.path.join(os.path.dirname(os.path.normpath(folder)), f"edit_{ep}.json")
        for n, chk, fr, issue in C.media_checks(items, scenes, media, load(ef) if os.path.exists(ef) else None):
            rep.add(n, chk, fr[0] if fr else None, fr[1] if fr else None, fps.get(n, 30), issue, waived=waived.get(n, ()))


# ------------------------------------------------------------------ probe checks
def main_actor(s, probe):
    q = s.get("qc") or {}
    leads = probe.get("leads") or [a["id"] for a in s.get("actors", [])]
    if q.get("main") in leads:
        return q["main"]
    cam = s.get("camera", {})
    for ref in [cam.get("focus")] + [k.get("look") for k in cam.get("keys", [])] + [k.get("focus") for k in cam.get("focusKeys", []) if isinstance(k.get("focus"), str)]:
        if isinstance(ref, str) and ref.split(".")[0] in leads:
            return ref.split(".")[0]
    if "blokko" in leads:
        return "blokko"
    best, bs = None, 0
    for a in leads:  # else: the biggest face that is actually on screen
        hs = [head_h(fr["actors"][a]["head"]) for fr in probe["samples"] if "cam" in fr and on_screen(fr["actors"][a].get("head"))]
        v = sum(hs) / len(probe["samples"]) if hs else 0
        if v > bs:
            best, bs = a, v
    return best


def on_screen(h):
    return bool(h) and abs((h[0] + h[2]) / 2) <= 1 and abs((h[1] + h[3]) / 2) <= 1


def head_h(h):
    return (h[3] - h[1]) / 2  # share of frame height


def pose_at(a, t):
    k = key_at(a.get("poses") or [{"t": 0, "pose": "stand"}], t)
    return k.get("pose", "stand") if k else "stand"


def emotional_at(a, t, rules):
    if a is None:
        return False
    for r in a.get("talk") or []:
        if r[0] <= t <= r[1]:
            return True
    k = key_at(a.get("faces") or [], t)
    return bool(k and re.search(rules["emotional_faces"], k.get("face", "")))


def hug_ok(s, a, b, t, rules):
    q = s.get("qc") or {}
    for pr in q.get("hug", []):
        if {a, b} <= set(pr):
            return True
    A = {x["id"]: x for x in s.get("actors", [])}
    for x, y in ((a, b), (b, a)):
        if x in A and A[x].get("hug") in (y, True):
            return True
    if a in A and b in A and re.search(rules["pose_groups"]["hug"], pose_at(A[a], t)) and re.search(rules["pose_groups"]["hug"], pose_at(A[b], t)):
        return True
    return False


def probe_checks(rep, name, s, P, rules):
    chk, pg = rules["checks"], rules["pose_groups"]
    fps = s.get("fps", 30)
    waived = set((s.get("qc") or {}).get("ignore", []))
    if P.get("error"):
        rep.add(name, "probe_failed", None, None, fps, P["error"][:200], waived=waived)
        return
    step = max(1, rules["probe"]["step"])
    gap = step * 2
    A = {a["id"]: a for a in s.get("actors", [])}
    samples = [f for f in P["samples"] if "cam" in f]
    nS = max(1, len(samples))
    main = main_actor(s, P)

    def flag(check, frames, issue, severity=None, min_frames=1):
        for f0, f1 in ranges(frames, gap):
            if f1 - f0 + 1 >= min_frames or len(frames) >= min_frames:
                rep.add(name, check, f0, min(f1 + step - 1, P["frames"] - 1), fps, issue, severity=severity, waived=waived)

    # camera
    flag("cam_inside_mesh", [f["f"] for f in samples if f["cam"]["inside"]], "camera is inside a mesh" +
         (f" (near {samples[0]['cam']['near'][1]})" if samples and samples[0]["cam"].get("near") else ""))
    close = {}
    for f in samples:
        n = f["cam"].get("near")
        if n and n[0] < chk["cam_too_close"]["min_dist"] and not f["cam"]["inside"]:
            close.setdefault(n[1], []).append(f["f"])
    for obj, fr in close.items():
        flag("cam_too_close", fr, f"camera {min(x['cam']['near'][0] for x in samples if x['f'] in fr):.2f} studs from '{obj}'")
    inact = {}
    for f in samples:
        if f["cam"].get("inActor"):
            inact.setdefault(f["cam"]["inActor"].split(".")[0], []).append(f["f"])
    for who, fr in inact.items():
        flag("cam_in_actor", fr, f"camera is inside {who}'s body")

    # main face: blocked, from behind, tiny, off-screen
    if main:
        ma = A.get(main)
        blocked, back, back_emo, tiny, off = {}, [], [], [], []
        for f in samples:
            a = f["actors"].get(main)
            if not a:
                continue
            t = f["f"] / fps
            emo = emotional_at(ma, t, rules)
            h = a.get("head")
            cx = (h[0] + h[2]) / 2 if h else 9
            cy = (h[1] + h[3]) / 2 if h else 9
            onscreen = h is not None and abs(cx) <= 1 and abs(cy) <= 1
            if not onscreen or (h and (h[3] > 1.08 and h[1] > 0.6)):  # out of frame, or the top of the head cut off
                off.append(f["f"])
                continue
            if a.get("blocked"):
                blocked.setdefault(a["blocked"], []).append(f["f"])
            if a["faceAngle"] > chk["face_back"]["max_angle"]:
                (back_emo if emo else back).append(f["f"])
            if emo and (h[3] - h[1]) / 2 < chk["face_tiny"]["min_height"]:
                tiny.append(f["f"])
        for obj, fr in blocked.items():
            if len(fr) / nS >= chk["face_blocked"]["min_share"]:
                flag("face_blocked", fr, f"{main}'s face is hidden behind '{obj}' from the camera")
        if (len(back) + len(back_emo)) / nS >= chk["face_back"]["min_share"]:
            ang = max(f["actors"][main]["faceAngle"] for f in samples if main in f["actors"])
            sev = chk["face_back"]["emotional_severity"] if back_emo else None
            flag("face_back", back + back_emo, f"{main} (main) seen from behind (face turned up to {ang:.0f} deg from camera)"
                 + (" on an emotional/spoken beat" if back_emo else ""), severity=sev)
        if len(tiny) / nS >= chk["face_tiny"]["min_share"] * 0.5 and tiny:
            hs = [(f["actors"][main]["head"][3] - f["actors"][main]["head"][1]) / 2 for f in samples if f["f"] in tiny]
            flag("face_tiny", tiny, f"{main}'s face is {min(hs):.1%} of frame height on an emotional/spoken beat")
        if len(off) / nS >= chk["face_offscreen"]["min_share"]:
            flag("face_offscreen", off, f"{main} (main) head out of frame or cut by the edge")

    # any lead: a big back-of-head in the foreground (reads as a glitch / wrong angle even when it isn't the main)
    for aid in P.get("leads", []):
        if aid == main:
            continue
        fg = [f["f"] for f in samples if aid in f["actors"] and f["actors"][aid].get("head") and f["actors"][aid]["faceAngle"] > chk["back_of_head_fg"]["max_angle"]
              and head_h(f["actors"][aid]["head"]) >= chk["back_of_head_fg"]["min_height"] and abs((f["actors"][aid]["head"][1] + f["actors"][aid]["head"][3]) / 2) < 1.3
              and abs((f["actors"][aid]["head"][0] + f["actors"][aid]["head"][2]) / 2) < 1.3]
        if len(fg) / nS >= chk["back_of_head_fg"]["min_share"]:
            mx = max(head_h(f["actors"][aid]["head"]) for f in samples if f["f"] in fg)
            flag("back_of_head_fg", fg, f"{aid}'s back of head fills {mx:.0%} of frame height in the foreground")

    # body-body overlaps
    ov = {}
    for f in samples:
        for a, b, parts in f.get("overlaps", []):
            if hug_ok(s, a, b, f["f"] / fps, rules):
                continue
            if a not in A and b not in A and chk["actor_overlap"].get("crowd_arms_ok") and all("Arm" in x.split("/")[0] and "Arm" in x.split("/")[1] for x in parts):
                continue  # extras brushing arms in a packed crowd: not worth a line
            ov.setdefault((a, b), []).append((f["f"], parts))
    for (a, b), lst in ov.items():
        crowd = a not in A or b not in A
        mf = chk["actor_overlap"]["min_frames"]
        if len(lst) < mf and len(lst) / nS < 0.5:
            continue
        parts = sorted({p for _, ps in lst for p in ps})
        flag("actor_overlap", [x[0] for x in lst], f"{a} and {b} intersect ({', '.join(parts[:4])}{'...' if len(parts) > 4 else ''})",
             severity=chk["actor_overlap"]["crowd_severity"] if crowd else None)

    # leads vs set/props, feet, glide/slide, props vs hands
    for aid in P.get("leads", []):
        spec = A.get(aid, {})
        if spec.get("parent"):
            continue
        ing, ing_arm, prop_in = {}, {}, {}
        lifted = len({round(k["pos"][1], 2) for k in spec.get("move", []) if k.get("pos")}) > 1  # keyed up/down on purpose
        floats, sinks, nfeet = [], [], 0
        for f in samples:
            a = f["actors"].get(aid)
            if not a:
                continue
            t = f["f"] / fps
            pose = pose_at(spec, t)
            seated, air = re.search(pg["seated"], pose), re.search(pg["airborne"], pose)
            for part, objs in (a.get("hits") or {}).items():
                if seated and part in ("LeftLeg", "RightLeg", "Torso"):
                    continue
                for o in objs:
                    if o == "ground":
                        continue
                    if o.startswith("prop:") and re.search(rules["handheld_props"], (s_props(s).get(o[5:]) or {}).get("asset", "")):
                        prop_in.setdefault(o[5:], []).append(f["f"])
                        continue
                    (ing_arm if "Arm" in part else ing).setdefault(o, set()).add((f["f"], part))
            if spec.get("float") or air or seated or lifted:
                continue
            fl = [x for x in (a.get("floor") or []) if x]
            if fl:
                nfeet += 1
                low = min(x[0] for x in fl)
                if low > chk["foot_float"]["max_gap"]:
                    floats.append((f["f"], low))
                elif low < -chk["foot_sink"]["max_depth"]:
                    sinks.append((f["f"], low, min(fl)[1]))
        for objs, sev in ((ing, None), (ing_arm, chk["actor_in_geometry"]["arm_severity"])):
            for o, fr in objs.items():
                frames = sorted({x[0] for x in fr})
                if len(frames) < chk["actor_in_geometry"]["min_frames"] and len(frames) / nS < 0.5:
                    continue
                parts = sorted({x[1] for x in fr})
                flag("actor_in_geometry", frames, f"{aid}'s {'/'.join(parts)} inside '{o}'", severity=sev)
        for pid, fr in prop_in.items():
            if len(fr) >= chk["prop_in_body"]["min_frames"] or len(fr) / nS >= 0.5:
                flag("prop_in_body", fr, f"free prop '{pid}' ({s_props(s)[pid].get('asset')}) is inside {aid}'s body")
        if nfeet and len(floats) / nfeet >= chk["foot_float"]["min_share"]:
            flag("foot_float", [x[0] for x in floats], f"{aid}'s feet float {max(x[1] for x in floats):.2f} studs above the floor")
        if nfeet and len(sinks) / nfeet >= chk["foot_sink"]["min_share"]:
            flag("foot_sink", [x[0] for x in sinks], f"{aid}'s feet are {-min(x[1] for x in sinks):.2f} studs inside '{sinks[0][2]}'")
        # glide: root moves on the ground while the walk cycle is idle; slide: a planted foot skids
        fr_all = P["samples"]
        glide, slide = [], []
        for i in range(1, len(fr_all)):
            a0, a1 = fr_all[i - 1]["actors"].get(aid), fr_all[i]["actors"].get(aid)
            if not a0 or not a1:
                continue
            t = fr_all[i]["f"] / fps
            pose = pose_at(spec, t)
            if re.search(pg["airborne"], pose) or re.search(pg["seated"], pose) or spec.get("float"):
                continue
            v = ((a1["root"][0] - a0["root"][0]) ** 2 + (a1["root"][2] - a0["root"][2]) ** 2) ** 0.5 * fps
            if v > chk["glide"]["min_speed"] and a1["gait"] < 0.2:
                glide.append(fr_all[i]["f"])
            for k in (0, 1):
                f0_, f1_ = a0["feet"][k], a1["feet"][k]
                other0, other1 = a0["feet"][1 - k], a1["feet"][1 - k]
                planted = f0_[0] <= other0[0] + 0.01 and f1_[0] <= other1[0] + 0.01 and abs(f1_[0] - a1["root"][1]) < 0.12 and abs(f0_[0] - a0["root"][1]) < 0.12
                d = ((f1_[1] - f0_[1]) ** 2 + (f1_[2] - f0_[2]) ** 2) ** 0.5
                if planted and d > chk["foot_slide"]["max_step"] and a1["gait"] < 0.2:
                    slide.append(fr_all[i]["f"])
        if len(glide) >= 3:
            flag("glide", glide, f"{aid} slides along the ground without walking" + (" (\"gait\": false)" if spec.get("gait") is False else ""))
        for f0, f1 in ranges(slide, 2):
            if f1 - f0 + 1 >= chk["foot_slide"]["min_frames"]:
                rep.add(name, "foot_slide", f0, f1, fps, f"{aid}'s planted foot skids", waived=waived)
    # free hand props left floating
    held = {}
    for f in samples:
        for pid, pr in (f.get("props") or {}).items():
            if not re.search(rules["handheld_props"], pr.get("asset", "")) or (s_props(s).get(pid) or {}).get("hold"):
                continue
            if pr.get("hand") and pr["hand"][0] < chk["prop_not_held"]["max_hand_dist"]:
                held.setdefault(pid, []).append((f["f"], pr["hand"][1], pr["hand"][0]))
    for pid, lst in held.items():
        if len(lst) / nS >= chk["prop_not_held"]["min_share"]:
            keyed = bool(s_props(s)[pid].get("keys"))
            flag("prop_not_held", [x[0] for x in lst], f"'{pid}' ({s_props(s)[pid]['asset']}) floats by {lst[0][1]} instead of being gripped"
                 + (" (keyed separately, can drift off the hand)" if keyed else ""), severity=chk["prop_not_held"]["keyed_severity"] if keyed else None)
    # held props: report auto-snapped ones, and any held prop inside its holder's head/torso
    for pid, h in (P.get("held") or {}).items():
        if h.get("snapped"):
            rep.add(name, "prop_snapped", None, None, fps, f"'{pid}' ({h['asset']}) was floating at {h['by']}: motion polish attached it to the hand", waived=waived)
    hin = {}
    for f in samples:
        for pid, by, part in f.get("heldIn") or []:
            hin.setdefault((pid, by, part), []).append(f["f"])
    for (pid, by, part), fr in hin.items():
        if len(fr) >= chk["prop_in_body"]["min_frames"] or len(fr) / nS >= 0.5:
            flag("prop_in_body", fr, f"held prop '{pid}' sits inside {by.split('.')[0]}'s {part}: change its grip offset / rotation")
    # walking through things
    wt = {}
    for aid, f, obj in P.get("path", []):
        wt.setdefault((aid, obj), []).append(f)
    for (aid, obj), fr in wt.items():
        flag("walk_through", fr, f"{aid} walks through '{obj}'")
    # empty / dark frames
    for r in P.get("renders", []):
        sky = next((f.get("sky", 0) for f in samples if f["f"] >= r["f"]), samples[-1].get("sky", 0) if samples else 0)
        if r["std"] < chk["empty_frame"]["min_std"]:
            rep.add(name, "empty_frame", r["f"], r["f"], fps, f"flat frame (luma spread {r['std']:.3f})", waived=waived)
        elif sky > chk["empty_frame"]["max_sky"]:
            rep.add(name, "empty_frame", r["f"], r["f"], fps, f"{sky:.0%} of the frame is sky", waived=waived)
        if r["mean"] < chk["too_dark"]["min_mean"] or r["p90"] < chk["too_dark"]["min_p90"]:
            rep.add(name, "too_dark", r["f"], r["f"], fps, f"dark frame (mean luma {r['mean']:.2f}, brightest 10% {r['p90']:.2f})", waived=waived)


def s_props(s):
    return {(p.get("id") or p["asset"]): p for p in s.get("props", [])}


def merge_report(items):
    """Same shot + check + issue on separate frame ranges -> one line with all ranges."""
    out = {}
    for it in items:
        k = (it["shot"], it["check"], it["issue"])
        if k in out and it["frames"]:
            out[k]["ranges"].append(it["frames"])
        else:
            out[k] = dict(it, ranges=[it["frames"]] if it["frames"] else [])
    return list(out.values())


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description="Pre-render glitch checker (see the top of this file).")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--rules", default=os.path.join(ROOT, "qc_rules.json"))
    ap.add_argument("--static", action="store_true", help="shot-JSON rules only (no browser)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--workers", type=int, default=0)
    ap.add_argument("--json")
    ap.add_argument("--md")
    ap.add_argument("--media", help="folder with the rendered shot MP4s: also check flash / frozen / foreign last frames "
                    "and colour jumps between shots of one scene (continuity.py)")
    a = ap.parse_args()
    rules = load(a.rules)
    files = []
    for p in a.paths:
        files += sorted(glob.glob(os.path.join(p, "*.json"))) if os.path.isdir(p) else [p]
    files = [os.path.abspath(f) for f in files if not os.path.basename(f).startswith("edit_")]
    if not files:
        sys.exit("no shot files")
    shots = {}
    for f in files:
        s = load(f)
        if "camera" in s and "duration" in s:
            shots[s.get("name") or os.path.splitext(os.path.basename(f))[0]] = (s, f)
    ep = os.path.basename(os.path.dirname(files[0]))
    ef = os.path.join(os.path.dirname(os.path.dirname(files[0])), f"edit_{ep}.json")
    edit = load(ef) if os.path.isdir(a.paths[0]) and os.path.exists(ef) else None
    rep = Report(rules, set(x for x in a.only.split(",") if x))
    static_checks(rep, {k: v[0] for k, v in shots.items()}, edit, rules, ep)
    if os.path.isdir(a.paths[0]):
        continuity_checks(rep, a.paths[0], a.media)

    probe_dir = os.path.join(ROOT, "out", "qc", "probe", ep)
    probed = False
    if not a.static:
        node = shutil.which("node")
        if not node:
            print("! node not found: shot-JSON rules only (install node + `npm install` for the full check)")
        else:
            pr = rules["probe"]
            cmd = [node, os.path.join(ROOT, "qc_probe.js"), *[v[1] for v in shots.values()], "--out", probe_dir,
                   "--workers", str(a.workers or pr.get("workers", 3)), "--step", str(pr.get("step", 3)), "--nonsolid", pr.get("nonsolid", "")]
            if a.force:
                cmd.append("--force")
            env = dict(os.environ)
            env.setdefault("NODE_PATH", os.path.join(os.path.dirname(os.path.dirname(node)), "lib", "node_modules"))
            r = subprocess.run(cmd, cwd=ROOT, env=env)
            probed = r.returncode == 0
            if not probed:
                print("! probe run failed: showing shot-JSON rules only")
    if probed:
        for nm, (s, f) in shots.items():
            pf = os.path.join(probe_dir, os.path.splitext(os.path.basename(f))[0] + ".json")
            if os.path.exists(pf):
                probe_checks(rep, nm, s, load(pf), rules)

    items = merge_report(rep.items)
    order = {n: i for i, n in enumerate(sorted(shots))}
    items.sort(key=lambda x: (order.get(x["shot"], -1), SEV_RANK.get(x["severity"], 3), x["check"]))
    counts = {k: sum(1 for i in items if i["severity"] == k) for k in ("error", "warn", "info")}
    by_check = {}
    for i in items:
        by_check[i["check"]] = by_check.get(i["check"], 0) + 1
    lines = [f"QC {ep}: {len(shots)} shots{' (JSON rules only)' if not probed else ''} -> {counts['error']} errors, {counts['warn']} warnings, {counts['info']} info"]
    lines.append("  by check: " + ", ".join(f"{k} {v}" for k, v in sorted(by_check.items(), key=lambda x: -x[1])))
    cur = None
    for i in items:
        if i["shot"] != cur:
            cur = i["shot"]
            lines.append(f"\n{cur}")
        fr = ", ".join(f"f{r[0]}-{r[1]}" for r in i["ranges"]) if i["ranges"] else "whole shot"
        tm = ""
        if i["ranges"]:
            fps = shots.get(i["shot"], ({"fps": 30},))[0].get("fps", 30)
            tm = " (" + ", ".join(f"{r[0] / fps:.2f}-{(r[1] + 1) / fps:.2f}s" for r in i["ranges"][:3]) + ")"
        lines.append(f"  {i['severity'].upper():5} {i['check']:<18} {fr}{tm}: {i['issue']}")
        lines.append(f"        fix: {i['fix']}")
    text = "\n".join(lines)
    print(text)
    os.makedirs(os.path.join(ROOT, "out", "qc"), exist_ok=True)
    jp = a.json or os.path.join(ROOT, "out", "qc", f"{ep}_report.json")
    with open(jp, "w", encoding="utf-8") as fh:
        json.dump({"episode": ep, "shots": len(shots), "probed": probed, "counts": counts, "by_check": by_check, "items": items}, fh, indent=1)
    if a.md:
        with open(a.md, "w", encoding="utf-8") as fh:
            fh.write("```\n" + text + "\n```\n")
    print(f"\nreport: {os.path.relpath(jp, os.getcwd())}")
    sys.exit(1 if a.strict and counts["error"] else 0)


if __name__ == "__main__":
    main()
