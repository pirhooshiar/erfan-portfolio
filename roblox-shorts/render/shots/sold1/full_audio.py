import json,subprocess,re,sys,difflib,os,numpy as np,scipy.io.wavfile as W,scipy.signal as S
sys.path.insert(0,"../v15"); sr=44100; PIT=dict(L=1.10,G=1.36,D=1.24,Z=1.02,M=1.12); SP=1.23
def ff(a): return np.frombuffer(subprocess.run(["ffmpeg","-v","error"]+a+["-ac","1","-ar","44100","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
SRC=[("../v14/B",[l.rstrip("\n").split("|",2) for l in open("../v14/lines.txt")])]+[(k,v) for k,v in json.load(open("parts.json")).items()]
from concurrent.futures import ThreadPoolExecutor as P
def one(a):
    f0,s,l=a; w=l[0]; f=PIT[w]; tp=max(.92,min(1.42,SP*1.26/f)); x=",aecho=.8:.45:30|47:.22|.12" if w=="Z" else (",highpass=300,lowpass=2600,aecho=.8:.5:12|21:.45|.3" if "[muffled" in l[2] else "")
    a=ff(["-i",f0+".mp3","-af",f"atrim={s['start_time_seconds']}:{s['end_time_seconds']},asetpts=N/SR/TB,silenceremove=start_periods=1:start_threshold=-38dB:stop_periods=-1:stop_duration=0.08:stop_threshold=-38dB,asetrate=44100*{f},aresample=44100,atempo={tp:.4f}{x}"])
    e=np.where(np.abs(a)>.02)[0]; a=a[max(0,e[0]-300):e[-1]+1600]; a=a*(.13/np.sqrt((a[np.abs(a)>.02]**2).mean())); a=np.tanh(a*1.15)/1.05; n=400; a[:n//2]*=np.linspace(0,1,n//2); a[-n:]*=np.linspace(1,0,n); return a
job=[(f,s,L[s["dialogue_input_index"]]) for f,L in SRC for s in json.load(open(f+".json"))["voice_segments"]]
job=[j for j in job if not(j[0]=="p2" and any(k in j[2][2] for k in ("what DID you","sold US","MIKEEEE")))]+[("p3",s,json.load(open("p3l.json"))[s["dialogue_input_index"]]) for s in json.load(open("p3.json"))["voice_segments"]]
with P(4) as p: v=list(p.map(one,job))
STOP=1.0  # the first "fuhh" plays all alone, then the loud song drops
FUHH=("SANDWICH! ","being TOWED","That's EARTH","SHRINKING","on FIRE","fell out of the sky","Too late, bro","sold my SHIP","sold US")
t=.12; at=[]
for a,(_,_,l) in zip(v,job):
    tx=l[2]+" "; fu=any(k in tx for k in FUHH) and "For a SANDWICH! " in tx+("" if "SANDWICH" in tx else "For a SANDWICH! "); at.append((t,t+len(a)/sr,l[0],l[1]=="1",fu,l[2])); t+=len(a)/sr+.075+(STOP if fu and "SANDWICH" in tx else .28 if fu and len(at)>16 else 0)
end=t; N=int((end+2.75)*sr); V=np.zeros(N,np.float32)
for a,e in zip(v,at): i=int(e[0]*sr); V[i:i+len(a)]+=a[:N-i]
V*=.95; W.write("voice.wav",sr,(np.clip(V,-1,1)*32000).astype(np.int16)); json.dump([[float(e[0]),float(e[1])]+list(e[2:]) for e in at],open("times.json","w")); q=np.arange(N)/sr
import beats; beats.BPM=60*16/8.8; beats.BAR=2.2
st=[]
def loopstem(parts,name):
    m=0
    for j,(prog,notes,g) in enumerate(parts): x=beats.render(notes,prog,f"t_{name}{j}",3); r=np.sqrt((x**2).mean())+1e-6; n=int(8.8*sr); m=m+x[n:2*n]*g*.055/r
    return m
sg=beats.songs()["sneaky"]; a=[loopstem(sg["L0"],"a"),loopstem(sg["L1"],"b"),loopstem([p for p in sg["L2"] if p[0]=="D"],"c"),loopstem([p for p in sg["L3"] if p[0]=="D"],"d")]
_,lp=W.read("loop70.wav"); lp=lp/32000.; lp=lp+1.0*S.sosfilt(S.butter(1,2600,"high",fs=sr,output="sos"),np.tile(lp,2))[len(lp):]; lp=lp/lp.std()*.062; lp=np.repeat(lp[:,None],2,1); d=int(.011*sr); w=S.sosfilt(S.butter(2,1200,"high",fs=sr,output="sos"),np.roll(lp[:,0],d)); lp=lp+.18*np.stack([w,-w],1)
n=int(8.8*sr); T0=[e for e in at if e[4]][0][1]; T1=T0+STOP-.02   # the second part of the owner's music comes in right after "For a SANDWICH!"
def tile(m,z0=T1): i=(np.arange(N)-int(z0*sr))%n; return m[i%len(m)]
hook=T1+8.8; find=lambda s:[e for e in at if s in e[5]][0][0]
def cur(p): return np.interp(q,*zip(*p))[:,None]
sect=[(0,0),(T1-.01,0),(T1,1.0),(hook,1.1),(find("Who let you"),.9),(find("Hi! I'd like")-.01,.9),(find("Hi! I'd like"),.25),(find("Then he grabbed")-.01,.3),(find("Then he grabbed"),1),(find("So Mikey did")-.01,1),(find("So Mikey did"),.35),(find("And this walnut traded")-.01,.45),(find("And this walnut traded"),1),(find("I tried to grab")-.01,1.0),(find("I tried to grab"),.35),(find("Guys! The Earth")-.01,.45),(find("Guys! The Earth"),1.05),(find("Then the big screen")-.01,1.1),(find("Then the big screen"),.35),(find("Fine. But get")-.01,.45),(find("Fine. But get"),.8),(find("Then another ship")-.01,.8),(find("Then another ship"),.3),(find("And this walnut sold US")-.01,.6),(find("And this walnut sold US"),1.1),(end-.02,1.1),(end,2.0),(N/sr,2.0)]
one_=np.clip((T0+.03-q)/.05,0,1)[:,None]; M=(tile(a[0])*1.15+tile(a[1])*cur([(0,0),(3,.2),(6,.75),(T1,.9)]))*one_
fin=cur([(0,0),(T1-.012,0),(T1,1.75),(end-.01,1.75),(end,2.7),(N/sr,2.7)]); body=np.where((q<end)[:,None],tile(lp),tile(lp,end)); dr=np.where((q<end)[:,None],tile(a[3]),tile(a[3],end)); lt=tile(a[2])
M=M+body*fin+dr*cur(sect)*1.25+lt*(q>T1)[:,None]*(q<end)[:,None]*.5
env=np.sqrt(np.convolve(V**2,np.ones(3307)/3307,"same")); dk=np.clip(env/.09,0,1)*(q<end); mid=S.sosfiltfilt(S.butter(2,[900,3800],"band",fs=sr,output="sos"),M,axis=0); M=(M-mid*(.5*dk)[:,None])*(1-.22*dk)[:,None]*np.where(q<end-.01,.74,1.0)[:,None]
F=np.zeros(N,np.float32)
def add(x,t,g): i=int(t*sr); x=x[:N-i]; F[i:i+len(x)]+=g*x
_,fh=W.read("../v15/fuhh.wav"); fh=fh/32000.
tt=np.arange(int(2*sr))/sr; s=np.sin(2*np.pi*np.cumsum(48+70*np.exp(-tt*22))/sr)*np.exp(-tt*2.4)+.2*S.lfilter(*S.butter(2,500/(sr/2)),np.random.default_rng(3).normal(size=len(tt)))*np.exp(-tt*14); bo=np.zeros(int(2.4*sr)); bo[:len(s)]+=s; i=int(.3*sr); bo[i:i+len(s)]+=.7*s; bo=np.tanh(1.5*bo)
for e in at:
    if e[4]: add(fh,e[1]-.02,.62 if e[1]==T0 else .42)
    elif e[3]: add(bo,e[1]-.1,.19)
F*=1-.35*dk*(np.abs(q-T0-.5)>.5); X=V[:,None]+M+F[:,None]; X*=np.clip((N/sr-q)/.35,0,1)[:,None]; W.write("x.wav",sr,(np.clip(X*.7,-1,1)*32000).astype(np.int16)); mm=M.mean(1)+F; W.write("noise.wav",sr,(np.clip(mm,-1,1)*32000).astype(np.int16))
subprocess.run(["ffmpeg","-v","error","-y","-i","x.wav","-af","loudnorm=I=-14.5:TP=-1.2:LRA=11,aresample=44100","-b:a","192k","full.mp3"],check=True)
db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-6); print("end",round(end,2),"total",round(N/sr,2),"second part in at",round(T1,2),"drums",round(hook,2)); print("fuhh",[(round(e[1],1),e[5][-26:]) for e in at if e[4]],"booms",sum(e[3] and not e[4] for e in at)); print("voice minus music per 5 s",[int(db(V[i:i+5*sr])-db(mm[i:i+5*sr])) for i in range(0,int(end*sr)-sr,5*sr)]); print("music per 5 s",[int(db(mm[i:i+5*sr])) for i in range(0,N-sr,5*sr)])
