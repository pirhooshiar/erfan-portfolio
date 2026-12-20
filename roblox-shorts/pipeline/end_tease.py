"""Burn an 'end tease' banner into the first seconds of a Short (owner rule Dec 20: every video hypes its ending).
usage: python3 end_tease.py in.mp4 out.mp4 ["WAIT FOR THE ENDING"] [emoji] [start] [end]
Only use when the ending really pays off (a twist or reveal): never promise what the video doesn't deliver."""
import sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
src,out=sys.argv[1:3]; text=sys.argv[3] if len(sys.argv)>3 else 'WAIT FOR THE ENDING'
emo=sys.argv[4] if len(sys.argv)>4 else '😳'; t0=float(sys.argv[5]) if len(sys.argv)>5 else 0.15; t1=float(sys.argv[6]) if len(sys.argv)>6 else 3.2
W,H=[int(x) for x in subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',src]).decode().strip().split(',')]
F=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',int(W*0.068))
E=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
tw=int(F.getlength(text)); es=int(W*0.085); pad=int(W*0.04)
bw=tw+es+pad*3; bh=int(W*0.13)
im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); x0=(W-bw)//2; y0=int(H*0.085)
d.rounded_rectangle([x0,y0,x0+bw,y0+bh],radius=bh//2,fill=(255,40,90,235),outline='white',width=6)
d.text((x0+pad,y0+bh/2),text,font=F,fill='white',anchor='lm',stroke_width=3,stroke_fill=(90,0,30))
e=Image.new('RGBA',(140,140)); ImageDraw.Draw(e).text((0,0),emo,font=E,embedded_color=True)
e=e.crop(e.getbbox()).resize((es,es)); im.alpha_composite(e,(x0+pad*2+tw,y0+(bh-es)//2))
p=tempfile.mktemp(suffix='.png'); im.save(p)
fade=f"fade=in:st={t0}:d=0.2:alpha=1,fade=out:st={t1-0.25}:d=0.25:alpha=1"
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-loop','1','-t',str(t1+0.1),'-i',p,'-filter_complex',
 f"[1:v]format=rgba,{fade}[b];[0:v][b]overlay=0:0:enable='between(t,{t0},{t1})'[v]",'-map','[v]','-map','0:a','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','copy',out],check=True)
