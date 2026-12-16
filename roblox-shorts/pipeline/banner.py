from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import sys
art=Image.open(sys.argv[1]).convert('RGB'); out=sys.argv[2]
L1=sys.argv[3] if len(sys.argv)>3 else 'BLOCKTOWN'; L2=sys.argv[4] if len(sys.argv)>4 else 'TALES'
W,H=2560,1440
# background: art covers banner, blurred
sky=art.crop((0,0,1344,330)).transpose(Image.FLIP_TOP_BOTTOM); sky=Image.fromarray(__import__('numpy').vstack([__import__('numpy').array(art.crop((0,0,1344,330))),__import__('numpy').array(sky)])); s=max(W/sky.width,H/sky.height)
bg=sky.resize((int(sky.width*s)+1,int(sky.height*s)+1),Image.LANCZOS)
bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H))
bg=bg.filter(ImageFilter.GaussianBlur(14)); bg=ImageEnhance.Color(bg).enhance(1.3)
# darken a bit for title contrast
bg=Image.blend(bg,Image.new('RGB',(W,H),(30,10,60)),0.25)
# foreground: the three characters, feathered, in safe area right side
fg=art.crop((170,250,1150,752)); fh=500; fw=int(fg.width*fh/fg.height)
fg=fg.resize((fw,fh),Image.LANCZOS); fg=ImageEnhance.Color(fg).enhance(1.2)
m=Image.new('L',(fw,fh),0); d=ImageDraw.Draw(m); f=40
d.rounded_rectangle((f,f,fw-f,fh+200),radius=60,fill=255); m=m.filter(ImageFilter.GaussianBlur(28))
x0=2053-fw+40; y0=940-fh
bg.paste(fg,(x0,y0),m)
d=ImageDraw.Draw(bg)
def text(xy,t,size,fill,stroke=14,anchor='la',rot=0):
    fnt=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',size)
    l=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(l)
    ld.text((xy[0]+8,xy[1]+10),t,font=fnt,fill=(70,20,120,255),stroke_width=stroke,stroke_fill=(70,20,120,255),anchor=anchor)
    ld.text(xy,t,font=fnt,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0),anchor=anchor)
    if rot: l=l.rotate(rot,center=xy,resample=Image.BICUBIC)
    bg.paste(l,(0,0),l)
tx=x0-30  # right edge of text block
text((tx,500),L1,120,(255,255,255),anchor='ra',rot=3)
text((tx,620),L2,190,(255,214,0),anchor='ra',rot=3)
# pill tagline
fnt=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',44)
t="NEW STORY EVERY DAY!"; bb=d.textbbox((0,0),t,font=fnt); tw=bb[2]-bb[0]
px1=tx; px0=px1-tw-70; py0=840; py1=py0+80
d.rounded_rectangle((px0+6,py0+8,px1+6,py1+8),radius=40,fill=(70,20,120))
d.rounded_rectangle((px0,py0,px1,py1),radius=40,fill=(255,60,90),outline=(0,0,0),width=6)
d.text(((px0+px1)//2,(py0+py1)//2),t,font=fnt,fill=(255,255,255),anchor='mm')
bg.save(out,quality=92)
