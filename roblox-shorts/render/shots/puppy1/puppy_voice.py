"""Puppy story voices: one recording per line, pitched per kid, joined. Usage: puppy_voice.py WORKDIR [mikey_pitch]"""
import sys,os,json,re,subprocess,difflib,numpy as np,scipy.io.wavfile as W
from concurrent.futures import ThreadPoolExecutor as P
D=os.path.dirname(os.path.abspath(__file__)); os.chdir(sys.argv[1]); mp=float(sys.argv[2]) if len(sys.argv)>2 else 1.15
V=dict(F=("DTKMou8ccj1ZaWGBiotd",1.24,1.2),T=("SOYHLrjzK2X1ezoPC6cr",1.24,1.2),M=("wGkprrTXgBM5EC3Znt6U",mp,1.14),B=("JBFqnCBsd6RMkjVDRZzb",.94,1.1))
UP={15:1.17,20:1.17,22:1.2,25:1.22,52:1.17,69:1.17,37:1.15,67:1.15}  # calm lines that came out too low for a kid
L=[l.rstrip("\n").split("|",1) for l in open(D+"/lines.txt")]; J=[(i,w,t) for i,(ws,t) in enumerate(L) for w in ws]; sr=44100; A="https://api.elevenlabs.io/v1/"; H=["-H","xi-api-key: dummy"]
def gen(j):
    i,w,t=j; v,p,s=V[w]; p*=UP.get(i,1); f=f"r{i:02d}{w}"
    for k in range(3):
        if os.path.exists(f+".mp3"): break
        r=subprocess.run(["curl","-s","-m","40","-o",f+".tmp","-w","%{http_code}",*H,"-H","Content-Type: application/json","-d",json.dumps(dict(model_id="eleven_v3",text=t,voice_settings=dict(stability=0.0,similarity_boost=.75,use_speaker_boost=True))),A+f"text-to-speech/{v}?output_format=mp3_44100_128"],capture_output=True,text=True).stdout
        if r=="200": os.rename(f+".tmp",f+".mp3")
    if not os.path.exists(f+".mp3"): return f
    subprocess.run(["ffmpeg","-v","error","-y","-i",f+".mp3","-af",f"silenceremove=start_periods=1:start_threshold=-40dB:stop_periods=-1:stop_duration=0.14:stop_threshold=-40dB,asetrate=44100*{p},aresample=44100,atempo={s/p:.4f}","-ac","1","-ar","44100",f+".wav"],check=True)
    x=W.read(f+".wav")[1].astype(float)/32768; x*=.14/np.sqrt((x[np.abs(x)>.02]**2).mean()); return np.tanh(x*1.1)/1.05
with P(5) as p: R=list(p.map(gen,J))
bad=[r for r in R if isinstance(r,str)]
if bad: sys.exit(f"missing {bad}")
by={}
for (i,w,t),x in zip(J,R): by.setdefault(i,[]).append(x)
o=[np.zeros(int(.1*sr))]; n=len(o[0]); T=[]
for i,(w,t) in enumerate(L):
    x=np.zeros(max(map(len,by[i])))
    for y in by[i]: x[:len(y)]+=y*(.75 if len(by[i])>1 else 1)
    T.append([round(n/sr,3),round((n+len(x))/sr,3),w,t]); g=np.zeros(int(.09*sr)); o+=[x,g]; n+=len(x)+len(g)
W.write("puppy.wav",sr,(np.clip(np.concatenate(o),-.97,.97)*32767).astype(np.int16)); json.dump(T,open("times.json","w"))
subprocess.run("ffmpeg -v error -y -i puppy.wav -af loudnorm=I=-16:TP=-1.5 -ar 44100 -b:a 160k Puppy_voices.mp3",shell=True,check=True)
d=json.loads(subprocess.run(["curl","-s","-m","90",*H,"-F","model_id=scribe_v2","-F","language_code=en","-F","file=@Puppy_voices.mp3",A+"speech-to-text"],capture_output=True,text=True).stdout)
N=lambda s:re.findall(r"[a-z0-9']+",re.sub(r"[\[(][^\])]*[\])]","",s).lower()); a=[x for l in L for x in N(l[1])]; b=N(d.get("text","")); m=difflib.SequenceMatcher(None,a,b,autojunk=False)
print("sec",round(n/sr,1),"words",len(a),len(b),"match",round(m.ratio(),3)); print([(" ".join(a[max(0,i-1):j])," ".join(b[max(0,k-1):l])) for t,i,j,k,l in m.get_opcodes() if t!="equal"])
print("slow lines",[(t[2],round(t[1]-t[0],1),t[3][:60]) for t in T if (t[1]-t[0])/max(1,len(N(t[3])))>.75])
