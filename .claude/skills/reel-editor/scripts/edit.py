#!/usr/bin/env python3
"""Reel editor: raw talking-head clip in, finished 9:16 Instagram Reel out.

What it does, in order:
  1. Finds the pauses and cuts them out (jump cuts).
  2. Crops to 9:16 at 1080x1920, 30 fps.
  3. Splits the cuts into ~1.8 s zoom shots: alternating 1.0x / 1.1x framing,
     a stronger punch-in on the hook and the payoff, and a slow push-in inside
     every shot so the frame never sits still.
  4. Burns in bold word-group captions that pop in; the word being spoken turns
     accent and grows, key words stay accent.
  5. Optional goal progress bar, text overlays, pop-in text cards (quotes,
     stakes, teasers) and an end card.
  6. Speeds up to 1.08x (pitch kept), cleans the voice, adds whoosh/pop sound
     effects on punch-ins and cards, optionally ducks music, -14 LUFS.
  7. Exports H.264/AAC, faststart, ready to upload.

Usage:
  python3 edit.py --in raw.mp4 --out reel.mp4 --script script.txt \
      [--accent-words "zero,hundred,legit"] [--accent "#FF5A4E"] \
      [--overlay "0 / 2,000|0.0|3.0"] [--endcard "Follow for day 2"] \
      [--music track.mp3] [--music-db -20] [--words words.json] \
      [--noise -35] [--min-pause 0.35] [--pad 0.08] [--no-cuts] [--dry-run]

--words takes a word-level transcript (list of {"w","start","end"} in the RAW
clip's time). Without it, captions are timed from --script across the speech
that survives the cuts, which is accurate when the take follows the script.
"""
import argparse, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.normpath(os.path.join(HERE, '..', 'fonts'))
FONT_NAME = 'Archivo Black'
W, H, FPS = 1080, 1920, 30


def run(cmd, capture=False):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        sys.exit(f'ffmpeg failed: {" ".join(cmd[:6])} ...')
    return r


def probe(path):
    r = run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_streams', '-show_format', path])
    j = json.loads(r.stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    has_a = any(s['codec_type'] == 'audio' for s in j['streams'])
    w, h = int(v['width']), int(v['height'])
    rot = 0
    for sd in v.get('side_data_list', []):
        if 'rotation' in sd:
            rot = abs(int(sd['rotation']))
    rot = rot or abs(int(v.get('tags', {}).get('rotate', 0)))
    if rot in (90, 270):
        w, h = h, w
    return w, h, float(j['format']['duration']), has_a


def speech_segments(path, dur, noise, min_pause, pad):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af',
                        f'silencedetect=noise={noise}dB:d={min_pause}', '-f', 'null', '-'],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', r.stderr)]
    ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r.stderr)]
    sil = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
    keep, t = [], 0.0
    for s, e in sil:
        if s > t:
            keep.append([max(0.0, t - pad), min(dur, s + pad)])
        t = e
    if t < dur:
        keep.append([max(0.0, t - pad), dur])
    merged = []
    for s, e in keep:
        if e - s < 0.15:
            continue
        if merged and s - merged[-1][1] < 0.12:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    return merged or [[0.0, dur]]


FILLERS = {'um', 'uh', 'umm', 'uhh', 'erm', 'er', 'ah', 'hmm', 'mm'}


def bare(w):
    return re.sub(r'[^\w$%]', '', w).lower()


def in_drops(t, drops):
    return any(s <= t <= e for s, e in drops)


