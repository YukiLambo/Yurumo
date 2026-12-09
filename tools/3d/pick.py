import numpy as np,math,os,fit,render
from PIL import Image
tex=Image.open(os.environ['TEX']);ref=np.array(fit.ref.convert('RGB').resize((512,512))).astype(float);ra=np.array(fit.ref.split()[3].resize((512,512)))>128
cands=[tuple(map(int,c.split(','))) for c in os.environ['CANDS'].split(';')]
for c in cands:
    R=fit.rot(*map(math.radians,c));img,m=render.textured(R,tex);mm=m&ra
    err=np.abs(img[mm].astype(float)-ref[mm]).mean()
    print(c,'err',round(err,1));Image.fromarray(img).resize((256,256)).save('view_%d_%d_%d.png'%c)
