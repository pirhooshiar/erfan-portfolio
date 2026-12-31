import json,subprocess,numpy as np
for k in ("p1","p2","p3"):
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",k+".mp3","-ac","1","-ar","44100","-f","f32le","-"],capture_output=True).stdout,np.float32); sr=44100; e=np.sqrt(np.convolve(x**2,np.ones(1323)/1323,"same"))[::441]
    a=json.load(open(k+".al.json")); n=len(a["st"]); st=[a["st"][str(i)] for i in range(n)]; en=[a["en"][str(i)] for i in range(n)]; cut=[max(0,st[0]-.3)]; tight=[]
    for i in range(n-1):
        lo,hi=int((en[i]-.06)*100),int((st[i+1]+.04)*100); hi=max(hi,lo+4); z=e[lo:hi]; q=z<max(.004,z.min()*1.5); idx=np.where(q)[0]; c=lo+int(np.median(idx)); cut.append(c/100); tight.append(round(float(z.min()),3))
    cut.append(min(a["dur"],en[-1]+1.2)); json.dump(dict(voice_segments=[dict(dialogue_input_index=i,start_time_seconds=cut[i],end_time_seconds=cut[i+1]) for i in range(n)]),open(k+".json","w")); print(k,"loudest sound at a cut",max(tight),[i for i,t in enumerate(tight) if t>.02])
