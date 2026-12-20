"""Countdown card for long compilations: spinning colour sunburst, bouncing #N, title and creator credit.
usage: python3 rank_card.py N "GAME OR MOMENT" "@creator" out.mp4 [seconds]"""
import sys, math, subprocess, tempfile, os
from PIL import Image, ImageDraw, ImageFont
n,title,credit,out=sys.argv[1:5]; dur=float(sys.argv[5]) if len(sys.argv)>5 else 2.8
W,H,FPS=1920,1080,30; F='/usr/share/fonts/opentype/inter/Inter-Black.otf'
PAL=[(255,70,70),(255,160,0),(255,225,0),(60,210,90),(40,160,255),(170,80,255)]
c1,c2=PAL[int(n)%6],PAL[(int(n)+3)%6]
def outlined(d,xy,t,f,fill,sw):
  x,y=xy; d.text((x+10,y+12),t,font=f,fill=(0,0,0),stroke_width=sw,stroke_fill=(0,0,0),anchor='mm')
  d.text(xy,t,font=f,fill=fill,stroke_width=sw,stroke_fill='black',anchor='mm')
def ease(t): # overshoot pop-in
  if t>=1: return 1
  return 1+2.7*(t-1)**3+1.7*(t-1)**2
tmp=tempfile.mkdtemp()
for i in range(int(dur*FPS)):
  t=i/FPS; im=Image.new('RGB',(W,H),c1); d=ImageDraw.Draw(im)
  a0=t*25; R=2400
  for k in range(16):  # sunburst rays
    a=math.radians(a0+k*22.5); b=math.radians(a0+k*22.5+11.25)
    d.polygon([(W/2,H/2),(W/2+R*math.cos(a),H/2+R*math.sin(a)),(W/2+R*math.cos(b),H/2+R*math.sin(b))],fill=c2)
  s=max(0.01,ease(min(1,t/0.45)))
  f=ImageFont.truetype(F,int(430*s)); outlined(d,(W/2,H/2-90),'#'+n,f,'white',int(22*s)+1)
  if t>0.35:
    s2=ease(min(1,(t-0.35)/0.35)); size=110
    while ImageFont.truetype(F,size).getlength(title)>1700: size-=4
    outlined(d,(W/2,H/2+230),title,ImageFont.truetype(F,max(1,int(size*s2))),(255,235,0),max(1,int(12*s2)))
  if t>0.6 and credit:
    outlined(d,(W/2,H/2+370),'clip: '+credit,ImageFont.truetype(F,60),'white',8)
  im.save(f'{tmp}/{i:04d}.png')
subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS),'-i',f'{tmp}/%04d.png','-c:v','libx264','-crf','19','-pix_fmt','yuv420p',out],check=True)
