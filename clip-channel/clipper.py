#!/usr/bin/env python3
"""Clip channel pipeline: long stream -> ready-to-post vertical Shorts.

Commands
  scan                 List new streams/videos from the channels in streamers.json.
  make SOURCE          Download (or take a local file), transcribe, find the best
                       moments, and render vertical clips with captions, a hook
                       line and background music.
  render CLIPS_JSON    Re-render after you edit clips.json by hand (times, hooks).

Run `python clipper.py <command> -h` for options. See README.md for setup.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE / "work"          # downloads, audio, transcripts (cache)
OUT = HERE / "out"            # finished clips + review sheets
MUSIC = HERE / "music"        # licensed / royalty-free tracks only
SEEN = HERE / "seen.json"

MIN_CLIP, MAX_CLIP = 12.0, 58.0   # Shorts must stay under 60 s
W, H = 1080, 1920


# ---------------------------------------------------------------- helpers
def run(cmd: list[str], cwd: Path | None = None, quiet: bool = True) -> str:
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"Command failed: {' '.join(cmd[:3])} ...\n{res.stderr[-2000:]}")
    if not quiet:
        print(res.stdout)
    return res.stdout


def need(tool: str) -> None:
    if not shutil.which(tool):
        sys.exit(f"'{tool}' is not installed. See README.md -> Setup.")


def parse_time(t: str) -> float:
    parts = [float(p) for p in t.split(":")]
    secs = 0.0
    for p in parts:
        secs = secs * 60 + p
    return secs


def fmt_time(s: float) -> str:
    s = int(s)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def slugify(text: str, n: int = 50) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:n] or "clip"


def duration_of(path: Path) -> float:
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", str(path)])
    return float(out.strip())


# ---------------------------------------------------------------- scan
def cmd_scan(args) -> None:
    need("yt-dlp")
    cfg = json.loads((HERE / "streamers.json").read_text())
    seen = set(json.loads(SEEN.read_text())) if SEEN.exists() else set()
    rows = []
    for s in sorted(cfg["streamers"], key=lambda s: s["priority"]):
        out = subprocess.run(
            ["yt-dlp", "--flat-playlist", "--playlist-end", str(args.per_channel), "-J", s["url"]],
            capture_output=True, text=True)
        if out.returncode != 0:
            print(f"  ! could not read {s['url']}")
            continue
        for e in json.loads(out.stdout).get("entries") or []:
            vid = e.get("id")
            if not vid:
                continue
            rows.append((s["priority"], s["name"], vid, e.get("duration"), e.get("title", ""),
                         vid not in seen))
    print(f"{'':3}{'streamer':<12} {'length':>8}  title")
    for pri, name, vid, dur, title, new in rows:
        mark = "NEW" if new else "   "
        length = fmt_time(dur) if dur else "live?"
        print(f"{mark} {name:<12} {length:>8}  {title[:70]}")
        print(f"{'':16}https://www.youtube.com/watch?v={vid}")
    if not args.peek:
        SEEN.write_text(json.dumps(sorted(seen | {r[2] for r in rows})))
    print("\nNext: python clipper.py make <url>   (add --section 1:00:00-2:00:00 for long streams)")


# ---------------------------------------------------------------- download
def get_source(src: str, section: str | None) -> tuple[Path, dict]:
    """Returns (video path, info dict with title/channel/url/offset)."""
    p = Path(src)
    if p.exists():
        job = WORK / slugify(p.stem)
        job.mkdir(parents=True, exist_ok=True)
        return p.resolve(), {"title": p.stem, "channel": "", "url": "", "offset": 0.0, "job": str(job)}

    need("yt-dlp")
    meta = json.loads(run(["yt-dlp", "-J", "--no-playlist", src]))
    job = WORK / (meta["id"] + (f"_{slugify(section)}" if section else ""))
    job.mkdir(parents=True, exist_ok=True)
    video = job / "source.mp4"
    offset = 0.0
    if not video.exists():
        cmd = ["yt-dlp", "-f", "bv*[height<=1080]+ba/b[height<=1080]", "--merge-output-format", "mp4",
               "-o", str(video), "--no-playlist", src]
        if section:
            a, b = section.split("-")
            cmd[1:1] = ["--download-sections", f"*{parse_time(a)}-{parse_time(b)}"]
        print("Downloading", meta.get("title"), "...")
        run(cmd)
    if section:
        offset = parse_time(section.split("-")[0])
    info = {"title": meta.get("title", ""), "channel": meta.get("channel") or meta.get("uploader", ""),
            "url": meta.get("webpage_url", src), "id": meta["id"], "offset": offset, "job": str(job)}
    (job / "info.json").write_text(json.dumps(info, indent=2))
    return video, info


# ---------------------------------------------------------------- audio analysis
def extract_audio(video: Path, job: Path) -> Path:
    wav = job / "audio16k.wav"
    if not wav.exists():
        run(["ffmpeg", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    return wav


def read_wav(wav: Path):
    """16 kHz mono samples as float32 in [-1, 1] (what Whisper expects)."""
    import numpy as np
    with wave.open(str(wav)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0


def loudness_per_second(wav: Path) -> list[float]:
    """Per-second loudness z-scores. Screaming, crowds and hype = high values."""
    import numpy as np
    rate = 16000
    data = read_wav(wav)
    n = len(data) // rate
    if n == 0:
        return []
    rms = np.sqrt(np.mean(data[: n * rate].reshape(n, rate) ** 2, axis=1) + 1e-9)
    db = 20 * np.log10(rms + 1e-9)
    z = (db - db.mean()) / (db.std() + 1e-9)
    return [round(float(v), 2) for v in z]


def transcribe(wav: Path, job: Path, model_size: str) -> list[dict]:
    cache = job / f"transcript_{model_size}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    from faster_whisper import WhisperModel
    print(f"Transcribing with Whisper '{model_size}' (long streams take a while; cached afterwards) ...")
    model = WhisperModel(model_size, device="auto", compute_type="int8")
    segments, _ = model.transcribe(read_wav(wav), word_timestamps=True, vad_filter=True)
    out = []
    for seg in segments:
        out.append({"start": round(seg.start, 2), "end": round(seg.end, 2), "text": seg.text.strip(),
                    "words": [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)}
                              for w in (seg.words or [])]})
        if len(out) % 200 == 0:
            print(f"  ... {fmt_time(seg.end)} transcribed")
    cache.write_text(json.dumps(out))
    return out


# ---------------------------------------------------------------- finding moments
def pick_with_claude(transcript, loud, info, max_clips, total):
    """Ask Claude for the most entertaining moments. Returns None if no API access."""
    try:
        import anthropic
        from pydantic import BaseModel
    except ImportError:
        return None

    class Clip(BaseModel):
        start: float
        end: float
        hook: str
        title: str
        why: str
        score: int

    class Picks(BaseModel):
        clips: list[Clip]

    lines = []
    for seg in transcript:
        a, b = int(seg["start"]), max(int(seg["start"]) + 1, int(seg["end"]))
        peak = max(loud[a:b], default=0)
        tag = " [LOUD]" if peak > 1.8 else ""
        lines.append(f"[{seg['start']:.1f}-{seg['end']:.1f}]{tag} {seg['text']}")

    prompt = f"""You are the editor of a YouTube Shorts channel that posts the funniest, wildest and most
