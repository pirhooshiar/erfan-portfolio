#!/usr/bin/env python3
"""Reel cover: grabs a frame (or uses an image), adds a 2-line headline, and
writes the 1080x1920 cover plus a 3:4 preview of how it crops on the profile grid.

Usage:
  python3 cover.py --in reel.mp4 --t 0.6 --title "CLAUDE RUNS|MY INSTAGRAM" \
      [--accent-line 2] [--sub "Day 1 · 0 followers"] [--accent "#FF5A4E"] --out cover.jpg

'|' in --title splits lines. --accent-line N puts that line on an accent block.
Keep the headline to 2 lines and under ~6 words: it has to read at thumbnail size.
"""
import argparse, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.normpath(os.path.join(HERE, '..', 'fonts'))
W, H = 1080, 1920


def ass_color(hexc):
    h = hexc.lstrip('#')
    return f'&H00{h[4:6]}{h[2:4]}{h[0:2]}'.upper()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--t', type=float, default=0.5)
    ap.add_argument('--title', required=True)
    ap.add_argument('--sub')
    ap.add_argument('--accent', default='#FF5A4E')
    ap.add_argument('--accent-line', type=int, default=0)
    ap.add_argument('--out', default='cover.jpg')
    ap.add_argument('--zoom', type=float, default=1.12, help='punch in so the face is bigger on the cover')
    ap.add_argument('--y', type=int, default=390, help='centre of the first headline line; raise it if text hits the face')
    a = ap.parse_args()

    acc = ass_color(a.accent)
    lines = [l.strip().upper() for l in a.title.split('|')]
    # Headline sits on the upper background, above the face, inside the 3:4 grid crop (y 240-1680).
    ev, y0, step = [], a.y, 128
    for i, l in enumerate(lines):
        y = y0 + i * step
        if a.accent_line == i + 1:
            ev.append(f'Dialogue: 0,0:00:00.00,0:00:05.00,Box,,0,0,0,,{{\\pos(540,{y})\\3c{acc}\\4c{acc}}}{l}')
        else:
            ev.append(f'Dialogue: 0,0:00:00.00,0:00:05.00,Head,,0,0,0,,{{\\pos(540,{y})}}{l}')
    if a.sub:
        ev.append(f'Dialogue: 0,0:00:00.00,0:00:05.00,Sub,,0,0,0,,{{\\pos(540,{y0 - 115})}}{a.sub.upper()}')
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Head,Archivo Black,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,10,5,5,40,40,0,1
Style: Box,Archivo Black,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,3,20,0,5,40,40,0,1
Style: Sub,Archivo Black,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,6,3,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev) + '\n'
    tmp = tempfile.mkdtemp(prefix='cover-')
    ap_ = os.path.join(tmp, 'c.ass')
    open(ap_, 'w', encoding='utf-8').write(ass)
    is_img = a.inp.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))
    seek = [] if is_img else ['-ss', str(a.t)]
    zw, zh = int(W * a.zoom) // 2 * 2, int(H * a.zoom) // 2 * 2
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"scale={zw}:{zh}:flags=lanczos,crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.42,"
          f"eq=contrast=1.10:saturation=1.04:brightness=-0.015:gamma=0.97,"
          f"colorbalance=rs=-0.02:bs=0.04:rh=0.03:bh=-0.02,vignette=angle=PI/4.2,"
          f"subtitles='{ap_}':fontsdir='{FONTS}'")
    r = subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *seek, '-i', a.inp,
                        '-frames:v', '1', '-vf', vf, '-q:v', '2', a.out], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    grid = os.path.splitext(a.out)[0] + '-grid.jpg'
    subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', a.out,
                    '-vf', 'crop=1080:1440:0:240', '-q:v', '3', grid], check=True)
    print('wrote', a.out, 'and', grid)


if __name__ == '__main__':
    main()
