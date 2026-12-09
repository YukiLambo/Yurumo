import numpy as np,math,os
from PIL import Image
import fit
N=512
def raster(R,tex=None):
    X,Y,Z,_=fit.proj(R);X=X*N/fit.S;Y=Y*N/fit.S
    zb=np.full((N,N),-1e9);fid=np.full((N,N),-1,int);bary=np.zeros((N,N,3))
    for f,t in enumerate(fit.idx):
        xs,ys,zs=X[t],Y[t],Z[t]
        x0,x1=max(0,int(xs.min())),min(N-1,int(xs.max())+1);y0,y1=max(0,int(ys.min())),min(N-1,int(ys.max())+1)
        if x1<x0 or y1<y0:continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        d=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
        if abs(d)<1e-9:continue
        l0=((ys[1]-ys[2])*(gx-xs[2])+(xs[2]-xs[1])*(gy-ys[2]))/d;l1=((ys[2]-ys[0])*(gx-xs[2])+(xs[0]-xs[2])*(gy-ys[2]))/d;l2=1-l0-l1
        ins=(l0>=-1e-6)&(l1>=-1e-6)&(l2>=-1e-6);z=l0*zs[0]+l1*zs[1]+l2*zs[2]
        sub=zb[y0:y1+1,x0:x1+1];upd=ins&(z>sub)
        sub[upd]=z[upd];fid[y0:y1+1,x0:x1+1][upd]=f
        b=bary[y0:y1+1,x0:x1+1];b[upd]=np.stack([l0,l1,l2],-1)[upd]
    return zb,fid,bary
def textured(R,tex):
    zb,fid,bary=raster(R);T=np.array(tex.convert('RGB'));H,W=T.shape[:2]
    out=np.full((N,N,3),255,np.uint8);m=fid>=0
    t=fit.idx[fid[m]];u=(bary[m][:,:,None]*fit.uv[t]).sum(1)
    out[m]=T[np.clip((u[:,1]*H).astype(int),0,H-1),np.clip((u[:,0]*W).astype(int),0,W-1)]
    return out,m
