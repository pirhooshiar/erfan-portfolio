#!/usr/bin/env python3
"""Video Pulse: hour-by-hour trend tracker for every Blokko Short. Free, no key, no Apify.

Run hourly (the Community Watch does it):  python3 roblox-shorts/studio/pulse/pulse.py
- Reads YouTube's public RSS feed (last 15 uploads: views + likes).
- Appends a snapshot to history.csv (one row per video per run).
- Writes pulse.json (served on the Studio page as pulse.json) and prints ALERT lines when a video
  breaks out, starts a second wave, slows hard or stalls, so the run can push them to the owner.

What it CANNOT see (only YouTube Studio has it): viewed vs swiped away, average view duration,
average % viewed. Those come from the owner's Studio screenshots; see README.md.
"""
import csv, datetime as dt, html, json, os, re, statistics, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CHANNEL = "UCut6Y45res_zQqWS9jUSt1g"
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}"
HIST, OUT = os.path.join(HERE, "history.csv"), os.path.join(HERE, "pulse.json")
FIELDS = ["ts", "id", "title", "published", "views", "likes"]


def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def fetch():
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
    x = urllib.request.urlopen(req, timeout=30).read().decode()
    rows = []
    for e in re.findall(r"<entry>(.*?)</entry>", x, re.S):
        g = lambda p: (re.search(p, e, re.S) or [None, ""])[1]
        rows.append({"id": g(r"<yt:videoId>(.*?)</yt:videoId>"), "title": html.unescape(g(r"<title>(.*?)</title>")),
                     "published": g(r"<published>(.*?)</published>")[:19] + "Z",
                     "views": int(g(r'views="(\d+)"') or 0), "likes": int(g(r'starRating count="(\d+)"') or 0)})
    return rows


def load():
    if not os.path.exists(HIST):
        return []
    with open(HIST, newline="", encoding="utf-8") as f:
        return [dict(r, views=int(r["views"]), likes=int(r["likes"])) for r in csv.DictReader(f)]


