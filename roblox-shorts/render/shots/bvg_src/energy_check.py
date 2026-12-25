"""Energy check for a finished film or a test clip: color, brightness, motion between frames and cuts per minute, plus the first 3 seconds.
python3 energy_check.py NAME film.mp4   (the caption band is left out, so words do not count). Targets and the reference numbers are in studio/brain/DECISIONS.md, Dec 25."""
import sys,subprocess,numpy as np,json
n,p=sys.argv[1:3]; w,h=108,192; F=8
r=subprocess.run(["ffmpeg","-v","error","-threads","1","-i",p,"-an","-vf",f"fps={F},scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,h,w,3).astype(np.float32)
# leave out the caption band (55-82 % height) so words do not count as motion or color
a=np.concatenate([a[:,:105],a[:,158:]],1)
mx=a.max(3);mn=a.min(3); sat=((mx-mn)/np.maximum(mx,1)).mean((1,2)); br=a.mean((1,2,3))
rg=a[...,0]-a[...,1]; yb=.5*(a[...,0]+a[...,1])-a[...,2]
col=np.sqrt(rg.std((1,2))**2+yb.std((1,2))**2)+.3*np.sqrt(rg.mean((1,2))**2+yb.mean((1,2))**2)
d=np.abs(np.diff(a,axis=0)).mean((1,2,3)); cut=d>28; mot=d[~cut]
f=lambda k:(col[:k*F].mean(),br[:k*F].mean(),d[:k*F][~cut[:k*F]].mean())
c3=f(3)
print(f"{n:22s} {len(a)/F:6.1f}s color {col.mean():5.1f} sat {sat.mean():.2f} bright {br.mean():5.0f} motion {mot.mean():5.2f} still% {100*(mot<1.5).mean():4.0f} cuts/min {cut.sum()/(len(a)/F)*60:4.0f} | first3s color {c3[0]:5.1f} bright {c3[1]:4.0f} motion {c3[2]:5.2f}")
