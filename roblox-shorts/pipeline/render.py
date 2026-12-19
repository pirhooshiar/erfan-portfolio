import cv2, numpy as np, json, math, random, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
# Usage: python3 pipeline/render.py episodes/epNN  -> episodes/epNN/final.mp4
EP=sys.argv[1]; CFG=json.load(open(f'{EP}/shots.json'))
W,H,FPS=1080,1920,30
DUR=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{EP}/audio_mix.mp3']))
# PREVIEW=4 renders only the first 4 s to preview.mp4 (to check the opening); no final.mp4 is touched.
PREVIEW=float(os.environ.get('PREVIEW','0') or 0)
if PREVIEW: DUR=min(DUR,PREVIEW)
random.seed(7)
def load(n):
    im=cv2.imread(f'{EP}/images/{n}.png'); assert im is not None, n; return im
cache={}
def img(n):
    if n not in cache: cache[n]=load(n)
    return cache[n]
# Kling video clips: if episodes/epNN/images/<name>.mp4 exists, that shot plays the clip instead of a still.
# Optional 11th shot field = seconds into the clip to start from (lets one 5-10 s clip feed several shots).
class Clip:
    def __init__(s,path): s.cap=cv2.VideoCapture(path); s.pos=-1; s.fr=None; s.dur=s.cap.get(cv2.CAP_PROP_FRAME_COUNT)/max(1,s.cap.get(cv2.CAP_PROP_FPS))
    def at(s,sec):
        sec=min(sec,s.dur-0.05)
        if s.fr is None or sec<s.pos-1e-3 or sec-s.pos>0.5:
            s.cap.set(cv2.CAP_PROP_POS_MSEC,sec*1000); ok,s.fr=s.cap.read(); s.pos=s.cap.get(cv2.CAP_PROP_POS_MSEC)/1000
        while s.pos<sec:
            ok,f=s.cap.read()
            if not ok: break
            s.fr=f; s.pos=s.cap.get(cv2.CAP_PROP_POS_MSEC)/1000
        return s.fr
clips={}
def clip(n):
    if n not in clips:
        p=f'{EP}/images/{n}.mp4'; clips[n]=Clip(p) if os.path.exists(p) else None
    return clips[n]
# shots.json "shots": [start,end,image,blink(0/1),z0,z1,[cx0,cy0],[cx1,cy1],shake,fx]  (last end may be "end")
# fx 'slow:K' plays that shot's clip at K speed (stretch a clip under a longer re-voiced line without freezing).
# fx 'caplow' moves that shot's captions from 20% to 60% height (when the top would cover a face).
S=[tuple(x[:6])+(tuple(x[6]),tuple(x[7]))+tuple(x[8:]) for x in CFG['shots']]
S=[(s[0],DUR if s[1]=='end' else s[1])+s[2:] for s in S]
KEY=set(CFG.get('keywords',[]))
# blink schedule
blinks={}
for i,s in enumerate(S):
    if s[3]:
        t=s[0]+0.9; L=[]
        while t<s[1]-0.2: L.append(t); t+=random.uniform(2.2,3.6)
        blinks[i]=L
def ease(x): return x*x*(3-2*x)
def noise(t,seed,f=9.0):
    return math.sin(t*f*1.0+seed)*0.6+math.sin(t*f*2.3+seed*1.7)*0.4