def segments_from_words(words, dur, min_pause, pad, drops, cut_fillers):
    """Cut on the gaps between spoken words: tighter and more reliable than a noise gate."""
    segs, kept, removed_since = [], [], False
    for w in words:
        if in_drops((w['start'] + w['end']) / 2, drops) or (cut_fillers and bare(w['w']) in FILLERS):
            removed_since = True
            continue
        kept.append(w)
        s, e = max(0.0, w['start'] - pad), min(dur, w['end'] + pad)
        if segs and not removed_since and w['start'] - (segs[-1][1] - pad) < min_pause:
            segs[-1][1] = max(segs[-1][1], e)
        else:
            if segs and s < segs[-1][1]:  # removed word sat in a tight gap: split at the midpoint
                mid = (segs[-1][1] - pad + w['start']) / 2
                segs[-1][1], s = mid, mid
            segs.append([s, e])
        removed_since = False
    for ds, de in drops:  # trim any padding that leaks into a dropped range
        for sg in segs:
            if sg[0] < ds < sg[1] and sg[0] < ds:
                sg[1] = min(sg[1], ds) if sg[1] - ds < 0.3 else sg[1]
            if sg[0] < de < sg[1]:
                sg[0] = max(sg[0], de) if de - sg[0] < 0.3 else sg[0]
    return [x for x in segs if x[1] - x[0] >= 0.12] or [[0.0, dur]], kept


def subtract(keep, drops):
    out = []
    for s, e in keep:
        parts = [[s, e]]
        for ds, de in drops:
            nxt = []
            for ps, pe in parts:
                if de <= ps or ds >= pe:
                    nxt.append([ps, pe])
                    continue
                if ds > ps:
                    nxt.append([ps, ds])
                if de < pe:
                    nxt.append([de, pe])
            parts = nxt
        out += [p for p in parts if p[1] - p[0] >= 0.12]
    return out


# ---------- captions ----------

def script_words(path):
    out = []
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#') or re.fullmatch(r'\[.*\]', line):
            continue
        line = re.sub(r'^\*\s*', '', line)
        line = re.sub(r'\[[^\]]*\]', ' ', line)
        line = re.sub(r'\((beat|pause)[^)]*\)', ' ', line, flags=re.I)
        line = line.replace('**', '')
        out += [w for w in line.split() if re.search(r'\w', w)]
    return out


def time_from_script(words, keep):
    """Spread script words over the edited timeline, weighted by word length."""
    total = sum(e - s for s, e in keep)
    weights = [len(re.sub(r'\W', '', w)) + 1.5 for w in words]
    tw = sum(weights)
    t, out = 0.12, []
    usable = max(0.5, total - 0.25)
    for w, k in zip(words, weights):
        d = usable * k / tw
        out.append({'w': w, 'start': t, 'end': t + d})
        t += d
    return out


def map_words(words, keep):
    """Map raw-clip word times onto the cut timeline; drop words that were cut."""
    out, offs, acc = [], [], 0.0
    for s, e in keep:
        offs.append(acc)
        acc += e - s
    for w in words:
        mid = (w['start'] + w['end']) / 2
        for (s, e), o in zip(keep, offs):
            if s <= mid <= e:
                out.append({'w': w['w'], 'start': o + max(0, w['start'] - s), 'end': o + min(e, w['end']) - s})
                break
    return out


def group_words(words, max_words=3, max_chars=16):
    groups, cur = [], []
    for w in words:
        cur.append(w)
        text = ' '.join(x['w'] for x in cur)
        if len(cur) >= max_words or len(text) >= max_chars or re.search(r'[.,!?;:…]$', w['w']):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def ass_time(t):
    t = max(0, t)
    return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'


def ass_color(hexc, alpha='00'):
    h = hexc.lstrip('#')
    return f'&H{alpha}{h[4:6]}{h[2:4]}{h[0:2]}'.upper()


def esc_ass(s):
    return s.replace('\\', '\\\\').replace('{', '(').replace('}', ')')


BAR_X, BAR_Y, BAR_W, BAR_H = 240, 318, 600, 24


def bar_path(w=BAR_W, h=BAR_H):
    r = h // 2
    return (f'm {r} 0 l {w - r} 0 b {w - r + 7} 0 {w} 5 {w} {r} b {w} {h - 5} {w - r + 7} {h} {w - r} {h} '
            f'l {r} {h} b 5 {h} 0 {h - 5} 0 {r} b 0 5 5 0 {r} 0')


