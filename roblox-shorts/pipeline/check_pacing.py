#!/usr/bin/env python3
"""Flag pacing problems in shots.json before rendering (owner feedback: ep03 lost viewers at ~50 s
because one image stayed on screen for 11 s). Usage: python3 pipeline/check_pacing.py episodes/epNN"""
import json, os, subprocess, sys
ep = sys.argv[1]
shots = json.load(open(f'{ep}/shots.json'))['shots']
bad = 0
end_t = None
for f in ('audio_mix.mp3', 'narration.mp3'):
    if os.path.exists(f'{ep}/{f}'):
        end_t = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                               '-of', 'csv=p=0', f'{ep}/{f}']))
        break
shots = [list(x) for x in shots]
if shots and shots[-1][1] == 'end' and end_t:
    shots[-1][1] = end_t
i = 0
while i < len(shots):
    j = i
    while j + 1 < len(shots) and shots[j + 1][2] == shots[i][2]:
        j += 1
    held = shots[j][1] - shots[i][0] if shots[j][1] != 'end' else None
    if held is not None and held > 4.0:
        bad += 1
        print(f'TOO LONG: {shots[i][2]} held {held:.1f}s ({shots[i][0]:.1f}-{shots[j][1]:.1f}s). Use a new image/clip.')
    i = j + 1
for sh in shots:
    clip = f'{ep}/images/{sh[2]}.mp4'
    if os.path.exists(clip) and isinstance(sh[1], (int, float)):
        cl = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                            '-of', 'csv=p=0', clip]))
        off = sh[10] if len(sh) > 10 else 0
        fx = sh[9] if len(sh) > 9 and isinstance(sh[9], str) else ''
        slow = next((float(x.split(':')[1]) for x in fx.split(';') if x.startswith('slow:')), 1.0)
        if off + (sh[1] - sh[0]) * slow > cl + 0.05:
            bad += 1
            print(f'CLIP OVERRUN: {sh[2]} at {sh[0]:.1f}s, offset {off} + {sh[1]-sh[0]:.1f}s > {cl:.2f}s clip (freezes). Lower the offset.')
print('pacing OK' if not bad else f'{bad} pacing problem(s): fix before rendering')
sys.exit(1 if bad else 0)