def frame(t):
    i=next(k for k,s in enumerate(S) if s[0]<=t<s[1]) if t<DUR else len(S)-1
    st,en,fn,bl,z0,z1,c0,c1,shake,fx=S[i][:10]
    p=ease(min(1,max(0,(t-st)/(en-st))))
    z=z0+(z1-z0)*p
    z*=1+0.004*math.sin(2*math.pi*t/3.2)  # breathing
    dt=t-st
    if dt<0.2: z*=1+0.06*(1-dt/0.2)**2       # cut-in punch
    sh=shake; bright=1.0; glitch=False; cold=False
    for part in fx.split(';'):
        if not part: continue
        k,_,v=part.partition(':')
        if k=='punch':
            for tt in map(float,v.split(',')):
                if 0<=t-tt<0.35: z*=1+0.10*(1-(t-tt)/0.35)**2
        if k=='shakefrom' and t>=float(v): sh=max(sh,5)
        if k=='impact':
            tt=float(v)
            if 0<=t-tt<0.6: sh=max(sh,28*(1-(t-tt)/0.6)); z*=1+0.08*(1-(t-tt)/0.6)
        if k=='flicker' and t>=float(v):
            bright=0.55+0.45*(1 if (int(t*14)%5) else 0)*(0.7+0.3*math.sin(t*40))
        if k=='glitch' and dt<0.4: glitch=True
        if k=='cold': cold=True
        if k=='lightsup':
            tt=float(v); bright=0.55+0.45*ease(min(1,max(0,(t-tt)/0.8)))
        if k=='fadeout' and t>en-1.5: bright=max(0,(en-t)/1.5)
    off=S[i][10] if len(S[i])>10 else 0.0
    c=clip(fn)
    slow=next((float(x.split(':')[1]) for x in fx.split(';') if x.startswith('slow:')),1.0)  # fx 'slow:0.7' plays the clip at 70% speed
    src=c.at(off+dt*slow) if c else img(fn)
    if not c and bl and i in blinks and any(0<=t-b<0.14 for b in blinks[i]): src=img(fn+'_blink')
    sh_,sw_=src.shape[:2]
    cw=sw_/z; ch=cw*H/W
    if ch>sh_: ch=sh_; cw=ch*W/H
    cx=(c0[0]+(c1[0]-c0[0])*p)*sw_; cy=(c0[1]+(c1[1]-c0[1])*p)*sh_
    if sh: cx+=noise(t,1)*sh*sw_/W; cy+=noise(t,5)*sh*sh_/H
    cx=min(max(cx,cw/2),sw_-cw/2); cy=min(max(cy,ch/2),sh_-ch/2)
    M=np.array([[W/cw,0,-(cx-cw/2)*W/cw],[0,H/ch,-(cy-ch/2)*H/ch]],dtype=np.float32)
    out=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_AREA if z<1.4 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    if glitch:
        o=int(18*(1-dt/0.4)); out=out.copy()
        out[:,:,2]=np.roll(out[:,:,2],o,axis=1); out[:,:,0]=np.roll(out[:,:,0],-o,axis=1)
        if int(t*30)%3==0:
            y=random.randint(0,H-120); out[y:y+120]=np.roll(out[y:y+120],random.randint(-60,60),axis=1)
    if cold:
        g=cv2.cvtColor(out,cv2.COLOR_BGR2GRAY)[:,:,None]; out=(out*0.6+g*0.4).astype(np.uint8)
    if bright!=1.0: out=(out.astype(np.float32)*bright).clip(0,255).astype(np.uint8)
    return out
# captions
words=[w for w in json.load(open(f'{EP}/words.json'))['words'] if w['type']=='word']
chunks=[];cur=[]
for w in words:
    cur.append(w)
    if len(cur)>=3 or w['text'][-1] in '.,?!"' or len(' '.join(x['text'] for x in cur))>14:
        chunks.append(cur);cur=[]
if cur: chunks.append(cur)
caps=[]
for k,c in enumerate(chunks):
    s=c[0]['start']; e=chunks[k+1][0]['start'] if k+1<len(chunks) else c[-1]['end']+0.6
    txt=' '.join(x['text'] for x in c).lower().strip('"').replace('"','').replace('.','').replace(',','').replace('!','')
    caps.append((s,e,txt))
font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',96)
capcache={}
def capimg(txt):
    if txt in capcache: return capcache[txt]
    im=Image.new('RGBA',(W,300),(0,0,0,0)); d=ImageDraw.Draw(im)
    ws=txt.split(); sp=d.textlength(' ',font=font)
    lines=[[]];
    for w_ in ws:
        trial=' '.join(lines[-1]+[w_])
        if d.textlength(trial,font=font)>W-140 and lines[-1]: lines.append([w_])
        else: lines[-1].append(w_)
    y=20
    for ln in lines:
        tw=d.textlength(' '.join(ln),font=font); x=(W-tw)/2
        for w_ in ln:
            col=(255,224,64) if w_.strip('.,?!') in {k.strip('.,?!') for k in KEY} else (255,255,255)
            d.text((x+5,y+8),w_,font=font,fill=(0,0,0,110),stroke_width=12,stroke_fill=(0,0,0,110))
            d.text((x,y),w_,font=font,fill=col,stroke_width=11,stroke_fill=(48,18,72))
            x+=d.textlength(w_,font=font)+sp
        y+=112
    a=np.array(im); capcache[txt]=a; return a