def is_key(word, acc_set):
    bare = re.sub(r'[^\w$%,./]', '', word).lower().strip('.,')
    return bare in acc_set or bool(re.search(r'\d', bare)) or bare.startswith('$')


def build_ass(groups, accent, accent_words, overlays, endcard, total, cards=(), goal=None, sp=1.0):
    """All times passed in are on the edited (pre-speed) timeline; they are divided by sp here."""
    acc = ass_color(accent)
    T = lambda t: ass_time(t / sp)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONT_NAME},92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,7,3,2,90,90,470,1
Style: Top,{FONT_NAME},80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,6,2,8,80,80,300,1
Style: End,{FONT_NAME},84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,3,26,0,5,90,90,0,1
Style: Card,{FONT_NAME},74,&H00141414,&H00141414,&H00FFFFFF,&H00000000,0,0,0,0,100,100,0,0,3,24,0,5,90,90,0,1
Style: Alert,{FONT_NAME},80,&H00FFFFFF,&H00FFFFFF,{acc},&H00000000,0,0,0,0,100,100,0,0,3,24,0,5,90,90,0,1
Style: Label,{FONT_NAME},48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,5,2,5,90,90,0,1
Style: Goal,{FONT_NAME},54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,5,2,2,60,60,0,1
Style: Bar,{FONT_NAME},20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    acc_set = {x.strip().lower() for x in accent_words if x.strip()}
    lines = []

    # Captions: the group stays up, the word being spoken turns accent and grows.
    for i, g in enumerate(groups):
        g_start = g[0]['start']
        g_end = groups[i + 1][0]['start'] if i + 1 < len(groups) else min(total, g[-1]['end'] + 0.4)
        shown = [re.sub(r'(?<!\d)[.,;:]+$', '', w['w'].upper()) for w in g]
        for j, w in enumerate(g):
            ws = g_start if j == 0 else w['start']
            we = g[j + 1]['start'] if j + 1 < len(g) else g_end
            if we - ws < 0.02:
                continue
            parts = []
            for k, x in enumerate(g):
                txt = esc_ass(shown[k])
                if k == j:
                    parts.append(f'{{\\c{acc}\\fscx112\\fscy112}}{txt}{{\\c&H00FFFFFF&\\fscx100\\fscy100}}')
                elif is_key(x['w'], acc_set):
                    parts.append(f'{{\\c{acc}}}{txt}{{\\c&H00FFFFFF&}}')
                else:
                    parts.append(txt)
            pop = r'{\fscx82\fscy82\t(0,90,\fscx106\fscy106)\t(90,150,\fscx100\fscy100)}' if j == 0 else ''
            lines.append(f'Dialogue: 1,{T(ws)},{T(we)},Cap,,0,0,0,,{pop}{" ".join(parts)}')

    for style, text, s, e, y in cards:
        st = {'card': 'Card', 'alert': 'Alert'}.get(style, 'Card')
        label = ''
        if '>>' in text:  # "small label >> main text"
            label, text = [x.strip() for x in text.split('>>', 1)]
        body = esc_ass(text).replace('\\\\N', '\\N')
        hi = acc if st == 'Card' else '&H00FFFFFF'
        body = re.sub(r'\*([^*]+)\*', lambda m: f'{{\\c{hi}}}{m.group(1)}{{\\r}}', body)
        pop = r'\fad(100,120)\fscx70\fscy70\t(0,110,\fscx104\fscy104)\t(110,180,\fscx100\fscy100)'
        nl = body.count('\\N') + 1
        lines.append(f'Dialogue: 4,{T(s)},{T(e)},{st},,0,0,0,,{{\\pos(540,{y}){pop}}}{body}')
        if label:
            ly = y - 52 * nl - 62
            lines.append(f'Dialogue: 4,{T(s)},{T(e)},Label,,0,0,0,,{{\\pos(540,{ly})\\fad(100,120)}}{esc_ass(label)}')

    if goal:  # progress bar toward the challenge goal, hidden while a card is up
        title, cur, target, unit = goal
        pct = max(3.0, min(100.0, 100.0 * cur / target)) if target else 3.0
        label = (f'{esc_ass(title.upper())} · {{\\c{acc}}}{cur:,}{{\\c&H00FFFFFF&}} / {target:,} {esc_ass(unit.upper())}')
        vis = subtract([[0.0, total]], [(c[2], c[3]) for c in cards])
        for n, (s, e) in enumerate(vis):
            fade = r'\fad(150,150)'
            grow = f'\\fscx0\\t(250,1100,\\fscx{pct:.1f})' if n == 0 else f'\\fscx{pct:.1f}'
            lines.append(f'Dialogue: 2,{T(s)},{T(e)},Goal,,0,0,0,,{{\\pos(540,300){fade}}}{label}')
            lines.append(f'Dialogue: 2,{T(s)},{T(e)},Bar,,0,0,0,,{{\\an7\\pos({BAR_X},{BAR_Y}){fade}\\1c&HFFFFFF&\\1a&HA8&\\p1}}{bar_path()}{{\\p0}}')
            lines.append(f'Dialogue: 3,{T(s)},{T(e)},Bar,,0,0,0,,{{\\an7\\pos({BAR_X},{BAR_Y}){fade}\\1c{acc}{grow}\\p1}}{bar_path()}{{\\p0}}')

    for text, s, e in overlays:
        lines.append(f'Dialogue: 2,{T(s)},{T(e)},Top,,0,0,0,,{{\\fad(120,120)}}{esc_ass(text)}')
    if endcard:
        s = max(0, total - 1.8)
        lines.append(f'Dialogue: 3,{T(s)},{T(total)},End,,0,0,0,,'
                     f'{{\\3c{acc}\\4c{acc}\\fad(150,0)\\fscx90\\fscy90\\t(0,150,\\fscx100\\fscy100)}}{esc_ass(endcard)}')
    return head + '\n'.join(lines) + '\n'


