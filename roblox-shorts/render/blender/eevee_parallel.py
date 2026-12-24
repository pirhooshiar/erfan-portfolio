"""Batch-render shots with Blender Eevee: bake each shot once, render frame chunks in N Blender processes, encode MP4.

    python blender/eevee_parallel.py --blender "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" ^
        --workers 2 --out out/eevee shots/part1_v2/l04p_bat_promo.json shots/part1_v2/l07_kai_cheers_max.json

Plain Python 3 (no bpy). One GPU: 2 workers usually beats 1 (one process builds/compiles while the other renders);
more than 3 just fights over VRAM (8 GB). Extra args after `--` go to eevee_shot.py (e.g. -- --samples 48 --res 0.5).
Writes out/eevee/<shot>/<shot>_NNNN.png and out/eevee/<shot>.mp4 (needs ffmpeg on PATH for the MP4).
"""
import argparse
import glob
import json
import math
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
BLENDER_LOOKS = ("xmas_city", "city_day", "sunny_day", "snow_day", "night_town", "night_room", "lair", "golden_hour", "sky_day", "sky_storm", "sky_rain", "sky_dusk",
                "xmas_night", "frost_dusk", "frost_night", "frost_storm", "frost_runway", "frost_aurora")  # = eevee_shot.py LOOKS


def main():
    argv = sys.argv[1:]
    extra = []
    if "--" in argv:
        i = argv.index("--")
        argv, extra = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("shots", nargs="+")
    ap.add_argument("--blender", default=os.environ.get("BLENDER", "blender"))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--chunk", type=int, default=0, help="frames per job (default: split each shot over the workers)")
    ap.add_argument("--out", default=os.path.join(ROOT, "out", "eevee"))
    ap.add_argument("--no-mp4", action="store_true")
    ap.add_argument("--retries", type=int, default=5)
    ap.add_argument("--frames", default=None, help="a-b: only this range of every shot")
    ap.add_argument("--stall", type=float, default=600, help="kill + resume a Blender job that writes no new frame for this many "
                    "seconds (the first frame gets 3x: scene build + shader compile); 0 = never")
    a = ap.parse_args(argv)
    node = os.environ.get("NODE", shutil.which("node") or "node")
    jobs, shots = [], []
    for sp in a.shots:
        sp = os.path.abspath(sp)
        with open(sp, encoding="utf-8") as fh:
            s = json.load(fh)
        total = round(s["duration"] * s["fps"])
        bake = os.path.join(ROOT, "out", "bake", s["name"])
        look = extra[extra.index("--look") + 1] if "--look" in extra else (s.get("light") if s.get("light") in BLENDER_LOOKS else "sunny_day")
        fj = os.path.join(bake, "frames.json")
        stale = True
        if os.path.exists(fj):  # same checks as eevee_shot.py ensure_bake (else every worker would re-bake)
            with open(fj, encoding="utf-8") as fh:
                head = json.load(fh)
            stale = head["f0"] > 0 or head["f1"] < total - 1 or "fxTex" not in head \
                or head.get("powers", True) == ("--no-powers" in extra) or head.get("cast", False) == ("--no-cast" in extra) \
                or head.get("look") != look
        if stale or "--rebake" in extra:
            print("bake", s["name"])  # once per shot, before the workers start
            cmd = [node, os.path.join(HERE, "bake_shot.js"), sp, "--frames", f"0-{total - 1}", "--look", look, "--out", bake]
            cmd += [x for x in ("--no-cast", "--no-powers") if x in extra]
            subprocess.run(cmd, check=True, cwd=ROOT)
        out = os.path.join(os.path.abspath(a.out), s["name"])
        r0, r1 = (int(v) for v in a.frames.split("-")) if a.frames else (0, total - 1)
        span = r1 - r0 + 1
        n = min(span, math.ceil(span / a.chunk) if a.chunk else max(1, a.workers))
        for k in range(n):
            f0, f1 = r0 + k * span // n, r0 + (k + 1) * span // n - 1
            if f1 >= f0:
                jobs.append((s["name"], sp, f0, f1, bake, out))
        shots.append((s, out))
    t0 = time.time()

    def run(j):
        name, sp, f0, f1, bake, out = j
        cmd = [a.blender, "-b", "--factory-startup", "-P", os.path.join(HERE, "eevee_shot.py"), "--",
               "--shot", sp, "--frames", f"{f0}-{f1}", "--bake", bake, "--out", out, "--skip-existing"] \
            + [x for x in extra if x != "--rebake"]
        log = os.path.join(out, f"log_{f0:04d}.txt")
        os.makedirs(out, exist_ok=True)
        for attempt in range(a.retries + 1):  # a crashed (or stalled) Blender resumes at the first missing frame
            with open(log, "a", encoding="utf-8") as fh:
                code = run_watched(cmd, fh, out, name, f0, f1, a.stall)
            if code == 0:
                break
            why = "stalled (no new frame)" if code == STALLED else f"exited {code}"
            print(f"{name} {f0}-{f1}: Blender {why}, resuming (attempt {attempt + 2})")
        print(f"{name} {f0}-{f1}: {'ok' if code == 0 else 'FAILED, see ' + log} ({time.time() - t0:.0f} s)")
        return code

    with ThreadPoolExecutor(a.workers) as ex:
        codes = list(ex.map(run, jobs))
    frames = sum(j[3] - j[2] + 1 for j in jobs)
    print(f"{frames} frames in {time.time() - t0:.0f} s = {(time.time() - t0) / max(1, frames):.2f} s/frame overall")
    if any(codes):
        sys.exit(1)
    if a.no_mp4 or not shutil.which("ffmpeg"):
        return
    for s, out in shots:
        ext = ".jpg" if "--jpg" in extra else ".png"
        first = sorted(glob.glob(os.path.join(out, f"{s['name']}_*{ext}")))
        if not first:
            continue
        start = int(os.path.basename(first[0])[len(s["name"]) + 1:-len(ext)])
        mp4 = out + ".mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(s["fps"]), "-start_number", str(start),
                        "-i", os.path.join(out, f"{s['name']}_%04d{ext}"), "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4], check=True)
        print("mp4:", mp4)


STALLED = -999


def run_watched(cmd, fh, out, name, f0, f1, stall):
    """Run one Blender job; kill it when it stops producing frames (a render that hangs partway never exits on its own)."""
    p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=ROOT)
    if not stall:
        return p.wait()

    def frames_done():
        n = 0
        for f in range(f0, f1 + 1):
            for ext in (".png", ".jpg"):
                if os.path.exists(os.path.join(out, f"{name}_{f:04d}{ext}")):
                    n += 1
                    break
        return n

    last, seen, first = time.time(), frames_done(), True
    while p.poll() is None:
        time.sleep(5)
        n = frames_done()
        if n != seen:
            seen, last, first = n, time.time(), False
        elif time.time() - last > stall * (3 if first else 1):
            p.kill()
            p.wait()
            return STALLED
    return p.returncode


if __name__ == "__main__":
    main()
