"""Trims pauses, speeds up an ElevenLabs take (e<k>.mp3 + e<k>.al alignment) and writes voice.wav + v.json for results.py. Run in the work dir: python3 results_voice.py <k> 1.456
The approved Adam sound: raised 4 semitones (asetrate x1.259921), total speed 1.456 for challenges (same as whos_the_noob)."""
import json,subprocess,sys,re,numpy as np
from scipy.io import wavfile
k,T,GAP=sys.argv[1],float(sys.argv[2]),.16; SR=44100
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"e{k}.mp3","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,"float32")
n=441; r=20*np.log10(np.sqrt((a[:len(a)//n*n].reshape(-1,n)**2).mean(1))+1e-7); q=r<r.max()-38
keep=[];cuts=[];i=0;pos=0   # list of (raw start, raw end)
while i<len(q):
    j=i
    while j<len(q) and q[j]==q[i]: j+=1
    s,e=i*n,j*n
    if q[i] and (e-s)>GAP*SR: h=int(GAP*SR/2); keep+=[(s,s+h),(e-h,e)] if s else [(e-int(.03*SR),e)]
    else: keep.append((s,e))
    i=j
f=int(.004*SR); out=[];mp=[];pos=0
for s,e in keep:
    x=a[s:e].copy()
    if len(x)>2*f: x[:f]*=np.linspace(.3,1,f) if out and mp[-1][1]!=s else 1; 
    out.append(x);mp.append((s,e,pos));pos+=e-s
def m(t):
    s0=t*SR
    for s,e,p in mp:
        if s0<e: return (p+max(0,s0-s))/SR/T
    return pos/SR/T
wavfile.write("t.wav",SR,(np.concatenate(out)*32000).astype("int16"))
subprocess.run(["ffmpeg","-v","error","-y","-i","t.wav","-af",f"asetrate={SR}*1.259921,aresample={SR},atempo={T/1.259921:.5f},acompressor=threshold=-20dB:ratio=3:attack=4:release=80:makeup=2,loudnorm=I=-14:TP=-1.2,aresample={SR}","voice.wav"],check=True)
d=json.load(open(f"e{k}.al")); ch,st,en=d["characters"],d["character_start_times_seconds"],d["character_end_times_seconds"]
w=[];tag=False;cur=None
for c,s,e in zip(ch,st,en):
    if c=="[": tag=True
    if tag or c.isspace():
        if cur: w.append(cur);cur=None
        if c=="]": tag=False
        continue
    cur=[(cur[0] if cur else "")+c,cur[1] if cur else s,e]
if cur: w.append(cur)
seg=[dict(text=x,start=round(m(s),3),end=round(m(e),3)) for x,s,e in w]
json.dump(dict(segments=seg),open("v.json","w")); print(len(seg),"dur",round(pos/SR/T,2)," ".join("%s@%.2f"%(x["text"],x["start"]) for x in seg))
