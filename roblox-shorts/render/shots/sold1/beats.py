# three original loops, 109 BPM, real sampled instruments; each made of layers so the story can turn them up
import sys,subprocess,numpy as np,mido,os
BPM=109.0; BAR=4*60/BPM; PP=480; S16=PP//4; SF="/usr/share/sounds/sf3/MuseScore_General_Lite.sf3"
N={n:i for i,n in enumerate("C C# D Eb E F F# G Ab A Bb B".split())}; N.update({"D#":3,"G#":8,"A#":10,"Db":1})
def p(s): return N[s[:-1]]+12*(int(s[-1])+1)
def mel(txt,ln=.8,vel=96):
    o=[];b=0
    for bar in txt.strip().split("|"):
        t=bar.split(); assert len(t)==16,(len(t),bar)
        for i,x in enumerate(t):
            if x!=".": o.append((b*16+i,ln,p(x),vel+(10 if i%4==0 else 0)-(6 if i%2 else 0)))
        b+=1
    return o
def up(o,k,v=0): return [(a,l,n+k,min(127,x+v)) for a,l,n,x in o]
def bassline(roots,pat,ln=1.5,vel=100): return [(b*16+i,ln,p(r)+d,vel) for b,r in enumerate(roots) for i,d in pat]
def chords(ch,steps,ln=.8,vel=80): return [(b*16+i,ln,p(n),vel) for b,c in enumerate(ch) for i in steps for n in c.split()]
def dr(pat,note,vel): return [(b*16+i,.5,note,vel if isinstance(vel,int) else vel[i%len(vel)]) for b in range(4) for i in pat]
KICK,SN,CL,HH,OH,SNAP,WB,TAMB,CR=36,38,39,42,46,37,76,54,49
def songs():
    m1=mel("G5 . Bb5 . A5 G5 F#5 . G5 . D5 . Eb5 . D5 . | G5 . Bb5 . C6 C#6 D6 . . . D6 C6 Bb5 . A5 . | Eb6 . D6 . C6 . Bb5 C6 . C6 . A5 . Bb5 C6 . | D6 . C6 . Bb5 A5 F#5 . G5 . . . F#5 . D5 .")
    m2=mel("E5 . . C5 . . A4 . B4 C5 . E5 . . D#5 . | E5 . . A5 . . G#5 . A5 . E5 . C5 . . . | D5 . . F5 . . E5 D#5 D5 . . B4 . . C5 . | B4 . G#4 . B4 . D5 . C5 . . . A4 . B4 .",1.0)
    m3=mel("E5 . E5 G5 . E5 A5 . G5 E5 . D#5 E5 . B4 . | E5 . E5 G5 . E5 B5 . Bb5 A5 . G5 E5 . D5 . | C5 . E5 G5 . C6 B5 . G5 E5 . G5 A5 . G5 . | F#5 . D#5 F#5 . A5 B5 . A5 F#5 . D#5 B4 . D#5 .",.7)
    hats=dr(range(0,16,2),HH,[70,0,95,0]); hats=[h for h in hats if h[3]]
    return dict(
     sneaky=dict(L0=[(45,m1,1.0),(13,up(m1,12,-34),.5)],L1=[(58,bassline(["G2","G2","C2","D2"],[(0,0),(4,7),(8,0),(12,7)]),.9)],
       L2=[(70,up(m1,-24,-10),.7),(45,chords(["G4 Bb4 D5","G4 Bb4 D5","G4 C5 Eb5","F#4 A4 D5"],(2,6,10,14)),.6),("D",dr((4,12),SNAP,95)+dr((2,6,10,14),HH,60),.8)],
       L3=[("D",dr((0,6,8),KICK,118)+dr((4,12),SN,104)+dr((4,12),CL,96)+hats+[(0,1,CR,96)],1.0),(61,chords(["G3 Bb3 D4 G4","G3 Bb3 D4 G4","G3 C4 Eb4 G4","F#3 A3 D4 F#4"],(0,3,6,11),1.2,96),.62),(33,bassline(["G1","G1","C2","D2"],[(0,0),(3,0),(6,12),(8,0),(11,0),(14,7)]),1.0),(80,up(m1,0,-30),.33)]),
     goofy=dict(L0=[(12,m2,1.0),(79,up(m2,12,-30),.42)],L1=[(58,bassline(["A2","A2","D2","E2"],[(0,0),(8,-5)],2.2),1.0)],
       L2=[(105,chords(["A4 C5 E5","A4 C5 E5","A4 D5 F5","G#4 B4 E5"],(4,12),.9,84),.6),(71,up(m2,0,-14),.6),("D",dr((0,3,6,10,12),WB,78)+dr((4,12),SNAP,88),.8)],
       L3=[("D",dr((0,8,10),KICK,118)+dr((4,12),SN,100)+dr((4,12),CL,98)+hats+dr((2,6,10,14),TAMB,70)+[(0,1,CR,96)],1.0),(56,chords(["A4 C5 E5","A4 C5 E5","A4 D5 F5","G#4 B4 E5"],(0,6,8,14),.9,88),.5),(33,bassline(["A1","A1","D2","E2"],[(0,0),(4,7),(8,0),(10,0),(12,-5),(14,-1)]),1.0),(78,up(m2,12,-16),.45)]),
     chase=dict(L0=[(45,m3,1.0),(11,up(m3,12,-40),.4)],L1=[(38,bassline(["E2","E2","C2","B1"],[(i,0) for i in range(0,16,2)],1.0,88),.8)],
       L2=[(80,up(m3,0,-22),.36),(48,chords(["E4 G4 B4","E4 G4 Bb4","E4 G4 C5","D#4 F#4 B4"],(0,),14,62),.6),("D",hats+dr((4,12),SNAP,90),.8)],
       L3=[("D",dr((0,3,8,10),KICK,122)+dr((4,12),SN,112)+dr((4,12),CL,100)+dr(range(16),HH,[78,50,92,50])+[(0,1,CR,100)],1.0),(61,chords(["E3 G3 B3 E4","E3 G3 Bb3 E4","E3 G3 C4 E4","D#3 F#3 B3 D#4"],(0,3,6,8,11,14),.9,98),.6),(33,bassline(["E1","E1","C2","B1"],[(0,0),(2,0),(3,12),(6,0),(8,0),(10,0),(11,12),(14,0)],1.2),1.0),(81,up(m3,12,-34),.22)]))
