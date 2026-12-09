import numpy as np,math,os,fit,render
from PIL import Image,ImageFilter
ang=tuple(map(float,os.environ['ANG'].split(',')));R=fit.rot(*map(math.radians,ang))
tex=Image.open(os.environ['TEX']).convert('RGB');T=np.array(tex).astype(float);TH,TW=T.shape[:2]
refi=fit.ref;RW=refi.size[0];RA=np.array(refi).astype(float)
render.N=1024;zb,fid,_=render.raster(R)
X,Y,Z,_=fit.proj(R);sc=1024/fit.S;X=X*sc;Y=Y*sc
p=fit.pos@R.T
# per-face view normal z
a,b,c=p[fit.idx[:,0]],p[fit.idx[:,1]],p[fit.idx[:,2]];fn=np.cross(b-a,c-a);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
out=T.copy();W=np.zeros((TH,TW));col=np.zeros((TH,TW,3))
U=fit.uv[:,0]*TW;V=fit.uv[:,1]*TH
for f,t in enumerate(fit.idx):
    nz=fn[f,2]
    if nz<0.05:continue
    us,vs=U[t],V[t];x0,x1=max(0,int(us.min())),min(TW-1,int(us.max())+1);y0,y1=max(0,int(vs.min())),min(TH-1,int(vs.max())+1)
    if x1<x0 or y1<y0:continue
    gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
    d=(vs[1]-vs[2])*(us[0]-us[2])+(us[2]-us[1])*(vs[0]-vs[2])
    if abs(d)<1e-12:continue
    l0=((vs[1]-vs[2])*(gx-us[2])+(us[2]-us[1])*(gy-vs[2]))/d;l1=((vs[2]-vs[0])*(gx-us[2])+(us[0]-us[2])*(gy-vs[2]))/d;l2=1-l0-l1
    ins=(l0>=-.02)&(l1>=-.02)&(l2>=-.02)
    if not ins.any():continue
    px=l0*X[t[0]]+l1*X[t[1]]+l2*X[t[2]];py=l0*Y[t[0]]+l1*Y[t[1]]+l2*Y[t[2]];pz=l0*Z[t[0]]+l1*Z[t[1]]+l2*Z[t[2]]
    ix=np.clip(px.astype(int),0,1023);iy=np.clip(py.astype(int),0,1023)
    vis=np.abs(zb[iy,ix]-pz)<0.02
    ok=ins&vis
    if not ok.any():continue
    rx=np.clip((px*RW/1024).astype(int),0,RW-1);ry=np.clip((py*RW/1024).astype(int),0,RW-1)
    rc=RA[ry,rx];al=rc[...,3]/255
    w=np.clip((nz-0.05)/0.35,0,1)**1.5*al*ok
    sl=(slice(y0,y1+1),slice(x0,x1+1))
    upd=w>W[sl];W[sl][upd]=w[upd];col[sl][upd]=rc[...,:3][upd]
# colour-match hidden parts: affine per channel from overlapping texels
m=W>.6
A=T[m];B=col[m]
for k in range(3):
    s=B[:,k].std()/(A[:,k].std()+1e-6);o=B[:,k].mean()-s*A[:,k].mean()
    out[...,k]=np.clip(T[...,k]*s+o,0,255)
Wb=np.array(Image.fromarray((W*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float)/255
# fill small holes in col by blurring where W>0
res=out*(1-Wb[...,None])+col*Wb[...,None]
res[W==0]=out[W==0]
Image.fromarray(np.clip(res,0,255).astype(np.uint8)).save(os.environ['OUT'],quality=92)
print('covered',round((W>.5).mean(),3))