def plan_shots(keep, words, shot_len, hook_z, punch, last_z):
    """Split each cut into ~shot_len 'zoom shots' at word starts. Returns per-segment
    lists of (start, end, zoom) relative to the segment, plus edited-time shot starts."""
    plans, starts, offs, acc = [], [], [], 0.0
    for s, e in keep:
        offs.append(acc)
        acc += e - s
    k = 0
    for (s, e), o in zip(keep, offs):
        L = e - s
        bounds = [0.0]
        for w in words:
            t = w['start'] - o
            if 0 < t < L and t - bounds[-1] >= shot_len and L - t >= 0.9:
                bounds.append(t)
        bounds.append(L)
        plan = []
        for b0, b1 in zip(bounds, bounds[1:]):
            z = hook_z if k == 0 else (punch if k % 2 else 1.0)
            plan.append([b0, b1, z])
            starts.append((o + b0, z))
            k += 1
        plans.append(plan)
    if k > 2:  # payoff: the last shot gets the big punch-in
        plans[-1][-1][2] = last_z
        starts[-1] = (starts[-1][0], last_z)
    return plans, starts


def zoom_expr(plan, drift):
    t = f'(on/{FPS})'
    expr = None
    for b0, b1, z in reversed(plan):
        piece = f'{z}+{drift}*({t}-{b0:.3f})/{max(0.2, b1 - b0):.3f}'
        expr = piece if expr is None else f'if(lt({t},{b1:.3f}),{piece},{expr})'
    return expr


