import cv2, numpy as np, json, math, random, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
# Usage: python3 pipeline/render.py episodes/epNN  -> episodes/epNN/final.mp4
EP=sys.argv[1]; CFG=json.load(open(f'{EP}/shots.json'))
W,H,FPS=1080,1920,30
DUR=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{EP}/audio_mix.mp3']))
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
    src=c.at(off+dt) if c else img(fn)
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
# Hook card: shots.json "hook": {"text": "Everyone got a dragon. I got a snail.", "until": 2.8}
# The full hook line is on screen, big, from frame 0 until `until`; word captions start after it.
HOOK=CFG.get('hook')
def hookimg():
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',104)
    im=Image.new('RGBA',(W,760),(0,0,0,0)); d=ImageDraw.Draw(im)
    sents=[x.strip() for x in HOOK['text'].upper().replace('. ','.|').split('|') if x.strip()]
    lines=[]
    for si,sn in enumerate(sents):
        cur=[]
        for w_ in sn.split():
            if cur and d.textlength(' '.join(cur+[w_]),font=f)>W-120: lines.append((' '.join(cur),si)); cur=[w_]
            else: cur.append(w_)
        lines.append((' '.join(cur),si))
    y=20
    for ln,si in lines[:5]:
        x=(W-d.textlength(ln,font=f))/2; col=(255,255,255) if si%2==0 else (255,224,64)
        d.text((x+7,y+10),ln,font=f,fill=(0,0,0,130),stroke_width=16,stroke_fill=(0,0,0,130))
        d.text((x,y),ln,font=f,fill=col,stroke_width=15,stroke_fill=(20,8,34))
        y+=118
    return np.array(im)
HIMG=hookimg() if HOOK else None
def overlay(fr,t):
    if HOOK and t<HOOK['until']:
        a=HIMG; y0=int(H*0.06); al=a[:,:,3:4]/255.0; rgb=a[:,:,2::-1]
        reg=fr[y0:y0+a.shape[0]]; fr[y0:y0+a.shape[0]]=(reg*(1-al)+rgb*al).astype(np.uint8)
        return fr
    for s,e,txt in caps:
        if s<=t<e:
            a=capimg(txt); dt=t-s; sc=0.82+0.18*ease(min(1,dt/0.12))
            if sc<1:
                h,w=a.shape[:2]; a2=cv2.resize(a,(int(w*sc),int(h*sc))); pad=np.zeros_like(a)
                oy=(h-a2.shape[0])//2; ox=(w-a2.shape[1])//2; pad[oy:oy+a2.shape[0],ox:ox+a2.shape[1]]=a2; a=pad
            y0=int(H*0.20); al=a[:,:,3:4]/255.0; rgb=a[:,:,2::-1]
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
subprocess.run(['ffmpeg','-v','error','-y','-i',out,'-i',f'{EP}/audio_mix.mp3','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',f'{EP}/final.mp4'],check=True)
os.remove(out)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{EP}/final.mp4','-vf',"fps=1/6,scale=180:-1,tile=8x2",'-frames:v','1',f'{EP}/review_sheet.jpg'])
print('done', f'{EP}/final.mp4', round(DUR,1),'s')
