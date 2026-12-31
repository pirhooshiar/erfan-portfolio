import sys,json,subprocess,re,difflib
from concurrent.futures import ThreadPoolExecutor as P
at=json.load(open("times.json")); n=lambda s:re.sub(r"[^a-z0-9 ]","",re.sub(r"\[[^\]]*\]","",s).lower()).split()
def go(k):   # three lines at a time, checked from the finished voice track
    a=at[k:k+3]; f=f"q{k}.wav"; subprocess.run(["ffmpeg","-v","error","-y","-ss",str(max(0,a[0][0]-.04)),"-t",str(a[-1][1]-a[0][0]+.08),"-i","voice.wav","-af","apad=pad_dur=0.8",f]); r=subprocess.run(["curl","-s","-m","50","https://api.elevenlabs.io/v1/speech-to-text","-H","xi-api-key: dummy","-F","model_id=scribe_v1","-F","language_code=en","-F",f"file=@{f}"],capture_output=True,text=True).stdout
    try: t=json.loads(r)["text"]
    except Exception: return k,0,r[:80],""
    w=n(" ".join(l[5] for l in a)); return k,round(difflib.SequenceMatcher(None,w,n(t),autojunk=False).ratio(),2)," ".join(w),t
with P(5) as p: R=list(p.map(go,map(int,sys.argv[1:]) if len(sys.argv)>1 else range(0,len(at),3)))
print("groups",len(R),"below .9:"); [print(r) for r in R if r[1]<.9 or len(sys.argv)>1]
