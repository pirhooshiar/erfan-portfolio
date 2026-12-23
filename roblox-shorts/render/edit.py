#!/usr/bin/env python3
"""Edit layer: rendered shots -> finished Short (cuts/whip pans, word captions, voice, SFX, music).

  python3 edit.py shots/part1/edit_piece.json --shots out/part1 --voice narration.mp3 --words words.json \
      --music ../assets/music/private/numbers.mp3 --out out/part1_piece.mp4

Edit JSON (see README "Edit format"):
  shots:   [{file, dur, in: "cut"|"whip"|"dissolve", frames?}]  - dur = seconds on screen; the shot file needs >= 0.15 s
                                               of tail handle; dissolve = a cross-fade of `frames` (default 5) centred
                                               on the cut point (each side lends half; cut points stay frame-exact)
  voice:   {segments: [[a, b], ...]}        - source ranges of the narration to keep (tightens pauses); words follow
  sfx:     [{kind: whoosh|click|murmur|chime|boo|thud, t | t0+t1, vol}]  - all synthesised here, no sample files
  music:   {volume, start}                   - the owner's track goes UNDER the voice (file passed with --music, never committed)
  captions:{y, size, colors?}                - one bold word at a time, white with a black outline (Inter Black, OFL);
                                               colors: {"WORD": "#hex"} paints key words (word as shown, upper case)
  card:    {t0, t1?, y, lines}               - end card; cards: [{t0, t1, y, lines}] optional extra cards (early promo)
"""
import argparse, json, os, subprocess, tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
WHIP = 0.2
# slide left, written out: ffmpeg's own slideleft reads past the edge on its first frame and leaves a green strip
SLIDE = (r"custom:expr='if(lt(X\,W*P)\,if(eq(PLANE\,0)\,a0(X+W*(1-P)\,Y)\,if(eq(PLANE\,1)\,a1(X+W*(1-P)\,Y)\,a2(X+W*(1-P)\,Y)))\,"
         r"if(eq(PLANE\,0)\,b0(X-W*P\,Y)\,if(eq(PLANE\,1)\,b1(X-W*P\,Y)\,b2(X-W*P\,Y))))'")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f'ffmpeg failed: {r.stderr[-2000:]}')


def n_frames(f):
    return int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
                                        'stream=nb_read_packets', '-of', 'csv=p=0', f]).decode().strip().split(',')[0])


def dur_of(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))


# ------------------------------------------------------------------ voice
def cut_voice(src, segments, tmp):
    parts = []
    for i, (a, b) in enumerate(segments):
        p = f'{tmp}/v{i}.wav'
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ss', str(a), '-to', str(b), '-ac', '1', '-ar', str(SR), p])
        parts.append(p)
    lst = f'{tmp}/v.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    out = f'{tmp}/voice.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out])
    return out


def map_words(words, segments):
    """Scribe words -> times on the tightened timeline."""
    out, off = [], 0.0
    ws = [w for w in words['words'] if w['type'] == 'word']
    for a, b in segments:
        for w in ws:
            if a <= w['start'] < b:
                out.append(dict(text=w['text'], start=w['start'] - a + off, end=min(w['end'], b) - a + off))
        off += b - a
    return out


# ------------------------------------------------------------------ SFX (synthesised)
def env(n, att, rel):
    e = np.ones(n)
    a, r = int(att * SR), int(rel * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r) ** 2
    return e


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)


