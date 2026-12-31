import re,json,subprocess,base64,sys
p="/home/user/erfan-portfolio/roblox-shorts/studio/scripts/2026-12-31/sold_the_earth_long.md"; K=dict(Franklin="L",Trevor="D",Mikey="G",Zorb="Z",Mom="M"); o=[];sec=0
for l in open(p):
    if l.startswith("## "): sec+=1
    m=re.match(r"(Franklin|Trevor|Mikey|Zorb|Mom): (.*)",l)
    if m: o.append([K[m[1]],"1" if "(BOOM)" in m[2] else "0",m[2].replace(" (BOOM)",""),sec])
o=o[16:]; parts={"p1":[x for x in o if x[3]<=5],"p2":[x for x in o if x[3]>5]}; json.dump(parts,open("parts.json","w")); print({k:(len(v),sum(len(x[2]) for x in v)) for k,v in parts.items()},o[0])
T=dict(L="DTKMou8ccj1ZaWGBiotd",G="TX3LPaxmHKxFdv7VOQHJ",D="SOYHLrjzK2X1ezoPC6cr",Z="N2lVS1w4EtoT3dr4eOWO",M="XrExE9yKIg1WjnnlVkGX")
from concurrent.futures import ThreadPoolExecutor as P
def go(k):
    r=subprocess.run(["curl","-s","-m","280","-H","xi-api-key: dummy","-H","Content-Type: application/json","-d",json.dumps(dict(model_id="eleven_v3",seed=17,settings=dict(stability=0.0),inputs=[dict(text=x[2],voice_id=T[x[0]]) for x in parts[k]])),"https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_128"],capture_output=True,text=True)
    try: d=json.loads(r.stdout)
    except Exception: return k,"bad",r.returncode,r.stdout[:200],r.stderr[:200]
    if "audio_base64" not in d: return k,str(d)[:300]
    open(k+".mp3","wb").write(base64.b64decode(d.pop("audio_base64"))); json.dump(d,open(k+".json","w")); return k,"ok",len(d["voice_segments"])
if "go" in sys.argv:
    with P(2) as p: [print(x) for x in p.map(go,parts)]
