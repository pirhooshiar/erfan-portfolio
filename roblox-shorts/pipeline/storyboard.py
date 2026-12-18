"""Storyboard check: every narration line printed under the picture it plays over.

Usage: python3 pipeline/storyboard.py episodes/epNN [out.jpg]

Run it at Gate A (scene images done, BEFORE any animation credits) and again after the edit.
The Hype Editor and the Art Manager read it together: every line must match its picture, in order.
If a line names something (a unibrow, a cupcake, a flagpole) the picture must show it. If it doesn't,
change the line (free) or remake the one image (1 credit) before animating.
Owner, Dec 17: "the unibrow part makes no sense… that was a big slip… we don't want anything like that again."

Needs words.json + shots.json if they exist; otherwise falls back to image_requests.json (name/start/end).
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

EP = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else f'{EP}/storyboard.jpg'
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
W = [w for w in json.load(open(f'{EP}/words.json'))['words'] if w.get('type') == 'word']
if os.path.exists(f'{EP}/shots.json'):
    S = [(s[2], s[0], s[1]) for s in json.load(open(f'{EP}/shots.json'))['shots']]
else:
    R = json.load(open(f'{EP}/image_requests.json'))
    if not all('start' in r for r in R): sys.exit('storyboard: no shots.json and image_requests.json has no start/end: write the shot plan first')
    S = [(r['name'], r['start'], r.get('end')) for r in R]
END = W[-1]['end'] + 1 if W else 0
S = [(n, float(a), float(b) if isinstance(b, (int, float)) else END) for n, a, b in S]

TW, TH, CAP = 240, 427, 120
cols = 6; rows = (len(S) + cols - 1) // cols
sheet = Image.new('RGB', (cols * TW, rows * (TH + CAP)), 'white')
d = ImageDraw.Draw(sheet)
f_small = ImageFont.truetype(FONT, 15); f_tag = ImageFont.truetype(FONT, 13)

def wrap(text, width=26):
    out, line = [], ''
    for w in text.split():
        if len(line) + len(w) + 1 > width: out.append(line); line = w
        else: line = (line + ' ' + w).strip()
    if line: out.append(line)
    return out[:6]

for i, (name, a, b) in enumerate(S):
    x, y = (i % cols) * TW, (i // cols) * (TH + CAP)
    png = f'{EP}/images/{name}.png'
    if os.path.exists(png):
        im = Image.open(png).convert('RGB'); im.thumbnail((TW, TH)); sheet.paste(im, (x, y))
    text = ' '.join(w['text'] for w in W if a <= w['start'] < b)
    d.rectangle([x, y + TH, x + TW - 1, y + TH + CAP - 1], outline='#999')
    d.text((x + 4, y + TH + 3), f'{i + 1}. {name}  {a:.1f}-{b:.1f}s', font=f_tag, fill='#c00')
    for k, ln in enumerate(wrap(text or '(no narration)')):
        d.text((x + 4, y + TH + 20 + k * 16), ln, font=f_small, fill='black')
sheet.save(OUT, quality=85)
print('storyboard:', OUT, f'({len(S)} shots). Check every line against its picture before animating.')
