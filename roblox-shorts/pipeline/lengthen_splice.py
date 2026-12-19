"""Splice lengthen K cuts into shots.json. Usage: splice.py EP ; reads episodes/EP/lengthen_cuts.json = [[clip, start, end, extra_fx, zoom], ...] one per planned cut."""
import json,sys,subprocess
R='/home/user/erfan-portfolio/roblox-shorts'; EP=sys.argv[1]
plan=json.load(open(f'{R}/episodes/{EP}/lengthen_plan.json'))[EP]
src=json.load(open(f'{R}/episodes/{EP}/lengthen_cuts.json'))
cuts=[c for cl in plan['clips'] for c in cl]; assert len(cuts)==len(src),(len(cuts),len(src))
D=json.load(open(f'{R}/episodes/{EP}/v_lengthen_base_shots.json')); S=D['shots']
nar=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{R}/episodes/{EP}/narration.mp3']))
END=nar+0.35
def end(s): return END if s[1]=='end' else s[1]
new=[]
for c,(clip,a,b,xfx,z) in zip(cuts,src):
    off=a+0.08; avail=b-0.08-off; span=c['t1']-c['t0']
    fx=[x for x in [xfx] if x]
    if span>avail: fx.append(f'slow:{max(0.5,round(avail/span,2))}')
    new.append([c['t0'],c['t1'],clip,0,z,z+0.04,[.5,.5],[.5,.5],0,';'.join(fx),round(off,2)])
out=[]
for s in S:
    a,e=s[0],end(s); segs=[(a,e)]
    for n in new:
        nxt=[]
        for (x,y) in segs:
            if n[1]<=x or n[0]>=y: nxt.append((x,y)); continue
            if x<n[0]: nxt.append((x,n[0]))
            if n[1]<y: nxt.append((n[1],y))
        segs=nxt
    for (x,y) in segs:
        if y-x<0.4: continue
        t=list(s); t[0]=round(x,3); t[1]=round(y,3)
        if x>a:
            k=float(t[9].split('slow:')[1].split(';')[0]) if 'slow:' in (t[9] or '') else 1
            t[10]=round(float(t[10] or 0)+(x-a)*k,3)
        out.append(t)
out+=new; out.sort(key=lambda s:s[0])
for i in range(1,len(out)): out[i-1][1]=out[i][0]
out[0][0]=0; out[-1][1]='end'
# clips that now run out -> slow
for s in out:
    p=f'{R}/episodes/{EP}/images/{s[2]}.mp4'
    try: cl=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
    except Exception: continue
    e=END if s[1]=='end' else s[1]; span=e-s[0]; off=float(s[10] or 0)
    k=float(s[9].split('slow:')[1].split(';')[0]) if 'slow:' in (s[9] or '') else 1
    if off+span*k>cl-0.05:
        k2=max(0.5,round((cl-0.08-off)/span,2))
        s[9]=';'.join([x for x in (s[9] or '').split(';') if x and not x.startswith('slow:')]+[f'slow:{k2}'])
D['shots']=out; json.dump(D,open(f'{R}/episodes/{EP}/shots.json','w'))
print(EP,len(S),'->',len(out),'shots;',len(new),'new')
