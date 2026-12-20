"""Assemble a long countdown compilation from a plan.json.
plan = {"out": "...mp4", "work": "dir", "segments": [
  {"type":"video","path":"intro.mp4"},
  {"type":"card","rank":10,"title":"MUKBANG GAME","credit":"@Foltyn","vo":"path.wav"},
  {"type":"clip","src":"10_mukbang.mp4","start":"00:35.0","end":"00:50.7","cover":[0,0,500,470],"credit":"@Foltyn","pill":true,"mute":[[3.1,3.6]]},
  {"type":"react","vo":"path.wav"},            # freeze on the previous clip's last frame + our voice
  {"type":"bumper","src":"01_ink_game.mp4","at":"03:10.0","vo":"path.wav"}   # STAY FOR #1
]}
Every segment is rendered to 1920x1080 30 fps, AAC 48 kHz stereo, loudness -16 LUFS, then concatenated.
Code-made graphics only (0 credits)."""
import json, sys, os, subprocess, hashlib
from PIL import Image, ImageDraw, ImageFont
P=json.load(open(sys.argv[1])); WK=P['work']; os.makedirs(WK,exist_ok=True)
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=P.get('src_dir','.')
FB='/usr/share/fonts/opentype/inter/Inter-Black.otf'; FE='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
W,H=1920,1080
def ts(t):
  if isinstance(t,(int,float)): return float(t)
  p=[float(x) for x in t.split(':')]; return p[0]*60+p[1] if len(p)==2 else p[0]*3600+p[1]*60+p[2]
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]).decode())
def run(a): subprocess.run(['ffmpeg','-v','error','-y']+a,check=True)
ENC=['-r','30','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-ac','2']
def pill(text,emo,fill,size=54,path=None):
  F=ImageFont.truetype(FB,size); tw=int(F.getlength(text)); es=int(size*1.15); pad=int(size*.5); bh=int(size*1.7)
  bw=tw+pad*2+(es+pad//2 if emo else 0); im=Image.new('RGBA',(bw+8,bh+8)); d=ImageDraw.Draw(im)
  d.rounded_rectangle([4,4,bw+4,bh+4],radius=bh//2,fill=fill,outline='white',width=5)
  d.text((4+pad,4+bh/2),text,font=F,fill='white',anchor='lm',stroke_width=3,stroke_fill=(30,0,30))
  if emo:
    e=Image.new('RGBA',(140,140)); ImageDraw.Draw(e).text((0,0),emo,font=ImageFont.truetype(FE,109),embedded_color=True)
    e=e.crop(e.getbbox()).resize((es,es)); im.alpha_composite(e,(4+pad+tw+pad//2,4+(bh-es)//2))
  im.save(path); return path
def credit_cover(box,credit,path):  # covers a webcam box with a credit badge
  x0,y0,x1,y1=box; im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
  d.rounded_rectangle([x0,y0,x1,y1],radius=36,fill=(20,20,35,255),outline=(255,210,0),width=8)
  F=ImageFont.truetype(FB,60); f2=ImageFont.truetype(FB,38)
  cx=(x0+x1)/2; cy=(y0+y1)/2
  d.text((cx,cy-40),'CLIP BY',font=f2,fill=(255,210,0),anchor='mm')
  s=70
  while ImageFont.truetype(FB,s).getlength(credit)>(x1-x0-40): s-=4
  d.text((cx,cy+25),credit,font=ImageFont.truetype(FB,s),fill='white',anchor='mm')
  im.save(path); return path
pillp=pill('#1 IS CRAZY','👀',(120,60,255,235),path=f'{WK}/pill.png')
stayp=pill('STAY FOR #1','😳',(255,40,90,240),size=96,path=f'{WK}/stay.png')
parts=[]; last_clip=None
for i,s in enumerate(P['segments']):
  key=json.dumps(s,sort_keys=True)+(last_clip or '' if s['type']=='react' else '')
  o=f"{WK}/seg_{s['type']}_{hashlib.md5(key.encode()).hexdigest()[:10]}.mp4"; parts.append(o)
  if os.path.exists(o) and not P.get('force'): 
    if s['type']=='clip': last_clip=o
    continue
  t=s['type']
  if t=='video':
    run(['-i',s['path'],'-vf',f'scale={W}:{H},setsar=1,fps=30','-af','loudnorm=I=-16:TP=-1.5']+ENC+[o])
  elif t=='card':
    c=f'{WK}/card{i}.mp4'; vo=s.get('vo'); d=max(2.8,(dur(vo)+0.9) if vo else 2.8)
    subprocess.run(['python3',f'{HERE}/rank_card.py',str(s['rank']),s['title'],s.get('credit',''),c,str(d)],check=True)
    if vo: run(['-i',c,'-i',vo,'-filter_complex','[1:a]adelay=500|500,apad,loudnorm=I=-15:TP=-1.5[a]','-map','0:v','-map','[a]','-t',str(d)]+ENC+[o])
    else: run(['-i',c,'-f','lavfi','-t',str(d),'-i','anullsrc=r=48000:cl=stereo','-map','0:v','-map','1:a','-t',str(d)]+ENC+[o])
  elif t=='clip':
    a,b=ts(s['start']),ts(s['end']); src=os.path.join(SRC,s['src']); ins=['-ss',str(a),'-t',str(b-a),'-i',src]; fc=f'[0:v]scale={W}:{H},setsar=1,fps=30[v0]'; n=1; last='v0'
    for k,(h0,h1) in enumerate(s.get('hold',[])):  # hide a webcam cutaway: freeze the last good frame, keep the audio
      fp=f'{WK}/hold{i}_{k}.png'; run(['-ss',str(a+h0-0.05),'-i',src,'-frames:v','1','-update','1',fp])
      ins+=['-loop','1','-t',str(b-a),'-i',fp]; fc+=f";[{n}:v]scale={W}:{H}[h{n}];[{last}][h{n}]overlay=0:0:enable='between(t,{h0},{h1})'[v{n}]"; last=f'v{n}'; n+=1
    if s.get('cover'):
      ins+=['-i',credit_cover(s['cover'],s.get('credit',''),f'{WK}/cov{i}.png')]; fc+=f';[{last}][{n}:v]overlay=0:0[v{n}]'; last=f'v{n}'; n+=1
    if s.get('pill'):
      ins+=['-loop','1','-t','2.6','-i',pillp]; fc+=f';[{n}:v]format=rgba,fade=in:st=0.3:d=0.2:alpha=1,fade=out:st=2.3:d=0.3:alpha=1[p];[{last}][p]overlay=W-w-40:40:enable=\'between(t,0.3,2.6)\'[v{n}]'; last=f'v{n}'; n+=1
    af='loudnorm=I=-16:TP=-1.5'
    if s.get('mute')==[[0,99]] and P.get('bed'):  # whole clip muted: play our own music bed instead of silence
      ins+=['-ss',str(s.get('bed_at',P.get('bed_at',30))),'-i',P['bed']]; fc+=f';[{n}:a]volume=0.35,atrim=0:{b-a},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={max(0,b-a-0.4)}:d=0.4[a]'; n+=1
    else:
      for m0,m1 in s.get('mute',[]): af=f"volume=enable='between(t,{m0},{m1})':volume=0,"+af
      if s.get('fill') and P.get('bed'):  # source goes silent in these windows: lay our music bed under them
        f0,f1=s['fill']; ins+=['-ss',str(s.get('bed_at',P.get('bed_at',30))),'-i',P['bed']]; ms=int(f0*1000)
        fc+=f';[{n}:a]volume=0.35,atrim=0:{f1-f0},asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st={max(0,f1-f0-0.4)}:d=0.4,adelay={ms}|{ms},apad[bd];[0:a][bd]amix=inputs=2:duration=first:normalize=0[mx]'; n+=1
        fc+=f';[mx]{af},afade=t=in:d=0.08,afade=t=out:st={b-a-0.12}:d=0.12[a]'
      else: fc+=f';[0:a]{af},afade=t=in:d=0.08,afade=t=out:st={b-a-0.12}:d=0.12[a]'
    run(ins+['-filter_complex',fc,'-map',f'[{last}]','-map','[a]']+ENC+[o]); last_clip=o
  elif t=='react':
    vo=s['vo']; d=dur(vo)+0.7; fr=f'{WK}/fr{i}.png'
    run(['-sseof','-0.1','-i',last_clip,'-frames:v','1','-update','1',fr])
    run(['-loop','1','-i',fr,'-i',vo,'-filter_complex',f"[0:v]scale={W}:{H},zoompan=z='1+0.0012*on':d={int(d*30)}:s={W}x{H}:fps=30,eq=saturation=0.6:brightness=-0.05[v];[1:a]adelay=250|250,apad,loudnorm=I=-15:TP=-1.5[a]",'-map','[v]','-map','[a]','-t',str(d)]+ENC+[o])
  elif t=='bumper':
    a=ts(s['at']); d=2.2; src=os.path.join(SRC,s['src'])
    fc=f"[0:v]scale={W}:{H},setsar=1,fps=30,gblur=sigma=6[b];[1:v]format=rgba[s];[b][s]overlay=(W-w)/2:(H-h)/2[v]"
    if s.get('vo'): run(['-ss',str(a),'-t',str(d),'-i',src,'-loop','1','-t',str(d),'-i',stayp,'-i',s['vo'],'-filter_complex',fc+';[2:a]apad,loudnorm=I=-15[a]','-map','[v]','-map','[a]','-t',str(d)]+ENC+[o])
    else: run(['-ss',str(a),'-t',str(d),'-i',src,'-loop','1','-t',str(d),'-i',stayp,'-filter_complex',fc+';[0:a]volume=0.4[a]','-map','[v]','-map','[a]','-t',str(d)]+ENC+[o])
  print('seg',i,t,round(dur(o),2),flush=True)
json.dump([[p,seg] for p,seg in zip(parts,P['segments'])],open(f'{WK}/manifest.json','w'),indent=0)
lst=f'{WK}/list.txt'; open(lst,'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
run(['-f','concat','-safe','0','-i',lst,'-c','copy',P['out']]); print('OUT',P['out'],round(dur(P['out']),1))
