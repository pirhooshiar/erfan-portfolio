"""Find frames torn by a prop or light swap (motion blur across a one-frame jump) inside rendered shots, and heal them.
python3 swap_check.py <dir> [--sheet out.jpg] [--fix shot:frame[,frame] ...]
A shot is listed where one step between frames is far bigger than its usual step. Look at the sheet; if the frames at
the jump are smeared, --fix replaces them with the nearest clean frame (first half <- before, second half <- after)."""
import sys, glob, os, argparse, subprocess
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
W, H = 180, 320
def frames(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
def scan(f):
    a = frames(f)
    d = np.abs(np.diff(a.astype(np.int16), axis=0)).mean((1, 2, 3))
    if len(d) < 4: return f, a, []
    out = []
    for i in range(len(d)):
        near = np.concatenate([d[max(0, i - 6):max(0, i - 1)], d[i + 2:i + 7]])
        if d[i] > 3.0 and d[i] > 3.0 * (np.median(near) + .3): out.append(i)
    return f, a, out
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('dir'); p.add_argument('--sheet'); p.add_argument('--fix', nargs='*'); o = p.parse_args()
    if o.fix:
        for q in o.fix:
            k, fr = q.split(':'); fr = sorted(int(x) for x in fr.split(',')); f = glob.glob(f'{o.dir}/{k}*.mp4')[0]
            half = (len(fr) + 1) // 2; lo, hi = fr[0] - 1, fr[-1] + 1
            n = len(frames(f)); idx = list(range(n))
            for j, x in enumerate(fr): idx[x] = lo if j < half and lo >= 0 or hi >= n else hi
            sel = 'n'
            for x in fr: sel = f'if(eq(n\\,{x})\\,{idx[x]}\\,{sel})'
            # freezeframes: replace frames first..last of stream 0 by one frame of stream 1
            g, last = [], '[0:v]split=%d%s' % (len(fr) + 1, ''.join(f'[i{j}]' for j in range(len(fr) + 1)))
            cur = 'i0'
            for j, x in enumerate(fr):
                g.append(f'[{cur}][i{j + 1}]freezeframes=first={x}:last={x}:replace={idx[x]}[o{j}]'); cur = f'o{j}'
            t = f'{f}.tmp.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-filter_complex', ';'.join([last] + g), '-map', f'[{cur}]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '10', '-pix_fmt', 'yuv420p', t], check=True)
            assert len(frames(t)) == n; os.replace(t, f); print('healed', k, fr)
        sys.exit()
    rows = []
    with ThreadPoolExecutor(4) as ex:
        for f, a, out in ex.map(scan, sorted(glob.glob(f'{o.dir}/*.mp4'))):
            grp = []
            for i in out:
                if grp and i - grp[-1][-1] <= 2: grp[-1].append(i)
                else: grp.append([i])
            for g in grp:
                print(os.path.basename(f)[:-4], 'steps', [f'{i}>{i + 1}' for i in g]); rows.append((os.path.basename(f)[:-4], a, g[0]))
    if o.sheet and rows:
        s = Image.new('RGB', (W * 12, (H + 14) * ((len(rows) + 1) // 2))); dr = ImageDraw.Draw(s)
        for r, (n, a, i) in enumerate(rows):
            x0, y0 = (r % 2) * W * 6, r // 2 * (H + 14)
            for j in range(6):
                k = i - 1 + j
                if 0 <= k < len(a): s.paste(Image.fromarray(a[k]), (x0 + j * W, y0 + 14)); dr.text((x0 + j * W + 4, y0 + 1), f'{n} f{k}', fill='yellow')
        s.save(o.sheet, quality=80)
