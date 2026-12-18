#!/usr/bin/env python3
# Frame Checker contact sheets: one sheet per shot from final.mp4 at 4 fps, captioned with the line.
# Usage: python3 pipeline/qc_sheets.py episodes/epNN [outdir]
# Check EVERY frame: ball count, what body part touches the ball, goal/keeper visible when a goal is scored,
# keeper count, fake text on boards/screens/props, hands/fingers, skin, and that the action matches the line.
import json, os, subprocess, sys
EP = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else f'{EP}/.qc'
os.makedirs(OUT, exist_ok=True)
dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{EP}/final.mp4']))
shots = json.load(open(f'{EP}/shots.json'))['shots']
groups = []
for s in shots:
    end = dur if s[1] == 'end' else s[1]
    if groups and groups[-1][2] == s[2]: groups[-1][1] = end
    else: groups.append([s[0], end, s[2]])
for st, en, n in groups:
    k = max(1, int((en - st) * 4)); cols = min(8, k); rows = (k + cols - 1) // cols
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-to',str(en),'-i',f'{EP}/final.mp4','-vf',
                    f'fps=4,scale=180:-1,tile={cols}x{rows}','-frames:v','1',f'{OUT}/{st:05.1f}_{n}.jpg'], check=True)
print(f'{len(groups)} sheets in {OUT}')