def sfx_whoosh(rng):
    n = int(0.42 * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    for k, (lo, hi) in enumerate([(300, 900), (700, 1800), (1500, 3500), (2500, 6000)]):  # sweep up through bands
        band = bp(noise, lo, hi)
        centre = 0.1 + 0.07 * k
        out += band * np.exp(-((t - centre) / 0.07) ** 2)
    return out / (np.abs(out).max() + 1e-9) * 0.7


def sfx_click(rng):
    n = int(0.12 * SR); t = np.arange(n) / SR
    tick = np.sin(2 * np.pi * 2600 * t) * np.exp(-t / 0.006) + 0.5 * rng.standard_normal(n) * np.exp(-t / 0.002)
    tick2 = np.roll(np.sin(2 * np.pi * 1900 * t) * np.exp(-t / 0.005), int(0.055 * SR)) * 0.6
    return (tick + tick2) * 0.5


def sfx_chime(rng):
    n = int(1.0 * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    for k, f in enumerate([1568, 2093, 2637, 3136]):
        d = int(k * 0.06 * SR)
        s = np.sin(2 * np.pi * f * t[:n - d]) * np.exp(-t[:n - d] / 0.35)
        out[d:] += s * (0.8 - 0.12 * k)
    return out * 0.25


def sfx_thud(rng):
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = 90 * np.exp(-t / 0.15) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12) * 0.8 + bp(rng.standard_normal(n), 200, 1200) * np.exp(-t / 0.03) * 0.3


def sfx_murmur(rng, length):
    n = int(length * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    for v in range(14):  # many 'voices': band-limited noise with syllable-rate amplitude wobble
        lo = rng.uniform(180, 420); band = bp(rng.standard_normal(n), lo, lo * rng.uniform(2.2, 3.5))
        rate = rng.uniform(2.5, 5.5)
        am = np.clip(np.sin(2 * np.pi * rate * t + rng.uniform(0, 6)) + rng.uniform(-0.2, 0.5), 0, None)
        out += band * am
    out = sosfilt(butter(2, 2500, btype='low', fs=SR, output='sos'), out)
    return out / (np.abs(out).max() + 1e-9) * 0.5 * env(n, 0.3, 0.4)


def sfx_boo(rng, length):
    n = int(length * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    for v in range(10):  # low 'oooo' voices with drifting pitch
        f0 = rng.uniform(110, 210) * (1 - 0.08 * t / length) + 3 * np.sin(2 * np.pi * rng.uniform(4, 6) * t)
        ph = 2 * np.pi * np.cumsum(f0) / SR
        out += (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * rng.uniform(0.5, 1)
    out = sosfilt(butter(2, 900, btype='low', fs=SR, output='sos'), out)
    return out / (np.abs(out).max() + 1e-9) * 0.5 * env(n, 0.25, 0.5)


def sfx_puff(rng):  # soft "fwump" (cotton candy, dust)
    n = int(0.7 * SR); t = np.arange(n) / SR
    body = sosfilt(butter(2, 700, btype='low', fs=SR, output='sos'), rng.standard_normal(n)) * np.exp(-t / 0.18)
    return body / (np.abs(body).max() + 1e-9) * 0.8 + np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.09) * 0.4


def sfx_ting(rng):  # single bright spark
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 3520 * t) + 0.5 * np.sin(2 * np.pi * 5280 * t)) * np.exp(-t / 0.4) * 0.3


def sfx_creak(rng):  # metal creak: slow-wobbling low saw, band-passed
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 140 + 40 * np.sin(2 * np.pi * 1.3 * t) + 25 * rng.standard_normal(n).cumsum() / np.sqrt(n)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return bp(saw, 300, 2200) * env(n, 0.08, 0.3) * 0.5


def sfx_screech(rng):  # tyre squeal for the truck stop
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 1900 - 500 * t
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(rng.standard_normal(n), 1500, 4500) * 0.4) * env(n, 0.02, 0.25) * 0.5


