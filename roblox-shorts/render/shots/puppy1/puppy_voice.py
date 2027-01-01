"""Puppy story voices: one recording per line, pitched per kid, joined. Usage: puppy_voice.py WORKDIR [mikey_pitch]"""
import sys,os,json,re,subprocess,difflib,numpy as np,scipy.io.wavfile as W
from concurrent.futures import ThreadPoolExecutor as P
D=os.path.dirname(os.path.abspath(__file__)); os.chdir(sys.argv[1]); mp=float(sys.argv[2]) if len(sys.argv)>2 else 1.36
V=dict(F=("DTKMou8ccj1ZaWGBiotd",1.24,1.2),T=("SOYHLrjzK2X1ezoPC6cr",1.24,1.2),M=("TX3LPaxmHKxFdv7VOQHJ",mp,1.5),B=("JBFqnCBsd6RMkjVDRZzb",.94,1.1))
UP={}  # calm lines that came out too low for a kid
L=[l.rstrip("\n").split("|",1) for l in open(D+"/lines.txt")]; J=[(i,w,t) for i,(ws,t) in enumerate(L) for w in ws if w!='N']; sr=44100; A="https://api.elevenlabs.io/v1/"; H=["-H","xi-api-key: dummy"]
def gen(j):
    i,w,t=j; v,p,s=V[w]; p*=UP.get(i,1); f=f"r{i:02d}{w}"
    for k in range(3):
        if os.path.exists(f+".mp3"): break
        r=subprocess.run(["curl","-s","-m","40","-o",f+".tmp","-w","%{http_code}",*H,"-H","Content-Type: application/json","-d",json.dumps(dict(model_id="eleven_v3",text=t,voice_settings=dict(stability=0.0,similarity_boost=.75,use_speaker_boost=True))),A+f"text-to-speech/{v}?output_format=mp3_44100_128"],capture_output=True,text=True).stdout
        if r=="200": os.rename(f+".tmp",f+".mp3")
    if not os.path.exists(f+".mp3"): return f
    subprocess.run(["ffmpeg","-v","error","-y","-i",f+".mp3","-af",f"silenceremove=start_periods=1:start_threshold=-40dB:stop_periods=-1:stop_duration=0.14:stop_threshold=-40dB,asetrate=44100*{p},aresample=44100,atempo={s/p:.4f}","-ac","1","-ar","44100",f+".wav"],check=True)
    x=W.read(f+".wav")[1].astype(float)/32768; x*=.14/np.sqrt((x[np.abs(x)>.02]**2).mean()); return np.tanh(x*1.1)/1.05
def narrator():
    """Adam, the whole narration as one take, cut back into lines at the quietest spot between them"""
    I=[i for i,(w,_) in enumerate(L) if w=="N"]; tx=""; 
    for i in I: tx+=L[i][1]+"\n\n"
    if not os.path.exists("adam.json"):
        d=json.loads(subprocess.run(["curl","-s","-m","100",*H,"-H","Content-Type: application/json","-d",json.dumps(dict(model_id="eleven_v3",text=tx,voice_settings=dict(stability=.5,similarity_boost=.75,use_speaker_boost=True))),A+"text-to-speech/pNInz6obpgDQGcFmaJgB/with-timestamps?output_format=mp3_44100_128"],capture_output=True,text=True).stdout)
        if "audio_base64" not in d: sys.exit(str(d)[:300])
        import base64; open("adam.mp3","wb").write(base64.b64decode(d.pop("audio_base64"))); json.dump(d,open("adam.json","w"))
    if not os.path.exists("adam.words.json"): subprocess.run(["curl","-s","-m","60","-o","adam.words.json",*H,"-F","model_id=scribe_v2","-F","language_code=en","-F","file=@adam.mp3",A+"speech-to-text"],check=True)
    g=[(x,w["start"],w["end"]) for w in json.load(open("adam.words.json"))["words"] if w["type"]=="word" for x in re.findall(r"[a-z0-9']+",w["text"].lower())]; h=[x for i in I for x in re.findall(r"[a-z0-9']+",re.sub(r"\[[^\]]*\]","",L[i][1]).lower())]
    assert [q[0] for q in g]==h,"Adam said something else"
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","adam.mp3","-ac","1","-ar","44100","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32); k=441; e=np.sqrt(np.convolve(x**2,np.ones(k*6)/k/6,"same"))[::k]
    cut=[0]; m=0
    for i in I[:-1]:
        m+=len(re.findall(r"[a-z0-9']+",re.sub(r"\[[^\]]*\]","",L[i][1]).lower())); u,v=int(g[m-1][2]*100)-3,int(g[m][1]*100)+3; cut.append((u+int(np.argmin(e[u:max(v,u+1)])))*k)
    cut.append(len(x)); out=[]
    for a,b in zip(cut,cut[1:]):
        W.write("n.wav",sr,(np.clip(x[a:b],-1,1)*32767).astype(np.int16)); subprocess.run(["ffmpeg","-v","error","-y","-i","n.wav","-af","silenceremove=start_periods=1:start_threshold=-40dB:stop_periods=-1:stop_duration=0.15:stop_threshold=-40dB,asetrate=44100*1.259921,aresample=44100,atempo=1.04","-ar","44100","n2.wav"],check=True)
        y=W.read("n2.wav")[1].astype(float)/32768; y*=.14/np.sqrt((y[np.abs(y)>.02]**2).mean()); out.append(np.tanh(y*1.1)/1.05)
    return dict(zip(I,out))
with P(5) as p: R=list(p.map(gen,J))
bad=[r for r in R if isinstance(r,str)]
if bad: sys.exit(f"missing {bad}")
by={i:[y] for i,y in narrator().items()}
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
ws=[w for w in d["words"] if w["type"]=="word"]   # every narrator line has its own words, nothing leaked from the next line
for q in T:
    if q[2]=="N":
        g=N(" ".join(w["text"] for w in ws if q[0]-.05<=(w["start"]+w["end"])/2<=q[1]+.05)); h=N(q[3])
        if g!=h: print("line",q[0],h[:3],h[-3:],"heard",g[:3],g[-3:])
