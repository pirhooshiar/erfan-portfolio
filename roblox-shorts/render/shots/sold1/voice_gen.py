import json,subprocess,base64,sys
k=sys.argv[1]; T=dict(L="DTKMou8ccj1ZaWGBiotd",G="TX3LPaxmHKxFdv7VOQHJ",D="SOYHLrjzK2X1ezoPC6cr",Z="N2lVS1w4EtoT3dr4eOWO",M="XrExE9yKIg1WjnnlVkGX")
L=[l.rstrip("\n").split("|",2) for l in open("mom.txt" if k=="M" else "lines.txt")]
d=json.loads(subprocess.run(["curl","-s","-m","108","-H","xi-api-key: dummy","-H","Content-Type: application/json","-d",json.dumps(dict(model_id="eleven_v3",seed=dict(A=91,B=17,M=int(sys.argv[2]) if len(sys.argv)>2 else 5)[k],settings=dict(stability=.5 if k!="B" else 0.0),inputs=[dict(text=t,voice_id=T[w]) for w,_,t in L])),"https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_128"],capture_output=True,text=True).stdout)
if "audio_base64" not in d: sys.exit(str(d)[:400])
open(f"{k}.mp3","wb").write(base64.b64decode(d.pop("audio_base64"))); json.dump(d,open(f"{k}.json","w")); print(k,"ok",len(d["voice_segments"]))
