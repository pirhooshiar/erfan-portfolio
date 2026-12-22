# Re-time narration3 into 6 even cycles (52 frames each), synth city ambience, mix music. Writes mix.wav + words.json
import json, subprocess, numpy as np, wave
D='/tmp/claude-0/s/300375406314/scratchpad/loop/'
SR=44100; P=52/30; N=6; L=P*N; n=int(round(L*SR))
def load(path, sr=SR):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
v=load(D+'narration3.mp3')
W=[w for w in json.load(open(D+'stt3.json'))['words'] if w.get('type','word')=='word']
ands=[w['start'] for w in W if w['text'].lower().startswith('and')]
assert len(ands)==6, ands
there_last=W[-1]; assert there_last['text'].lower().startswith('there')
out=np.zeros(n,np.float32); words=[]
def put(seg_a,seg_b,dst,fade_out=0.01):
    a,b=int(seg_a*SR),int(seg_b*SR); s=v[a:b].copy(); f=int(0.006*SR)
    s[:f]*=np.linspace(0,1,f); fo=int(fade_out*SR); s[-fo:]*=np.linspace(1,0,fo)
    d=int(dst*SR); m=min(len(s),n-d); out[d:d+m]+=s[:m]; return dst-seg_a
LEAD=0.06
for i in range(5):
    a=ands[i]-0.03; b=ands[i+1]-0.05; sh=put(a,b,i*P+LEAD-0.03)
    words+=[dict(text=w['text'],start=w['start']+sh,end=w['end']+sh) for w in W if a<=w['start']<b]
# last cycle: "And in this town," then a held beat, then "there-" cut off by the loop seam
a=ands[5]-0.03; b=there_last['start']-0.06; sh=put(a,b,5*P+LEAD-0.03,0.03)
words+=[dict(text=w['text'],start=w['start']+sh,end=w['end']+sh) for w in W if a<=w['start']<b]
th0=there_last['start']-0.02; cut=0.13
d=L-cut; s=v[int(th0*SR):int((th0+cut)*SR)].copy(); f=int(0.005*SR); s[:f]*=np.linspace(0,1,f); s[-int(0.004*SR):]*=np.linspace(1,0,int(0.004*SR))
out[int(d*SR):int(d*SR)+len(s)]+=s[:n-int(d*SR)]
words.append(dict(text='there',start=d+0.02,end=L))
voice=out
# ---- city ambience (synth, loop-safe): traffic rumble, tyre swooshes, murmur, distant horns
rng=np.random.default_rng(4); M=n+int(1.0*SR); t=np.arange(M)/SR
def lp(x,fc):
    a=np.exp(-2*np.pi*fc/SR); y=np.empty_like(x); acc=0.0
    import scipy.signal as ss
    return ss.lfilter([1-a],[1,-a],x)
import scipy.signal as ss
def bp(x,lo,hi): b,a=ss.butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return ss.lfilter(b,a,x)
w=rng.standard_normal(M)
rumble=bp(w,40,220)*0.9
sw=np.zeros(M)
for c in rng.uniform(0,M/SR,9):  # passing cars: band noise with a bell envelope + pitch-ish sweep via band choice
    env=np.exp(-((t-c)/0.7)**2); sw+=env*bp(rng.standard_normal(M),300,1800)*0.7
mur=bp(rng.standard_normal(M),250,900)*(0.6+0.4*np.sin(2*np.pi*0.7*t+rng.uniform(0,6)))*0.35
horn=np.zeros(M)
for c,f0 in [(2.3,392),(6.9,466),(9.0,349)]:
    for k,dur in [(0,0.22),(0.32,0.38)]:
        on=(t>=c+k)&(t<c+k+dur); ph=2*np.pi*f0*t
        tone=(np.sin(ph)+0.5*np.sin(2*ph)+0.3*np.sin(3*ph)+0.25*np.sin(1.26*ph))*on
        e=np.minimum(1,np.minimum((t-c-k)/0.02,(c+k+dur-t)/0.04)).clip(0,1)
        horn+=tone*e*0.06
amb=rumble+sw+mur+horn
amb=bp(amb,35,6000); amb/=np.abs(amb).max()
# loop-safe: crossfade the extra tail over the head
x=int(0.6*SR); body=amb[:n].copy(); tail=amb[n:n+x]; fade=np.linspace(0,1,x)
body[:x]=body[:x]*fade+tail*(1-fade)
amb=body*0.22
mus=load('/home/user/erfan-portfolio/roblox-shorts/assets/music/private/numbers.mp3')[:n]*0.16
if len(mus)<n: mus=np.pad(mus,(0,n-len(mus)))
f=int(0.015*SR); mus[:f]*=np.linspace(0,1,f); mus[-f:]*=np.linspace(1,0,f)
mix=voice*1.0+amb+mus
pk=np.abs(mix).max(); mix=mix/max(pk,1)*0.95 if pk>0.95 else mix
pcm=(np.clip(mix,-1,1)*32767).astype('<i2')
with wave.open(D+'build/mix.wav','wb') as wv: wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(pcm.tobytes())
json.dump(words,open(D+'build/words.json','w'),indent=0)
print('len',L,'words',[(w['text'],round(w['start'],2)) for w in words])