def build_sfx(spec, total, path):
    rng = np.random.default_rng(7)
    mix = np.zeros(int((total + 1) * SR))
    for s in spec:
        k = s['kind']
        if k in ('murmur', 'boo'):
            snd = (sfx_murmur if k == 'murmur' else sfx_boo)(rng, s['t1'] - s['t0']); t = s['t0']
        else:
            snd = {'whoosh': sfx_whoosh, 'click': sfx_click, 'chime': sfx_chime, 'thud': sfx_thud, 'puff': sfx_puff, 'ting': sfx_ting,
                   'creak': sfx_creak, 'screech': sfx_screech}[k](rng); t = s['t']
            if k == 'whoosh': t -= 0.17  # peak lands on the cut
        i = max(0, int(t * SR)); snd = snd[: len(mix) - i]
        mix[i:i + len(snd)] += snd * s.get('vol', 1.0)
    wavfile.write(path, SR, (np.clip(mix[: int(total * SR)], -1, 1) * 32767).astype(np.int16))


# ------------------------------------------------------------------ captions
def caption_png(word, path, size=104, scale=1.0, color=None):
    f = ImageFont.truetype(FONT, int(size * scale))
    sw = max(4, int(size * scale * 0.1))
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    l, t, r, b = d0.textbbox((0, 0), word, font=f, stroke_width=sw)
    im = Image.new('RGBA', (r - l + 16, b - t + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((8 - l + 3, 8 - t + 7), word, font=f, fill=(0, 0, 0, 120), stroke_width=sw, stroke_fill=(0, 0, 0, 120))  # drop shadow
    d.text((8 - l, 8 - t), word, font=f, fill=color or (255, 255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    im.save(path)
    return im.size


EMOJI_FONTS = ['/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 'C:/Windows/Fonts/seguiemj.ttf']


def is_emoji(ch):
    return ord(ch) >= 0x2190 and not ch.isalnum()


def line_img(ln):
    """One card line as an RGBA image: Inter Black text with a black outline; emoji characters (e.g. "\U0001F4CF or
    \U0001F451?") are drawn from a colour emoji font (Noto Color Emoji is a bitmap font: drawn at 109 px, then scaled)."""
    size, col = ln.get('size', 70), ln.get('color', '#ffffff')
    f = ImageFont.truetype(FONT, size)
    runs = []
    for ch in ln['text']:
        e = is_emoji(ch)
        if runs and runs[-1][0] == e:
            runs[-1][1] += ch
        else:
            runs.append([e, ch])
    parts = []
    for e, txt in runs:
        if e:
            for fp in EMOJI_FONTS:
                if os.path.exists(fp):
                    break
            ef = ImageFont.truetype(fp, 109)
            l, t, r, b = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), txt, font=ef, embedded_color=True)
            im = Image.new('RGBA', (r - l + 4, b - t + 4), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((2 - l, 2 - t), txt, font=ef, embedded_color=True)
            k = size * 1.05 / 109
            parts.append(im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS))
        else:
            l, t, r, b = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), txt, font=f, stroke_width=6)
            im = Image.new('RGBA', (r - l + 4, b - t + 4), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((2 - l, 2 - t), txt, font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0, 255))
            parts.append(im)
    w, h = sum(q.width for q in parts), max(q.height for q in parts)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    x = 0
    for q in parts:
        out.alpha_composite(q, (x, (h - q.height) // 2)); x += q.width
    return out


def card_png(card, W, path):
    """Card (code-drawn text, never AI): rounded dark panel with a gold border and stacked lines (emoji allowed)."""
    rows = [line_img(ln) for ln in card['lines']]
    pw = min(W - 80, max(r.width for r in rows) + 120); ph = sum(r.height for r in rows) + 40 * (len(rows) - 1) + 110
    im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, pw - 5, ph - 5), radius=46, fill=(20, 18, 34, 220), outline=(255, 205, 64, 255), width=8)
    y = 55
    for r in rows:
        if r.width > pw - 40:
            r = r.resize((pw - 40, int(r.height * (pw - 40) / r.width)), Image.LANCZOS)
        im.alpha_composite(r, ((pw - r.width) // 2, y))
        y += r.height + 40
    im.save(path)
    return im.size


def clean(w):
    w = w.strip(':')  # a clock time keeps its colon ("8:00"), any other colon goes
    return ''.join(c for i, c in enumerate(w) if c.isalnum() or c in "'’" or (c == '-' and 0 < i < len(w) - 1 and w[i - 1].isalpha() and w[i + 1].isalpha()) or (c == ':' and w.count(':') == 1 and w.replace(':', '').strip('.,!?"').isdigit())).upper()


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('edit'); ap.add_argument('--shots', required=True); ap.add_argument('--voice', required=True)
    ap.add_argument('--words', required=True); ap.add_argument('--music'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    E = json.load(open(a.edit))
    W, H = E.get('size', [1080, 1920]); fps = E.get('fps', 30)
    tmp = tempfile.mkdtemp()
    shots = E['shots']

    # --- picture: trims, cuts, whip pans. Frame-exact: every length is a whole number of frames and the cut points
    # are kept as running frame counts. (trim=0:L with L = 0.8334 s keeps 26 frames, not 25: over ~50 such cuts the
    # picture drifted ~1 s behind the voice and captions, cuts landed late and the end was chopped by -t.)
    inputs, flt, cuts = [], [], []
    wf = round(WHIP * fps)
    tail_f = round(E.get('tail', 0) * fps)
    acc, prev = 0.0, 0
    for s in shots:  # frames on screen: cut points rounded on the running time, so rounding never accumulates
        acc += s['dur']; cut = max(prev + 1, round(acc * fps)); s['_n'] = cut - prev; prev = cut
    total_f = sum(s['_n'] for s in shots) + tail_f
    total = total_f / fps
    def tf(s):  # transition frames INTO shot s: whip = WHIP, dissolve = "frames" (default 5), cut = 0
        return wf if s.get('in') == 'whip' else (int(s.get('frames', 5)) if s.get('in') == 'dissolve' else 0)
    for i, s in enumerate(shots):
        nxt_tf = tf(shots[i + 1]) if i + 1 < len(shots) else 0
        N = s['_n'] + nxt_tf // 2 + (tf(s) - tf(s) // 2) + (tail_f if i == len(shots) - 1 else 0)
        src = os.path.join(a.shots, s['file'])
        have = n_frames(src)
        if N > have - 1:  # the last rendered frame can be foreign (see continuity.py foreign_last_frame): never show it
            print(f'! {s["file"]}: the cut needs {N} frames, the shot has {have} (last one unused): holding its last good frame')
        use = min(N, max(1, have - 1))
        hold = f',tpad=stop_mode=clone:stop={N - use}' if N > use else ''
        inputs += ['-i', src]
        flt.append(f'[{i}:v]fps={fps},trim=start_frame=0:end_frame={use},setpts=PTS-STARTPTS{hold},format=yuv420p,settb=1/{fps}[s{i}]')
        s['_N'] = N
    chain, Nc = 's0', shots[0]['_N']
    F = shots[0]['_n']
    for i in range(1, len(shots)):
        s = shots[i]
        if s.get('in') in ('whip', 'dissolve'):  # both overlap the shots by tf frames centred on the cut point
            k = tf(s); off = (Nc - k) / fps
            kind = SLIDE if s['in'] == 'whip' else 'fade'
            flt.append(f'[{chain}][s{i}]xfade=transition={kind}:duration={k / fps:.4f}:offset={off:.4f},settb=1/{fps}[c{i}]')
            if s['in'] == 'whip': cuts.append(F / fps)
            Nc = Nc + s['_N'] - k
        else:
            flt.append(f'[{chain}][s{i}]concat=n=2:v=1:a=0,settb=1/{fps}[c{i}]')
            Nc += s['_N']
        chain = f'c{i}'; F += s['_n']
    if cuts:  # horizontal smear across each whip
        en = '+'.join(f'between(t,{c - WHIP / 2 - 0.02:.3f},{c + WHIP / 2 + 0.02:.3f})' for c in cuts)
        flt.append(f"[{chain}]gblur=sigma=26:sigmaV=0.6:enable='{en}'[cb]"); chain = 'cb'

    # --- punch zooms: "punch": [t | [t, strength], ...]: the picture snaps in on the beat and eases back in ~0.3 s
    if E.get('punch'):
        zt, xt, yt = [], [], []
        for q in E['punch']:
            q = q if isinstance(q, list) else [q]
            pt, st, shake = q[0], (q[1] if len(q) > 1 else 0.08), len(q) > 2 and q[2]
            f0 = round(pt * fps); n, dec = (20, 0.15) if shake else (12, 0.28)
            # max(0, ...): without it exp() overflows to inf (and 0 * inf = nan) far before the punch
            z = f'{st / 2:.4f}*between(on,{f0},{f0 + n})*exp(-{dec}*max(0,on-{f0}))'; zt.append(z)
            if shake:  # "shake" ([t, strength, 1]): the ground trembles (slow enough not to look like dropped frames); it never moves further than the zoom hides
                xt.append(f'0.8*{z}*sin((on-{f0})*1.15)'); yt.append(f'0.8*{z}*cos((on-{f0})*1.45)')
        k, dx, dy = ('(' + ('+'.join(v) or '0') + ')' for v in (zt, xt, yt))
        flt.append(f"[{chain}]perspective=x0='W*({k}+{dx})':y0='H*({k}+{dy})':x1='W*(1-{k}+{dx})':y1='H*({k}+{dy})':"
                   f"x2='W*({k}+{dx})':y2='H*(1-{k}+{dy})':x3='W*(1-{k}+{dx})':y3='H*(1-{k}+{dy})':"
                   f"interpolation=cubic:eval=frame[cp]"); chain = 'cp'

    # --- audio: voice (tightened), sfx, music
    voice = cut_voice(a.voice, E['voice']['segments'], tmp)
    words = map_words(json.load(open(a.words)), E['voice']['segments'])
    sfx = f'{tmp}/sfx.wav'; build_sfx(E.get('sfx', []), total, sfx)
    n_in = len(shots)
    inputs += ['-i', voice, '-i', sfx]
    vi, si = n_in, n_in + 1
    amix = [f'[{vi}:a]adelay={int(E["voice"].get("delay", 0) * 1000)}|{int(E["voice"].get("delay", 0) * 1000)},apad=whole_dur={total:.3f}[va]',
            f'[{si}:a]atrim=0:{total:.3f}[sa]']
    mixin = '[va][sa]'; n_mix = 2
    if a.music:
        mu = E.get('music', {})
        inputs += ['-ss', str(mu.get('start', 0)), '-i', a.music]
        mi = n_in + 2
        amix.append(f'[{mi}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume={mu.get("volume", 0.15)},afade=t=in:d=0.3,afade=t=out:st={total - 0.5:.3f}:d=0.5[ma]')
        mixin += '[ma]'; n_mix = 3
    amix.append(f'{mixin}amix=inputs={n_mix}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5,aresample={SR}[aout]')

    # --- captions: one word at a time with a 2-frame pop, baked into one full-frame RGBA track (concat demuxer)
    cap = E.get('captions', {})
    y_c = cap.get('y', 0.6) * H
    y_at = cap.get('y_at', [])  # [[t0, t1, y], ...]: move captions off a face in these shots
    events = []  # (t0, t1, png)
    blank = f'{tmp}/blank.png'; Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(blank)
    for j, w in enumerate(words):
        txt = clean(w['text'])
        if not txt: continue
        end = words[j + 1]['start'] if j + 1 < len(words) and words[j + 1]['start'] - w['end'] < 0.45 else w['end'] + 0.3
        y_of = lambda t: next((y * H for a, b, y in y_at if a <= t < b), y_c)
        yw = y_of(w['start'])
        # a word that hangs over a cut into a shot with another caption height: end it at the cut, or (if it only just
        # appeared) show it at the new height, so it never sits on the next shot's face
        cut = next((q for q in sorted(q for r in y_at for q in r[:2]) if w['start'] < q < end - 1e-3 and y_of(q) != yw), None)
        if cut is not None and cut - w['start'] >= 0.2: end = cut
        elif cut is not None: yw = y_of(cut)
        col = cap.get('colors', {}).get(txt)
        b = cap.get('big', 1.0) if col else 1.0  # "big": key (coloured) words are drawn this much larger and pop harder
        if b > 1.0:  # a long key word may never touch the screen edges, not even at the top of its pop
            b = min(b, max(1.001, b * 0.92 * W / caption_png(txt, f'{tmp}/fit.png', cap.get('size', 104), b * 1.22, col)[0]))
        ws = w['start']; f1 = 1 / fps
        steps = [(1.14, ws, ws + 2 * f1), (1.0, ws + 2 * f1, end)] if b == 1.0 else \
                [(b * 0.75, ws, ws + f1), (b * 1.22, ws + f1, ws + 2 * f1), (b * 1.1, ws + 2 * f1, ws + 3 * f1), (b, ws + 3 * f1, end)]
        for sc, t0, t1 in steps:
            t1 = min(t1, end)
            if t1 <= t0: continue
            wp = f'{tmp}/w{j}_{sc}.png'; cw, ch = caption_png(txt, wp, cap.get('size', 104), sc, col)
            full = Image.new('RGBA', (W, H), (0, 0, 0, 0)); full.paste(Image.open(wp), ((W - cw) // 2, int(yw - ch / 2)))
            fp = f'{tmp}/f{j}_{sc}.png'; full.save(fp); events.append((t0, t1, fp))
    lines, t = [], 0.0
    for t0, t1, fp in events:
        if t0 > t: lines += [f"file '{blank}'", f'duration {t0 - t:.4f}']
        lines += [f"file '{fp}'", f'duration {t1 - max(t, t0):.4f}']; t = t1
    lines += [f"file '{blank}'", f'duration {max(0.1, total - t):.4f}', f"file '{blank}'"]
    open(f'{tmp}/cap.txt', 'w').write('\n'.join(lines) + '\n')
    ci = n_in + (3 if a.music else 2)
    inputs += ['-f', 'concat', '-safe', '0', '-i', f'{tmp}/cap.txt']
    flt.append(f'[{ci}:v]fps={fps},format=rgba[cap];[{chain}][cap]overlay=0:0:shortest=0[vout]'); chain = 'vout'

    # cards: optional mid-video cards (e.g. an early promo for the free item) plus the end card; each pops in with a
    # short fade, and a card with an explicit t1 before the end also fades out
    cards = list(E.get('cards', [])) + ([E['card']] if E.get('card') else [])
    for k, card in enumerate(cards):
        cp = f'{tmp}/card{k}.png'; cw, ch = card_png(card, W, cp)
        ki = ci + 1 + k
        inputs += ['-loop', '1', '-t', f'{total:.3f}', '-i', cp]
        t0, t1 = card['t0'], card.get('t1', total)
        fo = f',fade=t=out:st={t1 - 0.25:.3f}:d=0.25:alpha=1' if t1 < total - 0.3 else ''
        flt.append(f"[{ki}:v]format=rgba,fade=t=in:st={t0:.3f}:d=0.25:alpha=1{fo}[kc{k}];"
                   f"[{chain}][kc{k}]overlay=(W-w)/2:{int(card.get('y', 0.3) * H - ch / 2)}:enable='between(t,{t0:.3f},{t1:.3f})'[vcard{k}]")
        chain = f'vcard{k}'

    graph = ';'.join(flt + amix)
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', graph, '-map', f'[{chain}]', '-map', '[aout]',
         '-t', f'{total:.3f}', '-r', str(fps), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', a.out])
    json.dump(words, open(os.path.splitext(a.out)[0] + '_words.json', 'w'), indent=0)
    print(f'{a.out}: {dur_of(a.out):.2f} s, {len(words)} caption words, whips at {cuts}')


if __name__ == '__main__':
    main()
