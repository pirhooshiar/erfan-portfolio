"""Usage: python3 pipeline/find_eyes.py episodes/epNN/images/foo.png x0 y0 x1 y1
Prints dark blobs (candidate eyes) inside the face box. Pick the two matching ones as [x,y,w,h].
Always verify with a crop before trusting it (white-ringed eyes may need threshold 60: add 5th arg)."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
f=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); th=int(sys.argv[6]) if len(sys.argv)>6 else 45
im=np.array(Image.open(f).convert('L')).astype(int); lab,n=ndimage.label(im[y0:y1,x0:x1]<th)
for i,s in enumerate(ndimage.find_objects(lab)):
    h=s[0].stop-s[0].start; w=s[1].stop-s[1].start; a=int((lab[s]==i+1).sum())
    if a>100 and 1.1<h/w<3.5: print([s[1].start+x0,s[0].start+y0,w,h],'area',a)
