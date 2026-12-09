import numpy as np,ym1,itertools,math,sys
from PIL import Image,ImageDraw
import os
pos,uv,idx=ym1.load(os.environ['MODEL']);ref=Image.open(os.environ['REF']).convert('RGBA')
S=128
mask=np.array(ref.resize((S,S)).split()[3])>128
ys,xs=np.nonzero(mask);mb=(xs.min(),ys.min(),xs.max(),ys.max())
pos=pos-(pos.min(0)+pos.max(0))/2
def rot(a,b,c):
    ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c)
    Ry=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]);Rx=np.array([[1,0,0],[0,cb,-sb],[0,sb,cb]]);Rz=np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])
    return Rz@Rx@Ry
def proj(R):
    p=pos@R.T;x=p[:,0];y=-p[:,1]
    w=max(x.max()-x.min(),y.max()-y.min());mw=max(mb[2]-mb[0],mb[3]-mb[1])
    s=mw/w;cx=(x.max()+x.min())/2;cy=(y.max()+y.min())/2
    X=(x-cx)*s+(mb[0]+mb[2])/2;Y=(y-cy)*s+(mb[1]+mb[3])/2
    return X,Y,p[:,2],(s,cx,cy)
def iou(R):
    X,Y,_,_=proj(R);im=Image.new('1',(S,S));d=ImageDraw.Draw(im)
    for t in idx:d.polygon([(X[t[0]],Y[t[0]]),(X[t[1]],Y[t[1]]),(X[t[2]],Y[t[2]])],fill=1)
    m=np.array(im);return (m&mask).sum()/max(1,(m|mask).sum())
if __name__=='__main__':
  best=[]
  for a in range(0,360,45):
    for b in range(-90,91,45):
      for c in range(0,360,45):
        r=rot(*map(math.radians,(a,b,c)));best.append((iou(r),a,b,c))
  best.sort(reverse=True);print(best[:5])
  cur=best[0]
  for step in (15,6,2):
    improved=True
    while improved:
      improved=False
      for da,db,dc in itertools.product((-step,0,step),repeat=3):
        if da==db==dc==0:continue
        a,b,c=cur[1]+da,cur[2]+db,cur[3]+dc;v=iou(rot(*map(math.radians,(a,b,c))))
        if v>cur[0]+1e-4:cur=(v,a,b,c);improved=True
  print('best',cur)