def save(rows):
    new = not os.path.exists(HIST)
    with open(HIST, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        w.writerows(rows)


def views_at(snaps, pub, hours):
    """Views at a given age (hours since publish), interpolated between snapshots; None if not covered."""
    pts = sorted(((iso(s["ts"]) - pub).total_seconds() / 3600, s["views"]) for s in snaps)
    if pts and pts[0][0] <= max(1.0, hours * 1.5):  # only start from zero when the first real snapshot is close
        pts = [(0.0, 0)] + pts
    for (a1, v1), (a2, v2) in zip(pts, pts[1:]):
        if a1 <= hours <= a2 and (a2 - a1) <= max(3.0, hours * 0.75):  # no guessing across long gaps
            return v1 + (v2 - v1) * (hours - a1) / max(a2 - a1, 1e-9)
    return None


def rate(snaps, t_end, window_h):
    """Views per hour over the window ending at t_end (needs snapshots on both sides)."""
    snaps = sorted(snaps, key=lambda s: s["ts"])
    end = [s for s in snaps if iso(s["ts"]) <= t_end]
    start = [s for s in snaps if iso(s["ts"]) <= t_end - dt.timedelta(hours=window_h)]
    if not end or not start:
        return None
    a, b = start[-1], end[-1]
    h = (iso(b["ts"]) - iso(a["ts"])).total_seconds() / 3600
    return (b["views"] - a["views"]) / h if h >= 0.5 else None


def analyse(hist, t):
    by = {}
    for r in hist:
        by.setdefault(r["id"], []).append(r)
    vids = []
    for vid, snaps in by.items():
        snaps.sort(key=lambda s: s["ts"])
        last, pub = snaps[-1], iso(snaps[-1]["published"])
        age = (t - pub).total_seconds() / 3600
        win = 3.0 if age > 6 else max(0.5, age / 2)
        now_rate = rate(snaps, t, win)
        if now_rate is None and age > 0.2:
            now_rate = last["views"] / age
        prev_rate = rate(snaps, t - dt.timedelta(hours=win), win)
        like_rate = last["likes"] / last["views"] * 100 if last["views"] >= 30 else None
        vids.append({"id": vid, "title": last["title"], "published": last["published"], "age_h": round(age, 1),
                     "views": last["views"], "likes": last["likes"], "like_rate": like_rate and round(like_rate, 1),
                     "views_per_h": now_rate and round(now_rate, 1), "prev_views_per_h": prev_rate and round(prev_rate, 1),
                     "spark": [[s["ts"], s["views"]] for s in snaps][-48:], "_snaps": snaps, "_pub": pub})
    # channel baselines: median views at the same age among older videos, and median like rate
    lr = [v["like_rate"] for v in vids if v["like_rate"] is not None]
    med_like = statistics.median(lr) if lr else None
    for v in vids:
        peers = [views_at(o["_snaps"], o["_pub"], v["age_h"]) for o in vids if o is not v and o["age_h"] > v["age_h"]]
        peers = [p for p in peers if p is not None]
        v["baseline_views"] = round(statistics.median(peers)) if len(peers) >= 2 else None
        v["vs_baseline"] = round(v["views"] / v["baseline_views"], 2) if v["baseline_views"] else None
        r, p = v["views_per_h"], v["prev_views_per_h"]
        if v["age_h"] < 1:
            sig = ("early", "Too early: YouTube is still testing it on a small group")
        elif r is not None and r < 1 and v["age_h"] >= 6:
            sig = ("stalled", "Stalled: under 1 view an hour. YouTube stopped pushing it")
        elif p is not None and r is not None and v["age_h"] > 36 and r >= 5 and r > 3 * max(p, 0.5):
            sig = ("second_wave", "Second wave: YouTube is pushing it again")
        elif p is not None and r is not None and r > 1.3 * p and r >= 5:
            sig = ("climbing", "Climbing: views per hour going up")
        elif p is not None and r is not None and r < 0.5 * p:
            sig = ("slowing", "Slowing: views per hour dropped by half or more")
        else:
            sig = ("steady", "Steady")
        if v["vs_baseline"] and v["vs_baseline"] >= 1.5 and v["age_h"] < 48 and sig[0] not in ("stalled", "slowing"):
            sig = ("breakout", f"Breakout: {v['vs_baseline']}× our usual views at this age")
        v["signal"], v["signal_text"] = sig
        if v["like_rate"] is not None and med_like:
            v["engagement"] = "above" if v["like_rate"] >= med_like * 1.15 else "below" if v["like_rate"] <= med_like * 0.85 else "normal"
        else:
            v["engagement"] = None
    for v in vids:
        del v["_snaps"], v["_pub"]
    vids.sort(key=lambda v: v["published"], reverse=True)
    return vids, med_like


def main():
    t = now()
    hist = load()
    try:
        fresh = fetch()
    except Exception as e:  # never crash the hourly run
        print(f"PULSE: feed unavailable ({e}); keeping last data", file=sys.stderr)
        fresh = []
    rows = [{"ts": t.isoformat().replace("+00:00", "Z"), **r} for r in fresh]
    if rows:
        save(rows)
        hist += rows
    old, first_run = {}, not os.path.exists(OUT)
    if not first_run:
        try:
            old = {v["id"]: v["signal"] for v in json.load(open(OUT))["videos"]}
        except Exception:
            pass
    vids, med_like = analyse(hist, t)
    total = sum(v["views"] for v in vids)
    json.dump({"updated": t.isoformat().replace("+00:00", "Z"), "total_views": total, "median_like_rate": med_like and round(med_like, 1),
               "source": "YouTube public RSS feed (views, likes). Watch time and swipe rate come from YouTube Studio.",
               "videos": vids}, open(OUT, "w"), indent=1)
    for v in vids:
        changed = not first_run and old.get(v["id"]) != v["signal"]
        young = v["age_h"] < 24
        if changed and (v["signal"] in ("breakout", "second_wave") or (v["signal"] in ("stalled", "slowing", "climbing") and young)):
            print(f"ALERT {v['signal'].upper()}: {v['title'][:60]} — {v['signal_text']} ({v['views']:,} views, {v['age_h']} h old)")
    print(f"PULSE ok: {len(vids)} videos, {total:,} views total")


if __name__ == "__main__":
    main()
