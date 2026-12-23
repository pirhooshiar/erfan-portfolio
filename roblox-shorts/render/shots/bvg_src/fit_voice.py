#!/usr/bin/env python3
"""Prepare a new read of the same script for assemble_chicken.py --old-words: fit_voice.py old_stt.json new.mp3 new_stt.json tempo out.mp3 out_stt.json"""
import json, subprocess, sys
key = lambda w: "".join(c for c in w["text"].lower() if c.isalnum())
words = lambda p: [w for w in json.load(open(p))["words"] if w["type"] == "word"]
old, mp3, tempo = words(sys.argv[1]), sys.argv[2], float(sys.argv[4]); new = []
for w in words(sys.argv[3]):  # "steal an egg" is often heard as "stealing egg"
    if key(w) == "stealing":
        m = w["start"] + (w["end"] - w["start"]) * .62; new += [dict(w, text="steal", end=m), dict(w, text="an", start=m)]
    else: new.append(w)
assert [key(w) for w in old] == [key(w) for w in new]
lead = max(0, new[0]["start"] - .06)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{lead:.3f}", "-i", mp3, "-af", f"atempo={tempo},acompressor=threshold=-20dB:ratio=3:attack=4:release=80:makeup=2,alimiter=limit=0.92", "-b:a", "192k", sys.argv[5]], check=True)
json.dump({"words": [dict(w, start=(w["start"] - lead) / tempo, end=(w["end"] - lead) / tempo) for w in new]}, open(sys.argv[6], "w"))
