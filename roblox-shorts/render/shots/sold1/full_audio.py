import json,subprocess,re,sys,difflib,os,numpy as np,scipy.io.wavfile as W,scipy.signal as S
sys.path.insert(0,"../v15"); sr=44100; PIT=dict(L=1.10,G=1.36,D=1.24,Z=1.02,M=1.12); SP=1.23
def ff(a): return np.frombuffer(subprocess.run(["ffmpeg","-v","error"]+a+["-ac","1","-ar","44100","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
SRC=[("../v14/B",[l.rstrip("\n").split("|",2) for l in open("../v14/lines.txt")])]+[(k,v) for k,v in json.load(open("parts.json")).items()]
from concurrent.futures import ThreadPoolExecutor as P
UP=json.load(open("up.json"))   # calm Mikey lines lifted to his normal height
def one(a):
    f0,s,l=a; w=l[0]; f=PIT[w]; tp=max(.92,min(1.42,SP*1.26/f)); up=UP.get(l[2],1) if w=="G" else 1; x=(f",rubberband=pitch={up:.3f}:formant=preserved:transients=smooth" if up>1.02 else "")+(",aecho=.8:.45:30|47:.22|.12" if w=="Z" else ",highpass=300,lowpass=2600,aecho=.8:.5:12|21:.45|.3" if "[muffled" in l[2] else "")
    a=ff(["-i",f0+".mp3","-af",f"atrim={s['start_time_seconds']}:{s['end_time_seconds']},asetpts=N/SR/TB,silenceremove=start_periods=1:start_threshold=-38dB:stop_periods=-1:stop_duration=0.08:stop_threshold=-38dB,asetrate=44100*{f},aresample=44100,atempo={tp:.4f}{x}"])
    e=np.where(np.abs(a)>.02)[0]; a=a[max(0,e[0]-300):e[-1]+1600]; a=a*(.13/np.sqrt((a[np.abs(a)>.02]**2).mean())); a=np.tanh(a*1.15)/1.05; n=400; a[:n//2]*=np.linspace(0,1,n//2); a[-n:]*=np.linspace(1,0,n); return a
job=[(f,s,L[s["dialogue_input_index"]]) for f,L in SRC for s in json.load(open(f+".json"))["voice_segments"]]
job=[j for j in job if not(j[0]=="p2" and any(k in j[2][2] for k in ("what DID you","sold US","MIKEEEE")))]+[("p3",s,json.load(open("p3l.json"))[s["dialogue_input_index"]]) for s in json.load(open("p3.json"))["voice_segments"]]
k_=[i for i,j in enumerate(job) if "Get in, sweeties" in j[2][2]][0]; m_=job.pop(k_); job.insert([i for i,j in enumerate(job) if "what DID you" in j[2][2]][0]+1,m_)
with P(4) as p: v=list(p.map(one,job))
BEAT=.55; STOP=3*BEAT-.075  # shout on beat 1, song drops on beat 2, talking is back on beat 4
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

b1,a1=[1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585]; b2,a2=[1,-2,1],[1,-1.99004745483398,.99007225036621]
K=lambda x:S.lfilter(b2,a2,S.lfilter(b1,a1,x)); kd=lambda x:20*np.log10(np.sqrt(np.mean(K(x if x.ndim==1 else x.mean(1))**2))+1e-6)
talk=np.concatenate([V[int(e[0]*sr):int(e[1]*sr)] for e in at]); VL=kd(talk); lev=lambda x,db:x*10**((VL+db-kd(x))/20)   # db = against the talking, the way ears hear it
sg=beats.songs()["sneaky"]; a0=loopstem(sg["L0"],"a"); a1_=loopstem(sg["L1"],"b"); lt=loopstem([p for p in sg["L2"] if p[0]=="D"],"c"); n=int(8.8*sr); nb=int(BEAT*sr)
_,lp=W.read("loop70.wav"); lp=lp/32000.; lp=lp+.9*S.sosfilt(S.butter(1,2600,"high",fs=sr,output="sos"),np.tile(lp,2))[len(lp):]; lp=np.repeat(lp[:,None],2,1); d=int(.011*sr); w=S.sosfilt(S.butter(2,1200,"high",fs=sr,output="sos"),np.roll(lp[:,0],d)); lp=lp+.18*np.stack([w,-w],1); lp=np.roll(lp,-int(.139*sr),0)
# sliding bass, one slide a beat, 62 -> 31 Hz (measured in the loud part of the song); a little grit so phones can play it
z=np.arange(nb)/sr; fz=31.5+34*np.exp(-z*17); b8=np.sin(2*np.pi*np.cumsum(fz)/sr)*np.minimum(1,z/.004)*np.minimum(1,(BEAT-z)/.03)*(.55+.45*np.exp(-z*4)); b8=.75*b8+.42*S.sosfilt(S.butter(2,[70,420],"band",fs=sr,output="sos"),np.tanh(5*b8)); ck=S.sosfilt(S.butter(2,[1500,5000],"band",fs=sr,output="sos"),np.random.default_rng(1).normal(size=nb))*np.exp(-z*130)*.12; b8=b8+ck
bass=np.repeat(np.tile(b8,16)[:,None],2,1); n8=len(bass)
def tile(m,z0): i=(np.arange(N)-int(z0*sr))%len(m); return m[i]
F0=[e for e in at if e[4]][0]; T0=F0[1]+.02; T1=T0+BEAT; back=T1+2*BEAT; find=lambda s:[e for e in at if s in e[5]][0][0]
cur=lambda p:np.interp(q,*zip(*p))[:,None]; db=lambda x:10**(x/20)
# sneaky: right up to the last word, a bit bigger every bar
sn=lev(a0*1.1+a1_*.75+lt*.5,-10.5); s0=lev(a0,-11.5); g=cur([(0,0),(3.2,0),(5.5,1),(T0,1)]); M=(tile(s0,T0)*(1-g)+tile(sn,T0)*g)*np.clip((T0+.01-q)/.02,0,1)[:,None]
# the song: loud and full on the drop, then under the talking, bigger again when it gets crazy, loud at the end
big=cur([(0,1),(back-.01,1),(back+.25,.9),(find("Who let you"),.9),(find("Hi! I'd like"),.0),(find("Then he grabbed")-.02,.0),(find("Then he grabbed"),1),(find("So Mikey did")-.02,1),(find("So Mikey did"),.0),(find("And this walnut traded")-.02,.0),(find("And this walnut traded"),1),(find("I tried to grab"),1),(find("I tried to grab")+.02,.0),(find("Guys! The Earth")-.02,.0),(find("Guys! The Earth"),1),(find("Then the big screen"),1),(find("Then the big screen")+.02,.0),(find("Fine. But get")-.02,.0),(find("Fine. But get"),.8),(find("Then another ship"),.8),(find("Then another ship")+.02,0),(find("And this walnut sold US")-.02,0),(find("And this walnut sold US"),1),(N/sr,1)])
DROP,BED,END=-3.0,-13.3,-4.0
song=lev(lp[:n],0); bs=bass*np.sqrt((song**2).mean())/np.sqrt((bass**2).mean())*1.55; full=kd(song[:n8]+bs[:len(song)] if n8>=n else song[:n8]+bs); fix=db(VL-full)
gm=cur([(0,0),(T0-.004,0),(T0,db(-10)),(T1-.004,db(-8)),(T1,db(DROP)),(back-.12,db(DROP)),(back+.12,db(BED)),(end-.012,db(BED)),(end,db(END)),(N/sr,db(END))])*fix
on=(q<end)[:,None]; M=M+(q>=T0-.01)[:,None]*(np.where(on,tile(song,T1),tile(song,end))*(1+.12*(1-big))+np.where(on,tile(bs,T1),tile(bs,end))*big)*gm
env=np.sqrt(np.convolve(V**2,np.ones(3307)/3307,"same")); dk=np.clip(env/.09,0,1)*(q<end); mid=S.sosfiltfilt(S.butter(2,[900,3800],"band",fs=sr,output="sos"),M,axis=0); M=M-mid*(.35*dk)[:,None]
F=np.zeros(N)
def add(x,t,g): i=int(t*sr); x=x[:N-i]; F[i:i+len(x)]+=g*x
_,fh=W.read("../v15/fuhh.wav"); fh=lev(fh/32000.,0)
tt=np.arange(int(2.4*sr))/sr; sub=np.sin(2*np.pi*np.cumsum(32+60*np.exp(-tt*20))/sr)*np.exp(-tt*1.5); sub=np.tanh(2*sub)*np.clip((2.4-tt)/.4,0,1)
s=np.sin(2*np.pi*np.cumsum(48+70*np.exp(-tt[:2*sr]*22))/sr)*np.exp(-tt[:2*sr]*2.4)+.2*S.lfilter(*S.butter(2,500/(sr/2)),np.random.default_rng(3).normal(size=2*sr))*np.exp(-tt[:2*sr]*14); bo=np.zeros(int(2.4*sr)); bo[:len(s)]+=s; i=int(.3*sr); bo[i:i+len(s)]+=.7*s; bo=np.tanh(1.5*bo)
rv=np.random.default_rng(2).normal(size=int(.8*sr)); r_=np.arange(len(rv))/len(rv); rv=S.sosfilt(S.butter(2,[700,6000],"band",fs=sr,output="sos"),rv)*r_**3; add(lev(rv,-9),T0-.8,1)   # little pull into the hit
for e in at:
    if e[4]: add(fh,T0 if e is F0 else e[1]-.02,db(-5) if e is F0 else db(-7.5)); add(sub,T0 if e is F0 else e[1]-.02,.20 if e is F0 else .10)
    elif e[3]: add(bo,e[1]-.1,.13)
F*=1-.3*dk; X=V[:,None]+M+F[:,None]; X*=np.clip((N/sr-q)/.35,0,1)[:,None]; W.write("x.wav",sr,(np.clip(X*.7,-1,1)*32000).astype(np.int16)); mm=M.mean(1)
def rep(l,s,e): s,e=int(s*sr),int(e*sr); v_=kd(V[s:e]); print(f"{l}: voice {v_-VL:+.1f} song {kd(mm[s:e])-VL:+.1f} effects {kd(F[s:e])-VL:+.1f}")
print("all against the talking level"); rep("sneaky",.2,T0-.1); rep("shout",T0,T1); rep("drop alone",T1,back); rep("song under talk",back+.2,at[15][1]); rep("whole story",back+.2,end-.1); rep("loud end",end,end+2.2)
print("T0",round(T0,2),"song",round(T1,2),"talk back",[round(e[0],2) for e in at if e[0]>T0][0],"end",round(end,2),"clip",round(float(np.abs(X*.7).max()),2))
c=at[15][1]+.08; i=int(c*sr); a=X[:i].copy(); m=int(.02*sr); a[-m:]*=np.linspace(1,0,m)[:,None]; W.write("s20.wav",sr,(np.clip(np.concatenate([a,X[int(end*sr):]])*.7,-1,1)*32000).astype(np.int16))
