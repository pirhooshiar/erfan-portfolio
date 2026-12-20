"""Burn 'wait for the ending' banners into a Short (owner rule Dec 20: every video hypes its ending).
usage: python3 end_tease.py in.mp4 out.mp4 [--mid auto|SECONDS|none]
Default: "WAIT FOR THE ENDING 😳" for 0.15–3.2 s, plus one mid reminder "THE ENDING THOUGH… 👀" for 2.5 s at ~50% of the video.
Only use when the ending really pays off (a twist or reveal): never promise what the video doesn't deliver."""
import sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
src,out=sys.argv[1:3]; mid='auto'
if '--mid' in sys.argv: mid=sys.argv[sys.argv.index('--mid')+1]
probe=lambda e: subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',e,'-of','csv=p=0',src]).decode().strip()
W,H=[int(x) for x in probe('stream=width,height').split(',')]
D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]).decode())
def banner(text,emo,color):
  F=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',int(W*0.068))
  E=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
  tw=int(F.getlength(text)); es=int(W*0.085); pad=int(W*0.04); bw=tw+es+pad*3; bh=int(W*0.13)
  im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); x0=(W-bw)//2; y0=int(H*0.085)
  d.rounded_rectangle([x0,y0,x0+bw,y0+bh],radius=bh//2,fill=color,outline='white',width=6)
  d.text((x0+pad,y0+bh/2),text,font=F,fill='white',anchor='lm',stroke_width=3,stroke_fill=(40,0,30))
  e=Image.new('RGBA',(140,140)); ImageDraw.Draw(e).text((0,0),emo,font=E,embedded_color=True)
  e=e.crop(e.getbbox()).resize((es,es)); im.alpha_composite(e,(x0+pad*2+tw,y0+(bh-es)//2))
  p=tempfile.mktemp(suffix='.png'); im.save(p); return p
shows=[(0.15,3.2,banner('WAIT FOR THE ENDING','😳',(255,40,90,235)))]
if mid!='none':
  m=D*0.5 if mid=='auto' else float(mid)
  shows.append((m,m+2.5,banner('THE ENDING THOUGH…','👀',(120,60,255,235))))
args=['ffmpeg','-v','error','-y','-i',src]; fc=[]; last='0:v'
for i,(a,b,p) in enumerate(shows):
  args+=['-loop','1','-t',str(D),'-i',p]
  fc.append(f"[{i+1}:v]format=rgba,fade=in:st={a}:d=0.2:alpha=1,fade=out:st={b-0.25}:d=0.25:alpha=1[b{i}]")
  fc.append(f"[{last}][b{i}]overlay=0:0:enable='between(t,{a},{b})'[v{i}]"); last=f'v{i}'
args+=['-filter_complex',';'.join(fc),'-map',f'[{last}]','-map','0:a','-t',str(D),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','copy',out]
subprocess.run(args,check=True); print('banners at',[(round(a,1),round(b,1)) for a,b,_ in shows])
