import sys,subprocess,json,re,numpy as np,scipy.io.wavfile as W,scipy.signal as S
k=sys.argv[1]; sr=44100; BAR=4*60/109; OFF=.07
_,v=W.read("../v14/vB.wav"); v=v.astype(np.float32)/32000*.95; end=22.03; N=int(25.4*sr); V=np.zeros(N,np.float32); V[:min(N,len(v))]=v[:N]; q=np.arange(N)/sr; sg=lambda a:S.sosfilt
Z=np.load(f"st_{k}.npz"); st={a:Z[a].astype(np.float32)/8000 for a in Z}
B=lambda b:OFF+b*BAR   # drop = bar 8 (17.7 s, school ripped off), end = bar 10 (22.1 s)
def curve(pts): t,g=zip(*pts); return np.interp(q,t,g)
G=dict(L0=curve([(0,1.1),(B(2),1.1),(B(4),1.05),(B(8),.9),(B(10)-.03,.9),(B(10),1.5)]),
       L1=curve([(0,0),(B(2)-.05,0),(B(2),.7),(B(4),.9),(B(8),1),(B(10)-.03,1),(B(10),1.5)]),
       L2=curve([(0,0),(B(4)-.05,0),(B(4),.55),(B(7),.9),(B(8)-.05,1),(B(8),.9),(B(10)-.03,.9),(B(10),1.4)]),
       L3=curve([(0,0),(B(8)-.02,0),(B(8),.85),(B(10)-.03,.85),(B(10),2.1)]))
M=np.zeros((N,2),np.float32); o=int(OFF*sr)
for a in G: m=st[a][:N-o]; M[o:o+len(m)]+=m*G[a][o:o+len(m),None]
M+=.6*S.sosfilt(S.butter(1,3000,"high",fs=sr,output="sos"),M,axis=0)  # clear top end
# room for the talking: dip only the band where words live, and a gentle dip overall
env=np.sqrt(np.convolve(V**2,np.ones(3307)/3307,"same")); d=np.clip(env/.09,0,1)*(q<end)
mid=S.sosfiltfilt(S.butter(2,[900,3800],"band",fs=sr,output="sos"),M,axis=0); M=(M-mid*(.55*d)[:,None])*(1-.30*d)[:,None]*np.where(q<end+.03,.72,1.0)[:,None]
F=np.zeros(N,np.float32)
def add(x,t,g): i=int(t*sr); x=x[:N-i]; F[i:i+len(x)]+=g*x
_,fu=W.read("fuhh.wav"); fu=fu.astype(np.float32)/32000
def boom():
    t=np.arange(int(2.0*sr))/sr; s=np.sin(2*np.pi*np.cumsum(48+70*np.exp(-t*22))/sr)*np.exp(-t*2.4)+.2*S.lfilter(*S.butter(2,500/(sr/2)),np.random.default_rng(3).normal(size=len(t)))*np.exp(-t*14); r=np.zeros(int(2.4*sr)); r[:len(s)]+=s; i=int(.3*sr); r[i:i+len(s)]+=.7*s; return np.tanh(1.5*r)
add(fu,9.50,.42); add(fu,19.78,.36); add(boom(),13.95,.20); add(boom(),20.75,.17)
t=np.arange(int(1.8*sr))/sr; r=S.sosfilt(S.butter(2,[900,7000],"band",fs=sr,output="sos"),np.random.default_rng(2).normal(size=len(t)))*(t/1.8)**3; add(r,B(8)-1.8,.05)
W.write(f"m_{k}.wav",sr,(np.clip(M*2.2,-1,1)*32000).astype(np.int16)) if 0 else None
F*=1-.35*d
X=V[:,None]+M+F[:,None]; X*=np.clip((N/sr-q)/.35,0,1)[:,None]; W.write(f"x_{k}.wav",sr,(np.clip(X*.7,-1,1)*32000).astype(np.int16))
subprocess.run(["ffmpeg","-v","error","-y","-i",f"x_{k}.wav","-af","loudnorm=I=-14.5:TP=-1.2:LRA=11,aresample=44100","-b:a","192k",f"{k}.mp3"],check=True)
m=M.mean(1)+F; db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-6); hi=S.sosfilt(S.butter(4,2500,"high",fs=sr,output="sos"),M.mean(1))
j=json.loads(subprocess.run(["curl","-s","-m","80","https://api.elevenlabs.io/v1/speech-to-text","-H","xi-api-key: dummy","-F","model_id=scribe_v1","-F",f"file=@{k}.mp3"],capture_output=True,text=True).stdout)
w=lambda s:re.sub(r"[^a-z ]"," ",re.sub(r"\[[^\]]*\]|\([^)]*\)|'","",s).lower()).split(); L=[l.split("|",2)[2] for l in open("../v14/lines.txt")]; import difflib; a=w(" ".join(L)); b=w(j["text"]); s=difflib.SequenceMatcher(None,a,b,autojunk=False)
print(k,"match",round(s.ratio(),3),[(a[i:r],b[u:z]) for o_,i,r,u,z in s.get_opcodes() if o_!="equal"],"\n music dB/2s",[int(db(m[i:i+2*sr])) for i in range(0,N-sr,2*sr)],"voice-music",[int(db(V[i:i+2*sr])-db(m[i:i+2*sr])) for i in range(0,int(end*sr)-sr,2*sr)],"brightness (highs vs all)",round(db(hi)-db(M.mean(1)),1))