# Hook card: shots.json "hook": {"text": "In this world, mirrors show your future.", "until": 2.5}
# Owner rule (Dec 17): ONLY the "In this world, ..." line, never a paragraph. Max 2 lines on screen.
# It pops in (scale with a small overshoot) so the opening feels alive; word captions start after it.
HOOK=CFG.get('hook')
# Owner rule (Dec 17): the opening must visibly MOVE. Measure the first shot's clip over its first second.
def opening_motion():
    sh=CFG['shots'][0]; clip=f"{EP}/images/{sh[2]}.mp4"
    if not os.path.exists(clip): print('WARNING: shot 1 has no motion clip; the opening will look still'); return
    off=sh[10] if len(sh)>10 else 0; cap=cv2.VideoCapture(clip); fps=cap.get(cv2.CAP_PROP_FPS) or 24
    cap.set(cv2.CAP_PROP_POS_FRAMES,int(off*fps)); ok,a=cap.read()
    cap.set(cv2.CAP_PROP_POS_FRAMES,int((off+1)*fps)); ok2,b=cap.read(); cap.release()
    if not(ok and ok2): return
    sc=float(np.mean(cv2.absdiff(cv2.resize(a,(180,320)),cv2.resize(b,(180,320)))))
    print(f'opening motion score {sc:.1f} (want >= 20; ep04 was 11, good action clips ~30)')
    if sc<20: print('WARNING: the first second barely moves. Use a bigger hook action or a later clip offset.')
opening_motion()
def hookimg():
    txt=HOOK['text'].strip()
    first=txt.replace('! ','.|').replace('? ','.|').replace('. ','.|').split('|')[0]
    if first!=txt: print('WARNING: hook text cut to its first sentence:',first)
    size=104
    while True:
        f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',size)
        im=Image.new('RGBA',(W,420),(0,0,0,0)); d=ImageDraw.Draw(im)
        lines=[];cur=[]
        for w_ in first.upper().split():
            if cur and d.textlength(' '.join(cur+[w_]),font=f)>W-120: lines.append(' '.join(cur)); cur=[w_]
            else: cur.append(w_)
        lines.append(' '.join(cur))
        if len(lines)<=2 or size<=80: break
        size-=8
    # never drop words (ep06 lost "POWER."): a 3rd line is drawn if needed
    if len(lines)>2: print('NOTE: hook needs 3 lines; consider a shorter line:',first)
    y=10
    for i,ln in enumerate(lines):
        x=(W-d.textlength(ln,font=f))/2
        # "IN THIS WORLD," in white, the rule in yellow
        d.text((x+7,y+10),ln,font=f,fill=(0,0,0,130),stroke_width=16,stroke_fill=(0,0,0,130))
        if i==0 and ln.startswith('IN THIS WORLD,'):
            d.text((x,y),'IN THIS WORLD,',font=f,fill=(255,255,255),stroke_width=15,stroke_fill=(20,8,34))
            rest=ln[len('IN THIS WORLD,'):]
            d.text((x+d.textlength('IN THIS WORLD,',font=f),y),rest,font=f,fill=(255,224,64),stroke_width=15,stroke_fill=(20,8,34))
        else:
            col=(255,224,64) if (i>0 or not first.upper().startswith('IN THIS WORLD')) else (255,255,255)
            d.text((x,y),ln,font=f,fill=col,stroke_width=15,stroke_fill=(20,8,34))
        y+=int(size*1.14)
    return np.array(im)
HIMG=hookimg() if HOOK else None
def popscale(dt,dur=0.28):
    if dt>=dur: return 1.0
    u=dt/dur; return 0.55+0.45*(1+2.2*(u-1)**3+1.2*(u-1)**2) if u<1 else 1.0
def paste_scaled(fr,a,sc,y0):
    if abs(sc-1)>1e-3:
        h,w=a.shape[:2]; a2=cv2.resize(a,(max(1,int(w*sc)),max(1,int(h*sc)))); pad=np.zeros_like(a)
        if a2.shape[0]<=h and a2.shape[1]<=w:
            oy=(h-a2.shape[0])//2; ox=(w-a2.shape[1])//2; pad[oy:oy+a2.shape[0],ox:ox+a2.shape[1]]=a2
        else:
            oy=(a2.shape[0]-h)//2; ox=(a2.shape[1]-w)//2; pad=a2[oy:oy+h,ox:ox+w]
        a=pad
    al=a[:,:,3:4]/255.0; rgb=a[:,:,2::-1]
    reg=fr[y0:y0+a.shape[0]]; fr[y0:y0+a.shape[0]]=(reg*(1-al)+rgb*al).astype(np.uint8)
