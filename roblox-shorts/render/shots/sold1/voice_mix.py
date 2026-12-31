import json,subprocess,sys,re,difflib,numpy as np,scipy.signal as S
k=sys.argv[1]; sr=44100; PIT=dict(L=1.10,G=1.36,D=1.24,Z=1.02,M=1.12); GAP=.075; SP=1.23
L=[l.rstrip("\n").split("|",2) for l in open("mom.txt" if k=="M" else "lines.txt")]; seg=json.load(open(f"{k}.json"))["voice_segments"]
def ff(a): return np.frombuffer(subprocess.run(["ffmpeg","-v","error"]+a+["-ac","1","-ar","44100","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
v=[];t=.12;at=[]
for s in seg:
    w,b,_=L[s["dialogue_input_index"]]; f=PIT[w]; tp=max(.92,min(1.42,SP*1.26/f)); x=",aecho=.8:.45:30|47:.22|.12" if w=="Z" else ""
    a=ff(["-i",f"{k}.mp3","-af",f"atrim={s['start_time_seconds']}:{s['end_time_seconds']},asetpts=N/SR/TB,silenceremove=start_periods=1:start_threshold=-38dB:stop_periods=-1:stop_duration=0.08:stop_threshold=-38dB,asetrate=44100*{f},aresample=44100,atempo={tp:.4f}{x}"])
    e=np.where(np.abs(a)>.02)[0]; a=a[max(0,e[0]-300):e[-1]+1600]; a=a*(.13/np.sqrt((a[np.abs(a)>.02]**2).mean())); a=np.tanh(a*1.15)/1.05; n=400; a[:n//2]*=np.linspace(0,1,n//2); a[-n:]*=np.linspace(1,0,n)
    v.append(a); at.append((t,t+len(a)/sr,w,b)); t+=len(a)/sr+GAP
end=t; TAIL=0 if k=="M" else 2.6; N=int((end+TAIL+.3)*sr); V=np.zeros(N,np.float32)
for a,(q,_,_,_) in zip(v,at): i=int(q*sr); V[i:i+len(a)]+=a[:N-i]
import scipy.io.wavfile as W
W.write(f"v{k}.wav",sr,(np.clip(V,-1,1)*32000).astype(np.int16))
rng=np.random.default_rng(3); T=lambda d:np.arange(int(d*sr))/sr
def boom():
    q=T(2.4); f=48+70*np.exp(-q*22); s=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-q*2.0); s+=.25*S.lfilter(*S.butter(2,500/(sr/2)),rng.normal(size=len(q)))*np.exp(-q*14); o=np.zeros(int(2.9*sr)); o[:len(s)]+=s; i=int(.3*sr); o[i:i+len(s)]+=.8*s; return np.tanh(1.5*o)
M=np.zeros(N,np.float32); FX=np.zeros(N,np.float32)
def add(d,x,t,g): 
    i=int(t*sr)
    if i<N: d[i:i+len(x)]+=(g*x)[:N-i]
if k!="M":
    B=60/92.285; num=ff(["-i","/home/user/erfan-portfolio/roblox-shorts/assets/music/private/numbers.mp3"]); on=.139
    hook=[a for a,s in zip(at,seg) if "hook ripped" in L[s["dialogue_input_index"]][2]][0]; js=json.load(open(f"{k}.json")); drop=hook[0]+(hook[1]-hook[0])*.5; free=[a for a in at if a[3]=="1"][-1]
    b1=[a for a in at if a[3]=="1"][0]
    off=(on+B*16-drop)%(B*4)+0; bed=num[int(off*sr):int(off*sr)+N]; bed=bed/np.sqrt((bed**2).mean())
    lp=S.sosfilt(S.butter(2,900,"low",fs=sr,output="sos"),bed); q=np.arange(N)/sr
    lvl=np.interp(q,[0,b1[0],b1[1],drop-.3,drop,end-.02,end+.03],[.032,.040,.052,.070,.078,.080,.19]); mixf=np.interp(q,[0,b1[0]-.5,b1[1]],[0,.25,1]); M+=((1-mixf)*lp*1.2+mixf*bed)*lvl
    kq=T(.32); kick=np.sin(2*np.pi*np.cumsum(46+110*np.exp(-kq*38))/sr)*np.exp(-kq*9); hq=T(.05); hat=S.sosfilt(S.butter(4,8000,"high",fs=sr,output="sos"),rng.normal(size=len(hq)))*np.exp(-hq*90); cq=T(.2); clap=S.sosfilt(S.butter(2,[1100,4500],"band",fs=sr,output="sos"),rng.normal(size=len(cq)))*np.exp(-cq*24)
    bq=T(B*.9); 
    g0=drop-int(drop/B)*B; i=0
    for j in range(int((N/sr-g0)/(B/2))+1):
        z=g0+j*B/2; n=j-2*int(drop/B)
        if z<b1[1]: continue
        full=z>=drop-.01; loud=z>=end; g=1.9 if loud else 1
        add(M,hat,z,(.05 if full else .03)*g)
        if n%2==0: 
            if full or n%4==0: add(M,kick,z,(.20 if full else .10)*g)
            if full and n%4==2: add(M,clap,z,.09*g)
        if full:
            note=[49,49,58.27,43.65][(n//8)%4]*(1 if n%2==0 else 2); add(M,np.sin(2*np.pi*note*bq[:len(bq)//2])*np.exp(-bq[:len(bq)//2]*3),z,.13*g)
    rq=T(1.9); r=rng.normal(size=len(rq)); r=S.sosfilt(S.butter(2,[900,6000],"band",fs=sr,output="sos"),r)*(rq/1.9)**3; add(FX,r,drop-1.9,.09); add(FX,boom(),drop,.32)
    env=np.sqrt(np.convolve(V**2,np.ones(2205)/2205,"same")); duck=1-.35*np.clip(env/.1,0,1)*(q<end); M*=duck
    for a in at:
        if a[3]=="1" : add(FX,boom(),a[1]-.12 if a is not b1 else a[1]-.35,.30)
    print("drop",round(drop,2),"beat enters",round(b1[1],2),"story end",round(end,2))
    fade=np.clip((N/sr-q)/.5,0,1); M*=fade; FX*=fade
X=V*.95+M+FX; W.write(f"x{k}.wav",sr,(np.clip(X*.8,-1,1)*32000).astype(np.int16)); W.write(f"b{k}.wav",sr,(np.clip(M+FX,-1,1)*32000).astype(np.int16))
subprocess.run(["ffmpeg","-v","error","-y","-i",f"x{k}.wav","-af","loudnorm=I=-14.5:TP=-1.2:LRA=11,aresample=44100","-b:a","192k",f"sample_{k}.mp3"],check=True)
for f in ("v","x"):
    j=json.loads(subprocess.run(["curl","-s","-m","80","https://api.elevenlabs.io/v1/speech-to-text","-H","xi-api-key: dummy","-F","model_id=scribe_v1","-F",f"file=@{f}{k}.wav"],capture_output=True,text=True).stdout); n=lambda s:re.sub(r"[^a-z ]"," ",re.sub(r"\[[^\]]*\]|\([^)]*\)|'","",s).lower()).split(); a=n(" ".join(l[2] for l in L)); b=n(j["text"]); q=difflib.SequenceMatcher(None,a,b,autojunk=False); print(k,f,"words",len(a),"match",round(q.ratio(),3),[(a[i:r],b[u:w]) for o,i,r,u,w in q.get_opcodes() if o!="equal"],"words/s",round(len(a)/end,2))
def f0(a):
    o=[]
    for i in range(0,len(a)-2048,1024):
        z=a[i:i+2048]*np.hanning(2048)
        if np.sqrt((z**2).mean())<.03: continue
        c=S.correlate(z,z)[2047:]; lo,hi=int(sr/600),int(sr/90); jx=lo+c[lo:hi].argmax()
        if c[jx]>.5*c[0]: o.append(sr/jx)
    return o
R={}; [R.setdefault(a[2],[]).extend(f0(x)) for a,x in zip(at,v)]; print(k,"pitch",{w:int(np.median(p)) for w,p in R.items()},"spread",{w:int(np.percentile(p,90)-np.percentile(p,10)) for w,p in R.items()})
bd=(M+FX); print(k,"music dB each 2 s",[int(20*np.log10(np.sqrt((bd[i:i+2*sr]**2).mean())+1e-6)) for i in range(0,N-sr,2*sr)],"voice",int(20*np.log10(np.sqrt((V[:int(end*sr)]**2).mean()))),[(round(a[0],1),a[2]) for a in at])
