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
fg=art.crop((170,250,1150,752)); fh=430; fw=int(fg.width*fh/fg.height)
fg=fg.resize((fw,fh),Image.LANCZOS); fg=ImageEnhance.Color(fg).enhance(1.2)
m=Image.new('L',(fw,fh),0); d=ImageDraw.Draw(m); f=36
d.rounded_rectangle((f,f,fw-f,fh+200),radius=60,fill=255); m=m.filter(ImageFilter.GaussianBlur(24))
x0=2053-fw+30; y0=936-fh
bg.paste(fg,(x0,y0),m)
d=ImageDraw.Draw(bg)
FONT='/usr/share/fonts/opentype/inter/Inter-Black.otf'
tx=x0-10; maxw=tx-520
def fit(t,size,stroke):
    while True:
        fnt=ImageFont.truetype(FONT,size); b=fnt.getbbox(t,stroke_width=stroke)
        if b[2]-b[0]<=maxw or size<40: return fnt,b[3]-b[1]
        size-=4
def text(y,t,fnt,fill,stroke):
    l=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(l)
    ld.text((tx+8,y+10),t,font=fnt,fill=(70,20,120,255),stroke_width=stroke,stroke_fill=(70,20,120,255),anchor='ra')
    ld.text((tx,y),t,font=fnt,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0),anchor='ra')
    l=l.rotate(3,center=(tx,y),resample=Image.BICUBIC); bg.paste(l,(0,0),l)
f1,h1=fit(L1,150,12); f2,h2=fit(L2,190,14)
pill=80; gap=18; total=h1+gap+h2+gap+20+pill
y=508+(423-total)//2
text(y,L1,f1,(255,255,255),12); y+=h1+gap
text(y,L2,f2,(255,214,0),14); y+=h2+gap+20
fnt=ImageFont.truetype(FONT,44)
t="NEW STORY EVERY DAY!"; bb=d.textbbox((0,0),t,font=fnt); tw=bb[2]-bb[0]
px1=tx; px0=px1-tw-70; py0=y; py1=py0+pill
d.rounded_rectangle((px0+6,py0+8,px1+6,py1+8),radius=40,fill=(70,20,120))
d.rounded_rectangle((px0,py0,px1,py1),radius=40,fill=(255,60,90),outline=(0,0,0),width=6)
d.text(((px0+px1)//2,(py0+py1)//2),t,font=fnt,fill=(255,255,255),anchor='mm')
bg.save(out,quality=92)