# Optional corner tag (NOT for "PART 1": owner rule Dec 17, use "endcard" instead). Shown after the hook card.
TAG=CFG.get('tag')
def tagimg():
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',46)
    d0=ImageDraw.Draw(Image.new('RGBA',(10,10))); tw=int(d0.textlength(TAG.upper(),font=f))
    im=Image.new('RGBA',(tw+56,84),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((4,4,tw+52,80),radius=22,fill=(255,214,10,235),outline=(20,8,34,255),width=5)
    d.text((28,13),TAG.upper(),font=f,fill=(20,8,34))
    return np.array(im)
TIMG=tagimg() if TAG else None
# Optional end card, shots.json "endcard": {"text":"PART 2 IS COMING","from":74.2}. Owner rule (Dec 17):
# never show "Part 1" during the video; only at the very end, as a big card saying Part 2 is coming.
END=CFG.get('endcard')
def endimg():
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',96)
    words=END['text'].upper().split(); mid=(len(words)+1)//2
    lines=[' '.join(words[:mid]),' '.join(words[mid:])]
    d0=ImageDraw.Draw(Image.new('RGBA',(10,10))); tw=max(int(d0.textlength(l,font=f)) for l in lines)
    im=Image.new('RGBA',(W,2*118+100),(0,0,0,0)); d=ImageDraw.Draw(im); x0=(W-tw-120)//2
    d.rounded_rectangle((x0,10,x0+tw+120,2*118+90),radius=40,fill=(255,214,10,245),outline=(20,8,34,255),width=8)
    for i,l in enumerate(lines):
        lw=d.textlength(l,font=f); d.text(((W-lw)/2,36+i*118),l,font=f,fill=(20,8,34))
    return np.array(im)
EIMG=endimg() if END else None
def overlay(fr,t):
    if HOOK and t<HOOK['until']:
        paste_scaled(fr,HIMG,popscale(t),int(H*0.07))
        return fr
    if END and t>=END['from']:
        paste_scaled(fr,EIMG,popscale(t-END['from']),int(H*0.16))
        return fr
    if TAG:
        a=TIMG; x0=W-a.shape[1]-40; y0=int(H*0.045); al=a[:,:,3:4]/255.0; rgb=a[:,:,2::-1]
        reg=fr[y0:y0+a.shape[0],x0:x0+a.shape[1]]; fr[y0:y0+a.shape[0],x0:x0+a.shape[1]]=(reg*(1-al)+rgb*al).astype(np.uint8)
    for s,e,txt in caps:
        if s<=t<e:
            a=capimg(txt); dt=t-s; sc=0.82+0.18*ease(min(1,dt/0.12))
            if sc<1:
                h,w=a.shape[:2]; a2=cv2.resize(a,(int(w*sc),int(h*sc))); pad=np.zeros_like(a)
                oy=(h-a2.shape[0])//2; ox=(w-a2.shape[1])//2; pad[oy:oy+a2.shape[0],ox:ox+a2.shape[1]]=a2; a=pad
            cur=[x for x in S if x[0]<=t<x[1]]
            y0=int(H*(0.60 if cur and 'caplow' in cur[0][9] else 0.20)); al=a[:,:,3:4]/255.0; rgb=a[:,:,2::-1]
            reg=fr[y0:y0+a.shape[0]]; fr[y0:y0+a.shape[0]]=(reg*(1-al)+rgb*al).astype(np.uint8)
            break
    return fr
out=f'{EP}/.video_silent.mp4'
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
N=int(DUR*FPS)
for n in range(N):
    t=n/FPS; fr=frame(t); fr=overlay(np.ascontiguousarray(fr),t)
    p.stdin.write(fr.tobytes())
    if n%300==0: print(n,'/',N,flush=True)
p.stdin.close(); p.wait()
if PREVIEW:
    subprocess.run(['ffmpeg','-v','error','-y','-i',out,'-i',f'{EP}/audio_mix.mp3','-c:v','copy','-c:a','aac','-shortest',f'{EP}/preview.mp4'],check=True)
    os.remove(out); print('preview', f'{EP}/preview.mp4'); sys.exit()
subprocess.run(['ffmpeg','-v','error','-y','-i',out,'-i',f'{EP}/audio_mix.mp3','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',f'{EP}/final.mp4'],check=True)
os.remove(out)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{EP}/final.mp4','-vf',"fps=1/6,scale=180:-1,tile=8x2",'-frames:v','1',f'{EP}/review_sheet.jpg'])
print('done', f'{EP}/final.mp4', round(DUR,1),'s')