def render(notes,prog,out,reps):
    mf=mido.MidiFile(ticks_per_beat=PP); tr=mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo",tempo=mido.bpm2tempo(BPM))); ch=9 if prog=="D" else 0
    if ch==0: tr.append(mido.Message("program_change",program=prog,channel=0))
    ev=[]; rng=np.random.default_rng(1)
    for r in range(reps):
        for a,l,n,v in notes:
            t=(r*64+a)*S16; v=int(np.clip(v+rng.integers(-5,6),1,127)); ev+=[(int(t),1,n,v),(int(t+l*S16),0,n,0)]
    ev.sort(key=lambda e:(e[0],e[1])); z=0
    for t,on,n,v in ev: tr.append(mido.Message("note_on" if on else "note_off",note=n,velocity=v,channel=ch,time=t-z)); z=t
    mf.save(out+".mid"); subprocess.run(["fluidsynth","-ni","-g","0.6","-R","1","-C","0","-r","44100","-o","synth.reverb.room-size=0.25","-o","synth.reverb.level=0.35","-F",out+".wav",SF,out+".mid"],check=True,capture_output=True)
    import scipy.io.wavfile as W; sr,x=W.read(out+".wav"); os.remove(out+".wav"); os.remove(out+".mid"); return x.astype(np.float32)/32768
if __name__=="__main__":
    k=sys.argv[1]; reps=int(sys.argv[2]) if len(sys.argv)>2 else 3; n=int((reps*4*BAR+1.5)*44100); o={}
    for L,parts in songs()[k].items():
        m=np.zeros((n,2),np.float32)
        for j,(prog,notes,g) in enumerate(parts):
            x=render(notes,prog,f"tmp_{k}_{L}_{j}",reps)[:n]; r=np.sqrt((x**2).mean())+1e-6; m[:len(x)]+=x*g*(.05/r if prog!="D" else .055/r)
        o[L]=m
    np.savez(f"st_{k}.npz",**{a:(b*8000).astype(np.int16) for a,b in o.items()}); print(k,{a:(round(float(np.sqrt((b**2).mean())),3),round(float(np.abs(b).max()),2)) for a,b in o.items()})
