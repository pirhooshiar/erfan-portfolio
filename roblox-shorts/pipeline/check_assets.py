#!/usr/bin/env python3
# Paid-asset check: every clip we paid for must play in the final cut.
# Usage: python3 pipeline/check_assets.py episodes/epNN   (exit 1 = FAIL)
# Fails when:
#  - a clip in tests/ or images/ (*.mp4) is not used by any shot in shots.json
#    (a test clip counts as used once it is copied to images/<shot name>.mp4)
#  - a shot shows a still while a clip for that same shot exists in tests/
import json, os, sys, glob
EP = sys.argv[1].rstrip('/')
d = json.load(open(f'{EP}/shots.json')); S = d['shots'] if isinstance(d, dict) else d
names = {s[2] for s in S}
used_clips = {n for n in names if os.path.exists(f'{EP}/images/{n}.mp4')}
bad = []
for p in sorted(glob.glob(f'{EP}/images/*.mp4')):
    n = os.path.basename(p)[:-4]
    if n not in names:
        bad.append(f'images/{n}.mp4 is paid for but no shot uses it')
for p in sorted(glob.glob(f'{EP}/tests/*.mp4')):
    base = os.path.basename(p)[:-4]
    match = [n for n in names if n in base]
    if not match:
        bad.append(f'tests/{base}.mp4 matches no shot: use it or write in LOG.md why it was dropped')
    for n in match:
        if n not in used_clips:
            bad.append(f'tests/{base}.mp4 exists but shot "{n}" still shows a still: copy it to images/{n}.mp4')
print(f'clips playing: {len(used_clips)}  shots: {len(S)}')
for b in bad: print('FAIL:', b)
print('PASS: every paid clip is in the cut' if not bad else 'FAIL: paid clips missing from the cut')
sys.exit(1 if bad else 0)