SFX_POP = "aevalsrc='0.7*sin(2*PI*(1500-12000*t)*t)*exp(-36*t)':s=48000:d=0.12"
SFX_WHOOSH = ("anoisesrc=d=0.32:c=pink:r=48000:a=0.6,highpass=f=500,lowpass=f=3500,"
              "afade=t=in:d=0.2:curve=exp,afade=t=out:st=0.2:d=0.12")


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--script')
    ap.add_argument('--words')
    ap.add_argument('--accent', default='#FF5A4E')
    ap.add_argument('--accent-words', default='')
    ap.add_argument('--overlay', action='append', default=[], help='"text|start|end" in edited seconds')
    ap.add_argument('--goal', help='"DAY 1|current|target|unit", e.g. "Day 1|0|1000|followers": animated progress bar at the top')
    ap.add_argument('--endcard')
    ap.add_argument('--card', action='append', default=[],
                    help='"card|label >> TEXT with *accent* and \\N|start|end[|y]" (card = white box, alert = accent box), edited seconds')
    ap.add_argument('--music')
    ap.add_argument('--music-db', type=float, default=-20)
    ap.add_argument('--noise', type=float, default=-35, help='silence threshold dB (raise to -30 in noisy rooms)')
    ap.add_argument('--min-pause', type=float, default=0.35)
    ap.add_argument('--pad', type=float, default=0.08)
    ap.add_argument('--punch', type=float, default=1.10, help='zoom on alternate shots')
    ap.add_argument('--hook-punch', type=float, default=1.18)
    ap.add_argument('--shot', type=float, default=1.8, help='seconds per zoom shot (punch-in rhythm)')
    ap.add_argument('--drift', type=float, default=0.04, help='slow push-in added over each shot')
    ap.add_argument('--speed', type=float, default=1.08, help='playback speed, pitch kept')
    ap.add_argument('--no-sfx', action='store_true')
    ap.add_argument('--no-cuts', action='store_true')
    ap.add_argument('--drop', action='append', default=[], help='"start-end" in RAW seconds: a flubbed take to remove')
    ap.add_argument('--keep-fillers', action='store_true', help='keep um/uh (cut by default when --words is given)')
    ap.add_argument('--crf', type=int, default=18)
    ap.add_argument('--no-grade', action='store_true', help='skip the colour grade')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    sp = a.speed

    w, h, dur, has_a = probe(a.inp)
    drops = [tuple(float(x) for x in d.split('-')) for d in a.drop]
    raw_words = json.load(open(a.words)) if a.words else None
    if a.no_cuts or not has_a:
        keep = subtract([[0.0, dur]], drops)
    elif raw_words:
        keep, raw_words = segments_from_words(raw_words, dur, a.min_pause, a.pad, drops, not a.keep_fillers)
    else:
        keep = subtract(speech_segments(a.inp, dur, a.noise, a.min_pause, a.pad), drops)
    total = sum(e - s for s, e in keep)
    print(f'source {w}x{h} {dur:.2f}s -> {len(keep)} cuts, {total:.2f}s edited, {total / sp:.2f}s at {sp}x')

    if raw_words:
        words = map_words(raw_words, keep)
    elif a.script:
        words = time_from_script(script_words(a.script), keep)
    else:
        words = []
    groups = group_words(words)
    overlays, cards = [], []
    for c in a.card:
        parts = c.split('|')
        cards.append((parts[0], parts[1], float(parts[2]), float(parts[3]), int(parts[4]) if len(parts) > 4 else 520))
    for o in a.overlay:
        t, s, e = o.split('|')
        overlays.append((t, float(s), float(e)))
    goal = None
    if a.goal:
        g = a.goal.split('|')
        goal = (g[0], int(g[1]), int(g[2]), g[3] if len(g) > 3 else '')

    plans, shot_starts = plan_shots(keep, words, a.shot, a.hook_punch, a.punch, a.hook_punch - 0.02)

    tmp = tempfile.mkdtemp(prefix='reel-')
    ass_path = os.path.join(tmp, 'caps.ass')
    open(ass_path, 'w', encoding='utf-8').write(
        build_ass(groups, a.accent, a.accent_words.split(','), overlays, a.endcard, total, cards, goal, sp))
    json.dump({'cuts': keep, 'shots': shot_starts, 'speed': sp, 'words': words},
              open(os.path.splitext(a.out)[0] + '.timeline.json', 'w'), indent=1)
    if a.dry_run:
        print('captions:', ass_path)
        return

    if w / h > 9 / 16:
        crop = 'crop=trunc(ih*9/16/2)*2:ih'
    else:
        crop = 'crop=iw:trunc(iw*16/9/2)*2'
    fc, n = [], len(keep)
    for i, (s, e) in enumerate(keep):
        z = zoom_expr(plans[i], a.drift)
        # upscale 2x before zoompan so the slow push-in doesn't jitter
        fc.append(f'[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS,{crop},scale={2 * W}:{2 * H}:flags=bicubic,fps={FPS},'
                  f"zoompan=z='{z}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.42':d=1:s={W}x{H}:fps={FPS},setsar=1[v{i}]")
        if has_a:
            fd = min(0.015, (e - s) / 4)
            fc.append(f'[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={fd},afade=t=out:st={e - s - fd:.3f}:d={fd}[a{i}]')
    if has_a:
        fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[vc][ac]')
    else:
        fc.append(''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[vc]')
    ass_esc = ass_path.replace('\\', '/').replace(':', '\\:')
    fonts_esc = FONTS.replace(':', '\\:')
    grade = '' if a.no_grade else ('eq=contrast=1.10:saturation=1.04:brightness=-0.015:gamma=0.97,'
                                   'colorbalance=rs=-0.02:bs=0.04:rh=0.03:bh=-0.02,vignette=angle=PI/4.2,')
    fc.append(f"[vc]setpts=PTS/{sp},fps={FPS},{grade}subtitles='{ass_esc}':fontsdir='{fonts_esc}'[vout]")

    inputs = ['-i', a.inp]
    total_out = total / sp
    if has_a:
        fmt = 'aformat=sample_rates=48000:channel_layouts=stereo'
        fc.append(f'[ac]atempo={sp},highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,'
                  f'loudnorm=I=-14:TP=-1.5:LRA=9,{fmt}[vx]')
        mix = ['[vx]']
        if a.music:
            inputs += ['-stream_loop', '-1', '-i', a.music]
            fc.append('[vx]asplit=2[vx1][sc]')
            mix = ['[vx1]']
            fc.append(f'[1:a]{fmt},atrim=0:{total_out:.3f},volume={a.music_db}dB,afade=t=in:d=0.5,'
                      f'afade=t=out:st={max(0, total_out - 1.2):.3f}:d=1.2[mu]')
            fc.append('[mu][sc]sidechaincompress=threshold=0.04:ratio=8:attack=20:release=300[duck]')
            mix.append('[duck]')
        if not a.no_sfx:
            ev = [(t / sp, 'w') for t, z in shot_starts[1:] if z > 1.0]
            ev += [(c[2] / sp, 'p') for c in cards]
            for j, (t, kind) in enumerate(ev):
                src, vol, lead = (SFX_WHOOSH, -19, 0.2) if kind == 'w' else (SFX_POP, -13, 0.0)
                ms = int(max(0.0, t - lead) * 1000)
                fc.append(f'{src},{fmt},volume={vol}dB,adelay={ms}:all=1[s{j}]')
                mix.append(f'[s{j}]')
        if len(mix) > 1:
            fc.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=first:normalize=0,alimiter=limit=0.89[aout]')
        else:
            fc.append('[vx]anull[aout]')

    cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *inputs,
           '-filter_complex', ';'.join(fc), '-map', '[vout]']
    if has_a:
        cmd += ['-map', '[aout]', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000']
    cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', str(a.crf), '-pix_fmt', 'yuv420p',
            '-profile:v', 'high', '-r', str(FPS), '-movflags', '+faststart', a.out]
    run(cmd)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
