import fit,math,itertools,os
cur=tuple(map(int,os.environ['START'].split(',')));v0=fit.iou(fit.rot(*map(math.radians,cur)));cur=(v0,)+cur
for step in (8,4,2,1):
  imp=True
  while imp:
    imp=False
    for d in itertools.product((-step,0,step),repeat=3):
      if d==(0,0,0):continue
      c=tuple(cur[i+1]+d[i] for i in range(3));v=fit.iou(fit.rot(*map(math.radians,c)))
      if v>cur[0]+1e-4:cur=(v,)+c;imp=True
print(cur)
