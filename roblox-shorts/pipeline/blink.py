"""Usage: python3 pipeline/blink.py episodes/epNN
Reads shots.json "eyes": {"image_name": [[x,y,w,h], ...]} (pixel boxes of each dark eye in the full-res
image) and writes images/<name>_blink.png with the eyes closed. Find boxes with pipeline/find_eyes.py."""
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
ep=sys.argv[1]; cfg=json.load(open(f'{ep}/shots.json'))
for f,eyes in cfg.get('eyes',{}).items():
    im=Image.open(f'{ep}/images/{f}.png').convert('RGB'); a=np.array(im).astype(float); out=a.copy()
    for (x,y,w,h) in eyes:
        pad=max(8,int(w*0.35)); x0,x1=x-pad,x+w+pad
        for yy in range(y-pad,y+h+pad):
            L=np.median(a[yy,x0-int(w*0.6):x0-2],axis=0); R=np.median(a[yy,x1+2:x1+int(w*0.6)],axis=0)
            t=np.linspace(0,1,x1-x0)[:,None]; out[yy,x0:x1]=L*(1-t)+R*t
    res=Image.fromarray(out.clip(0,255).astype('uint8'))
    mask=Image.new('L',im.size,0); md=ImageDraw.Draw(mask)
    for (x,y,w,h) in eyes:
        pad=max(8,int(w*0.35)); md.ellipse([x-pad,y-pad,x+w+pad,y+h+pad],fill=255)
    res=Image.composite(res,im,mask.filter(ImageFilter.GaussianBlur(3))); d=ImageDraw.Draw(res)
    for (x,y,w,h) in eyes:
        cy=y+int(h*0.62); d.arc([x-int(w*.15),cy-int(h*.18),x+w+int(w*.15),cy+int(h*.18)],20,160,fill=(25,20,20),width=max(6,int(h*.11)))
    res.save(f'{ep}/images/{f}_blink.png')
    print('blink frame:',f)