talked-about moments from popular streamers. Below is a timestamped transcript of a stream.
Streamer/channel: {info.get('channel') or 'unknown'}
Stream title: {info.get('title')}
Lines marked [LOUD] had a big spike in volume (screaming, crowd noise, hype).

Pick up to {max_clips} moments that would work as standalone Shorts for viewers who never saw the stream.
Good picks: chaos, crowd reactions, fails, funny lines, rage, surprising interactions, wholesome moments,
cultural moments when traveling. Each clip must:
- be {int(MIN_CLIP)}-{int(MAX_CLIP)} seconds long (prefer 20-45),
- start a second or two before the action and end right after the payoff (no dead air),
- not overlap another pick,
- use times in seconds from this transcript (0 to {total:.0f}).
For each: `hook` = 3-8 word on-screen line shown at the top (caps-friendly, may use 1 emoji, no spoilers of the punchline),
`title` = YouTube Shorts title under 70 characters that names the streamer, `why` = one short sentence,
`score` = 1-10 how likely it goes viral. Order by score, best first.

TRANSCRIPT
{chr(10).join(lines)}"""

    try:
        client = anthropic.Anthropic()
        resp = client.beta.messages.parse(
            model="claude-opus-5-5",
            max_tokens=16000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "medium"},
            messages=[{"role": "user", "content": prompt}],
            output_format=Picks,
        )
    except (anthropic.AuthenticationError, TypeError):
        print("  (Claude: no API credentials - using loudness-based picks instead. See README.)")
        return None
    except anthropic.APIConnectionError:
        print("  (Claude: can't reach the API - using loudness-based picks instead.)")
        return None
    except anthropic.APIStatusError as e:
        print(f"  (Claude API error {e.status_code} - using loudness-based picks instead.)")
        return None
    if resp.stop_reason == "refusal" or resp.parsed_output is None:
        print("  (Claude declined or returned nothing - using loudness-based picks instead.)")
        return None
    return [c.model_dump() for c in resp.parsed_output.clips]


def pick_with_loudness(loud, transcript, max_clips, total):
    """No-API fallback: the loudest peaks, with ~20 s of build-up and ~10 s after."""
    order = sorted(range(len(loud)), key=lambda i: loud[i], reverse=True)
    picks: list[dict] = []
    for i in order:
        if len(picks) >= max_clips or loud[i] < 1.5:
            break
        s, e = max(0.0, i - 20.0), min(total, i + 10.0)
        if any(not (e <= p["start"] or s >= p["end"]) for p in picks):
            continue
        said = " ".join(seg["text"] for seg in transcript if seg["end"] > s and seg["start"] < e)
        picks.append({"start": s, "end": e, "hook": "WAIT FOR IT 😭",
                      "title": said[:60] or f"Moment at {fmt_time(i)}", "why": f"volume spike at {fmt_time(i)}",
                      "score": round(min(10, loud[i] * 3))})
    return picks


def clean_picks(picks, total):
    good = []
    for p in sorted(picks, key=lambda p: -p.get("score", 0)):
        s, e = max(0.0, float(p["start"])), min(total, float(p["end"]))
        if e - s > MAX_CLIP:
            e = s + MAX_CLIP
        if e - s < MIN_CLIP or any(not (e <= g["start"] or s >= g["end"]) for g in good):
            continue
        good.append({**p, "start": round(s, 2), "end": round(e, 2)})
    return good


# ---------------------------------------------------------------- rendering
def ass_time(t: float) -> str:
    t = max(0.0, t)
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def ass_escape(text: str) -> str:
    return text.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ")


def build_ass(transcript, start, end, hook, font, hook_secs) -> str:
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,60,60,560,1
Style: Hook,{font},74,&H00000000,&H00000000,&H00FFFFFF,&H00FFFFFF,1,0,0,0,100,100,0,0,3,22,0,8,70,70,190,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    if hook:
        hook_end = (end - start) if hook_secs <= 0 else min(hook_secs, end - start)
        ev.append(f"Dialogue: 1,{ass_time(0)},{ass_time(hook_end)},Hook,,0,0,0,,{ass_escape(hook.upper())}")

    words = [w for seg in transcript for w in seg.get("words", []) if w["e"] > start and w["s"] < end and w["w"]]
    groups = [words[i:i + 3] for i in range(0, len(words), 3)]
    for g in groups:
        for k, w in enumerate(g):
            s = w["s"] - start
            e = (g[k + 1]["s"] if k + 1 < len(g) else w["e"]) - start
            if e <= s:
                e = s + 0.15
            parts = []
            for j, x in enumerate(g):
                t = ass_escape(x["w"].upper())
                parts.append("{\\c&H00F0FF&\\fscx110\\fscy110}" + t + "{\\r}" if j == k else t)
            ev.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Cap,,0,0,0,,{' '.join(parts)}")
    return head + "\n".join(ev) + "\n"


def video_filter(layout: str) -> str:
    bg = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"boxblur=24:2,eq=brightness=-0.18[bg];")
    if layout == "fill":
        return f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,ass=captions.ass[v]"
    zoom = {"fit": 1.0, "zoom": 1.45}[layout]
    fw = int(W * zoom) // 2 * 2
    return bg + (f"[b]scale={fw}:-2,crop={W}:ih[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2-80,setsar=1,"
                 f"ass=captions.ass[v]")


def pick_music() -> Path | None:
    if not MUSIC.exists():
        return None
    tracks = [p for p in MUSIC.iterdir() if p.suffix.lower() in {".mp3", ".wav", ".m4a", ".ogg", ".flac"}]
    return random.choice(tracks) if tracks else None


def render_clip(video: Path, clip: dict, transcript, outdir: Path, idx: int, args) -> Path:
    start, end = clip["start"], clip["end"]
    dur = end - start
    name = f"{idx:02d}_{slugify(clip['hook'] or clip['title'], 40)}"
    cdir = outdir / name
    cdir.mkdir(parents=True, exist_ok=True)
    (cdir / "captions.ass").write_text(build_ass(transcript, start, end, clip.get("hook", ""),
                                                 args.font, args.hook_seconds), encoding="utf-8")
    music = None if args.no_music else pick_music()
    cmd = ["ffmpeg", "-y", "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", str(video)]
    fc = video_filter(args.layout)
    if music:
        mdur = duration_of(music)
        mstart = random.uniform(0, max(0.0, mdur - dur)) if mdur > dur + 1 else 0
        cmd += ["-stream_loop", "-1", "-ss", f"{mstart:.2f}", "-i", str(music)]
        vol = 10 ** (args.music_db / 20)
        fc += (f";[0:a]aresample=48000,asplit[voice][key];[1:a]aresample=48000,volume={vol:.3f}[m];"
               f"[m][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[duck];"
               f"[voice][duck]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    else:
        fc += ";[0:a]aresample=48000,loudnorm=I=-14:TP=-1.5[a]"
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "clip.mp4"]
    run(cmd, cwd=cdir)
    final = outdir / f"{name}.mp4"
    shutil.move(str(cdir / "clip.mp4"), final)
    clip["file"], clip["music"] = final.name, music.name if music else None
    return final


def write_review(outdir: Path, clips: list[dict], info: dict) -> None:
    lines = [f"# Review: {info.get('title', '')}", "",
             f"Source: {info.get('url') or 'local file'}  ", f"Streamer: {info.get('channel') or '?'}", "",
             "Watch each clip, delete the weak ones, then post the best. Edit `clips.json` and run "
             "`python clipper.py render <clips.json>` to change times or hooks.", ""]
    for i, c in enumerate(clips, 1):
        t = info.get("offset", 0) + c["start"]
        src = f"{info['url']}&t={int(t)}s" if info.get("url") else fmt_time(c["start"])
        credit = info.get("channel") or "the streamer"
        tags = "#" + re.sub(r"\W", "", credit) + " #shorts #stream #clips" if credit else "#shorts"
        lines += [f"## {i}. {c.get('title')}  (score {c.get('score', '?')}/10)",
                  f"- File: `{c.get('file', '(not rendered)')}`  ·  {fmt_time(c['start'])}-{fmt_time(c['end'])}"
                  f" ({c['end'] - c['start']:.0f}s)",
                  f"- Hook: **{c.get('hook')}**", f"- Why: {c.get('why')}",
                  f"- Music: {c.get('music') or 'none'}",
                  "- Description to paste:", "",
                  "  ```", f"  {c.get('title')}", f"  Full stream by {credit}: {src}", f"  {tags}", "  ```", ""]
    (outdir / "review.md").write_text("\n".join(lines), encoding="utf-8")


def render_all(video, clips, transcript, info, outdir, args):
    outdir.mkdir(parents=True, exist_ok=True)
    for i, c in enumerate(clips, 1):
        print(f"  rendering {i}/{len(clips)}: {c.get('hook') or c.get('title')}")
        render_clip(video, c, transcript, outdir, i, args)
    (outdir / "clips.json").write_text(json.dumps(
        {"video": str(video), "info": info, "clips": clips}, indent=2, ensure_ascii=False), encoding="utf-8")
    write_review(outdir, clips, info)
    print(f"\nDone: {len(clips)} clips in {outdir}\nOpen review.md there to approve them.")


# ---------------------------------------------------------------- commands
def cmd_make(args) -> None:
    need("ffmpeg")
    video, info = get_source(args.source, args.section)
    job = Path(info["job"])
    wav = extract_audio(video, job)
    total = duration_of(video)
    loud = loudness_per_second(wav)
    transcript = transcribe(wav, job, args.whisper)

    picks = None if args.no_ai else pick_with_claude(transcript, loud, info, args.max_clips, total)
    if picks is None:
        picks = pick_with_loudness(loud, transcript, args.max_clips, total)
    clips = clean_picks(picks, total)[: args.max_clips]
    if not clips:
        sys.exit("No usable moments found. Try a longer section or --no-ai.")
    print(f"Found {len(clips)} moments.")
    outdir = OUT / f"{slugify(info.get('channel') or 'clips', 20)}_{slugify(info['title'], 40)}"
    render_all(video, clips, transcript, info, outdir, args)


def cmd_render(args) -> None:
    need("ffmpeg")
    data = json.loads(Path(args.clips_json).read_text())
    video, info = Path(data["video"]), data["info"]
    job = Path(info["job"])
    transcript = transcribe(extract_audio(video, job), job, args.whisper)
    clips = clean_picks(data["clips"], duration_of(video))
    render_all(video, clips, transcript, info, Path(args.clips_json).parent, args)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("scan", help="list new streams from streamers.json")
    s.add_argument("--per-channel", type=int, default=5)
    s.add_argument("--peek", action="store_true", help="don't mark anything as seen")
    s.set_defaults(func=cmd_scan)

    def render_opts(p):
        p.add_argument("--layout", choices=["zoom", "fit", "fill"], default="zoom",
                       help="zoom: bigger video on blurred background (default); fit: full frame; fill: crop to 9:16")
        p.add_argument("--font", default="Arial Black")
        p.add_argument("--hook-seconds", type=float, default=0, help="how long the hook shows (0 = whole clip)")
        p.add_argument("--music-db", type=float, default=-20, help="music volume in dB (default -20)")
        p.add_argument("--no-music", action="store_true")
        p.add_argument("--whisper", default="small", help="tiny/base/small/medium/large-v3 (default small)")

    m = sub.add_parser("make", help="stream URL or video file -> clips")
    m.add_argument("source")
    m.add_argument("--section", help="only this part of the stream, e.g. 1:00:00-2:00:00")
    m.add_argument("--max-clips", type=int, default=8)
    m.add_argument("--no-ai", action="store_true", help="skip Claude, pick by volume spikes")
    render_opts(m)
    m.set_defaults(func=cmd_make)

    r = sub.add_parser("render", help="re-render from an edited clips.json")
    r.add_argument("clips_json")
    render_opts(r)
    r.set_defaults(func=cmd_render)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
