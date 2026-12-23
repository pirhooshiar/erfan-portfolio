import json, subprocess, os, re, sys
from PIL import Image, ImageDraw, ImageFont
D='/tmp/claude-0/s/300375406314/scratchpad/loop/'; B=D+'build/'
# argv: [dive.mp4] [out name]  (v2: out/loop/city_dive_v2.mp4 city_loop_v2.mp4, the Blender render)
dive=sys.argv[1] if len(sys.argv)>1 else '/home/user/erfan-portfolio/roblox-shorts/render/out/loop/city_dive.mp4'
NAME=sys.argv[2] if len(sys.argv)>2 else 'city_loop.mp4'
W,H=1080,1920; FPS=30; L=312/FPS
words=json.load(open(B+'words.json'))
font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',150)
os.makedirs(B+'cap',exist_ok=True); inputs=[]; flt=[]
# 1. the dive frames 0..51, six times (frame 52 == frame 0, left out)
subprocess.run(['ffmpeg','-v','error','-y','-i',dive,'-vf','trim=start_frame=0:end_frame=52,setpts=PTS-STARTPTS,loop=5:size=52:start=0,fps=30',
  '-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p',B+'video6.mp4'],check=True)
for i,w in enumerate(words):
    txt=re.sub(r'[^A-Za-z]','',w['text']).upper()
    col='#FFD23F' if txt=='TOWN' else '#FFFFFF'
    im=Image.new('RGBA',(W,300),(0,0,0,0)); d=ImageDraw.Draw(im)
    bb=d.textbbox((0,0),txt,font=font,stroke_width=14); tw=bb[2]-bb[0]
    d.text(((W-tw)/2-bb[0],150-(bb[3]+bb[1])/2),txt,font=font,fill=col,stroke_width=14,stroke_fill='#000000')
    p=B+f'cap/{i:02d}.png'; im.save(p)
    t0=w['start']; t1=words[i+1]['start'] if i+1<len(words) else L
    t1=min(t1, t0+0.6) if i+1<len(words) and txt!='TOWN' else t1
    inputs+=['-i',p]; flt.append((i+2,t0,t1))
fc='[0:v]null[v0];'; prev='v0'
for k,(idx,t0,t1) in enumerate(flt):
    fc+=f"[{prev}][{idx}:v]overlay=0:{int(H*0.40)-150}:enable='between(t,{t0:.3f},{t1-0.001:.3f})'[v{k+1}];"; prev=f'v{k+1}'
fc=fc.rstrip(';')
subprocess.run(['ffmpeg','-v','error','-y','-i',B+'video6.mp4','-i',B+'mix.wav',*inputs,'-filter_complex',fc,'-map',f'[{prev}]','-map','1:a',
  '-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k','-t',f'{L:.4f}','-movflags','+faststart',D+NAME],check=True)
print('ok')
