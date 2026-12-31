import json,subprocess,re,difflib,sys,numpy as np
k=sys.argv[1]; L=[l.rstrip("\n").split("|",2) for l in open("../v14/lines.txt")] if k=="B" else json.load(open("p3l.json" if k=="p3" else "parts.json")) if k=="p3" else json.load(open("parts.json"))[k]
J=k+".words.json"
j=json.loads(subprocess.run(["curl","-s","-m","110","https://api.elevenlabs.io/v1/speech-to-text","-H","xi-api-key: dummy","-F","model_id=scribe_v1","-F","language_code=en","-F",f"file=@{k}.mp3"],capture_output=True,text=True).stdout); json.dump(j,open(J,"w"))
n=lambda s:re.sub(r"[^a-z0-9 ]","",re.sub(r"\[[^\]]*\]","",s).lower()).split(); A=[(w,i) for i,l in enumerate(L) for w in n(l[2])]; B=[(w,x["start"],x["end"]) for x in j["words"] if x["type"]=="word" for w in n(x["text"])]
old=json.load(open("../v14/B.json" if k=="B" else k+".json"))["voice_segments"]; dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",k+".mp3"],capture_output=True,text=True).stdout)
st={};en={}
for o,a,b,c,d in difflib.SequenceMatcher(None,[a for a,_ in A],[b for b,_,_ in B],autojunk=False).get_opcodes():
    if o in("equal","replace") and b-a==d-c:
        for q in range(b-a): i=A[a+q][1]; st.setdefault(i,B[c+q][1]); en[i]=B[c+q][2]
print(k,"audio",round(dur,2),"last given end",round(old[-1]["end_time_seconds"],2),"lines",len(L),"found",len(st),"off by >0.25 s:",[(s["dialogue_input_index"],round(st[s["dialogue_input_index"]]-s["start_time_seconds"],2),L[s["dialogue_input_index"]][2][-24:]) for s in old if s["dialogue_input_index"] in st and abs(st[s["dialogue_input_index"]]-s["start_time_seconds"])>.25],"missing",[L[i][2] for i in range(len(L)) if i not in st])
json.dump(dict(st=st,en=en,dur=dur),open(k+".al.json","w"))
