#!/usr/bin/env python3
"""Continuity lock: the same place in one episode always looks the same (sky, light rig, grade, extras).

    python3 continuity.py shots/forget              # report what would change (nothing is written)
    python3 continuity.py shots/forget --write      # normalise the shot JSONs in place
    python3 continuity.py shots/forget --media out/forget   # + check the rendered shot MP4s (flash / frozen /
                                                            #   foreign last frame / colour jump between shots)

Why: the owner saw walls, doors and the sky "switching colours" between shots of the same place. Causes found in
the published episodes (The Small Box, Honey Cup, Gold Door Gray Door):
  * the look preset flips for one or two shots inside a run of the same set (ggd square sunny_day -> golden_hour ->
    sunny_day -> golden_hour; honey woods night_town <-> sky_storm), so the whole sky and grade jump at a cut;
  * the same practical lamp gets a different intensity in every shot (ggd gold door 8 .. 96, i.e. 320 .. 3840 W in
    Eevee), or is missing for a shot between shots that have it, so the door / wall it lights changes colour;
  * per-shot "hero" point lights (a warm light next to a prop or a face) light the walls and floor too, so the set
    brightness changes with every new accent (sbx d02-d04 blown-out ground);
  * crowd / walker seeds and palettes change per shot, so the same square has different extras in every shot.

What the lock does (per episode, in EDIT order from shots/edit_<ep>.json, else file order):
  1. location = set (+ setStrip). A run = consecutive shots at one location.
  2. look: inside a run, a look segment shorter than `min_seg` shots (default 3) that sits between two segments of
     one look (A B A) is a flicker and takes that look. A deliberate change (time jump, flashback) is kept
     by putting  "cont": {"break": true}  on its first shot (that shot starts a new scene) or "cont": {"keep": true}
     on every shot of an insert that must keep its own look.
  3. scene = a run of shots with one look. Inside a scene: saturation, lightScale, fog, ground, dress are locked to
     the scene's most common value (first one on a tie).
  4. practical lights (shot.lights): a lamp is identified by position + colour. Inside a scene every lamp gets ONE
     intensity / dist / decay (the most common one; in-shot animation stays in its "keys" multipliers). A lamp
     missing from a single shot whose scene neighbours on both sides have it is put back. A lamp that only some
     shots have (fewer than half of the scene, and not on both sides of a gap) is an accent: it gets "accent": true,
     and the Eevee render (blender/eevee_shot.py) light-links accents to actors + props only, so they never relight
     the set. A lamp with "keys" (a story beat: headlights, a lamp switching on) or an explicit "accent": false is
     never made an accent.
  5. extras: crowd[i].seed / palette and walkers[i].seed / palette are locked per location for the whole episode
     (the first value seen), so the same people stand in the same square.
A shot with "cont": {"free": true} is left out of all of it.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.abspath(__file__))
SCENE_KEYS = ("saturation", "lightScale", "fog", "ground", "dress")
MISSING = "<unset>"


def load(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def cont(s):
    c = s.get("cont") or {}
    return c if isinstance(c, dict) else {}


def location(s):
    return f"{s.get('set') or '-'}|{s.get('setStrip') or ''}"


def light_id(l):
    return tuple(round(float(v) * 4) / 4 for v in l.get("pos", (0, 0, 0))) + (str(l.get("color", "#ffd28a")).lower(),)


def mode(vals):
    """Most common value, first seen on a tie."""
    c = Counter(json.dumps(v, sort_keys=True) for v in vals)
    best = max(c.values())
    for v in vals:
        if c[json.dumps(v, sort_keys=True)] == best:
            return v


def episode_order(folder):
    """[(name, path, shot)] in edit order (shots/edit_<ep>.json), shots not in the edit appended in file order."""
    ep = os.path.basename(os.path.normpath(folder))
    files = {}
    for f in sorted(glob.glob(os.path.join(folder, "*.json"))):
        if os.path.basename(f).startswith("edit_"):
            continue
        s = load(f)
        if "camera" in s and "duration" in s:
            files[os.path.splitext(os.path.basename(f))[0]] = (f, s)
    order = []
    ef = os.path.join(os.path.dirname(os.path.normpath(folder)), f"edit_{ep}.json")
    if os.path.exists(ef):
        for e in load(ef).get("shots", []):
            n = os.path.splitext(e["file"])[0]
            if n in files and n not in order:
                order.append(n)
    order += [n for n in files if n not in order]
    return ep, [(n, files[n][0], files[n][1]) for n in order]


def runs_of(items):
    """Split [(name, path, shot)] into runs of consecutive shots at one location (free shots break nothing, join nothing)."""
    runs, cur, loc = [], [], None
    for it in items:
        s = it[2]
        if cont(s).get("free"):
            continue
        L = location(s)
        if cur and (L != loc or cont(s).get("break")):
            runs.append(cur)
            cur = []
        cur.append(it)
        loc = L
    if cur:
        runs.append(cur)
    return runs


def plan(items, min_seg=3):
    """Work out every change. Returns (changes, scenes): changes = [(shot, field, old, new, why)]; scenes = [[names]]."""
    changes, scenes = [], []
    new = {n: json.loads(json.dumps(s)) for n, _, s in items}

    def setv(n, field, val, why):
        old = new[n].get(field, MISSING)
        if json.dumps(old, sort_keys=True) != json.dumps(val, sort_keys=True):
            changes.append((n, field, old, val, why))
            if val == MISSING:
                new[n].pop(field, None)
            else:
                new[n][field] = val

    for run in runs_of(items):
        names = [n for n, _, _ in run]
        # ---- 2. look flicker
        segs = []
        for n in names:
            lk = new[n].get("light")
            if segs and segs[-1][0] == lk:
                segs[-1][1].append(n)
            else:
                segs.append([lk, [n]])
        if len(segs) > 1:
            for i, (lk, ns) in enumerate(segs):
                # only an insert BETWEEN two segments of one look is a flicker (A B A); a short segment at the edge of
                # a run can be a real time change (that night ...) and is left alone (qc reports it as info)
                if len(ns) >= min_seg or i == 0 or i == len(segs) - 1 or segs[i - 1][0] != segs[i + 1][0]:
                    continue
                donor = segs[i - 1][0]
                for n in ns:
                    if cont(new[n]).get("keep"):
                        continue
                    setv(n, "light", donor, f"look flicker: {lk} for {len(ns)} shot(s) inside a {donor} run at {location(new[n]).split('|')[0]}")
                segs[i][0] = donor
        # ---- scenes = sub-runs with one look
        sc = []
        for n in names:
            if sc and new[sc[-1][-1]].get("light") == new[n].get("light"):
                sc[-1].append(n)
            else:
                sc.append([n])
        for S in sc:
            scenes.append(S)
            # ---- 3. grade / scene-wide values
            for k in SCENE_KEYS:
                vals = [new[n].get(k, MISSING) for n in S]
                if len(set(json.dumps(v) for v in vals)) > 1:
                    m = mode(vals)
                    for n in S:
                        setv(n, k, m, f"{k} differs inside the scene ({', '.join(sorted(set(str(v) for v in vals)))})")
            # ---- 4. practical lights
            pres = {}  # id -> [(shot index, light dict)]
            for i, n in enumerate(S):
                for l in new[n].get("lights") or []:
                    pres.setdefault(light_id(l), []).append((i, l))
            canon = {}
            for lid, occ in pres.items():
                canon[lid] = {k: mode([l.get(k, MISSING) for _, l in occ]) for k in ("intensity", "dist", "decay")}
            for i, n in enumerate(S):
                ls = json.loads(json.dumps(new[n].get("lights") or []))
                have = {light_id(l) for l in ls}
                changed = []
                for l in ls:
                    lid = light_id(l)
                    for k, v in canon[lid].items():
                        if l.get(k, MISSING) != v and not (k == "decay" and v == MISSING):
                            changed.append(f"lamp {lid[:3]} {k} {l.get(k)} -> {v}")
                            if v == MISSING:
                                l.pop(k, None)
                            else:
                                l[k] = v
                    idx = sorted({j for j, _ in pres[lid]})
                    # accent = a lamp that only ever shows up for single, isolated shots of the scene (a hero light
                    # on a face or a prop); a lamp that stays on for 2+ shots in a row is part of the room's rig
                    acc = len(S) >= 2 and all((j - 1) not in idx and (j + 1) not in idx for j in idx) and len(idx) * 2 <= len(S)
                    if acc and "accent" not in l and not l.get("keys"):  # "accent": false = keep lighting the set; keyed lamps are story beats
                        l["accent"] = True
                        changed.append(f"lamp {lid[:3]} only in isolated shots ({len(idx)}/{len(S)}) -> accent (lights actors + props only)")
                for lid, occ in pres.items():
                    if lid in have:
                        continue
                    idx = {j for j, _ in occ}
                    if (i - 1) in idx and (i + 1) in idx:  # gap of one shot inside the scene: the lamp did not go anywhere
                        src = json.loads(json.dumps(next(l for j, l in occ if j == i - 1)))
                        src.pop("keys", None)
                        src.update({k: v for k, v in canon[lid].items() if v != MISSING})
                        ls.append(src)
                        changed.append(f"lamp {lid[:3]} missing between shots that have it -> added")
                if changed:
                    changes.append((n, "lights", new[n].get("lights"), ls, "; ".join(changed)))
                    new[n]["lights"] = ls
    # ---- 5. extras per location (whole episode)
    first = {}
    for n, _, s0 in items:
        s = new[n]
        if cont(s).get("free"):
            continue
        L = location(s)
        for kind in ("crowd", "walkers"):
            lst = s.get(kind)
            if not isinstance(lst, list) or not lst:
                continue
            out, why = json.loads(json.dumps(lst)), []
            for i, c in enumerate(out):
                ref = first.setdefault((L, kind, i), {"seed": c.get("seed", 1), "palette": c.get("palette", MISSING), "shot": n})
                for k in ("seed", "palette"):
                    if c.get(k, MISSING) != ref[k]:
                        why.append(f"{kind}[{i}].{k} {c.get(k, MISSING)} -> {ref[k]} (as in {ref['shot']})")
                        if ref[k] == MISSING:
                            c.pop(k, None)
                        else:
                            c[k] = ref[k]
            if why:
                changes.append((n, kind, lst, out, "; ".join(why)))
                s[kind] = out
    return changes, scenes, new


def write(items, new):
    n = 0
    for name, path, s in items:
        if json.dumps(s, sort_keys=True) != json.dumps(new[name], sort_keys=True):
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(new[name], fh, indent=1)  # same layout as the episode builders (indent 1, no final newline)
            n += 1
    return n


# ------------------------------------------------------------------ rendered media
def _gray_frames(mp4, w=108, h=192):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.float32)


def media_checks(items, scenes, media_dir, edit=None):
    """Frame-level checks on rendered shot MP4s: [(shot, check, frames, issue)]."""
    import numpy as np
    out = []
    used = {}
    if edit:
        for e in edit.get("shots", []):
            used[os.path.splitext(e["file"])[0]] = e.get("dur")
    stats = {}
    for n, _, s in items:
        f = os.path.join(media_dir, n + ".mp4")
        if not os.path.exists(f):
            continue
        F = _gray_frames(f)
        if len(F) < 3:
            continue
        g = F.mean(axis=3)
        d = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))
        med = float(np.median(d))
        exp = round(s["duration"] * s.get("fps", 30))
        if len(F) != exp:
            out.append((n, "frame_count", None, f"{len(F)} frames, the shot is {exp}"))
        big = max(3.0, 6 * med)
        if d[-1] > big and d[-1] > 4 * max(d[-2], med):  # the last frame is from somewhere else (next shot / camera)
            out.append((n, "foreign_last_frame", (len(F) - 1, len(F) - 1), f"last frame jumps {d[-1]:.0f} (median {med:.1f}): "
                        "it is not this shot's frame; never cut on it (edit.py stops 1 frame short)"))
        for i in range(1, len(g) - 1):  # a 1-2 frame flash: big jump in, big jump out, the frames around it agree
            for k in (1, 2):
                if i + k < len(g) and d[i - 1] > big and d[i + k - 1] > big and np.abs(g[i + k] - g[i - 1]).mean() < big / 2:
                    out.append((n, "flash_frame", (i, i + k - 1), f"{k} frame(s) jump {d[i - 1]:.0f} and back (median {med:.1f}): "
                                "an FX quad or an object right at the lens"))
                    break
        run = 0
        for i, v in enumerate(d):
            run = run + 1 if (v < 0.02 and med > 0.3) else 0
            if run == 4:
                out.append((n, "frozen", (i - 3, i + 1), "4+ identical frames in a moving shot (missing frames filled, or a stalled bake)"))
        top = F[len(F) // 2, : F.shape[1] // 6].reshape(-1, 3)  # mid frame, top sixth: sky / back wall, rarely a face
        stats[n] = (top.mean(axis=0),)
    for S in scenes:  # colour jump between consecutive shots of one scene (top of the frame = sky / back wall; coarse, info)
        for a, b in zip(S, S[1:]):
            if a in stats and b in stats:
                ca, cb = stats[a][0], stats[b][0]
                dl = abs(ca.mean() - cb.mean())
                chroma = np.abs((ca - ca.mean()) - (cb - cb.mean())).max()
                if dl > 60 or chroma > 35:
                    out.append((b, "color_jump", None, f"background colour {tuple(int(v) for v in ca)} -> {tuple(int(v) for v in cb)} "
                                f"after {a} in the same scene (check the light rig / look of both)"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--min-seg", type=int, default=3)
    ap.add_argument("--media", help="folder with the rendered shot MP4s")
    ap.add_argument("--json")
    a = ap.parse_args()
    ep, items = episode_order(a.folder)
    changes, scenes, new = plan(items, a.min_seg)
    by = Counter(c[1] for c in changes)
    shots_hit = sorted(set(c[0] for c in changes), key=[n for n, _, _ in items].index)
    print(f"continuity {ep}: {len(items)} shots, {len(scenes)} scenes, {len(changes)} changes in {len(shots_hit)} shots "
          f"({', '.join(f'{k} {v}' for k, v in by.most_common()) or 'clean'})")
    for n, field, old, val, why in changes:
        print(f"  {n:24s} {field:10s} {why}" if field in ("lights", "crowd", "walkers") else f"  {n:24s} {field:10s} {old} -> {val}: {why}")
    rep = {"episode": ep, "changes": [{"shot": c[0], "field": c[1], "why": c[4]} for c in changes], "shots": shots_hit}
    if a.media:
        ef = os.path.join(os.path.dirname(os.path.normpath(a.folder)), f"edit_{ep}.json")
        mc = media_checks(items, scenes, a.media, load(ef) if os.path.exists(ef) else None)
        print(f"\nmedia {a.media}: {len(mc)} findings")
        for n, chk, fr, issue in mc:
            print(f"  {n:24s} {chk:18s} {('f%d-%d' % fr) if fr else '':10s} {issue}")
        rep["media"] = [{"shot": n, "check": c, "frames": fr, "issue": i} for n, c, fr, i in mc]
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(rep, fh, indent=1)
    if a.write:
        print(f"\nwrote {write(items, new)} shot files")


if __name__ == "__main__":
    main()
