"""教学复算。Python 3 + numpy。键为断面序号0至12、拟建1或现状0、漫滩1或归槽0。未计桥涵损失，末两点流态待核。"""
from pathlib import Path
import numpy as np, math,json
ks=np.array([*range(0,2201,200),2313])
data=json.loads(Path(__file__).with_name('断面折点.json').read_text('utf8'))
def geometry(i,p,m):return data[f'{i}-{p}-{m}']
def wet(pts,H):
 A=P=T=0.
 for (a,z),(b,w) in zip(pts,pts[1:]):
  p,q=H-z,H-w
  if max(p,q)<=0:continue
  frac=1 if min(p,q)>=0 else max(p,q)/abs(p-q)
  dx=(b-a)*frac
  A+=dx*(max(0,p)+max(0,q))/2
  P+=math.hypot(b-a,w-z)*frac
  T+=dx
 return A,P,T
def run(Q,post,flood,delta=0):
 n=.027 if post else .033
 out=[]
 for i,k in enumerate(ks):
  pts=geometry(i,post,flood)
  def calc(H):
   a,p,t=wet(pts,H)
   if a<.01:return None
   v=Q/a;K=a*(a/p)**(2/3)/n;fr=v*math.sqrt(t/(9.81*a));E=H+v*v/19.62
   hf=(k-ks[i-1])*((Q/K)**2+(Q/out[-1][6])**2)/2 if i else 0
   return [k,H,a,p,t,v,K,fr,E,hf,E-hf-out[-1][8] if i else 0]
  if i==0:r=calc((43.08 if Q==26 else 43.36)+delta)
  else:
   hi=out[-1][1]+6
   for j in range(500):
    lo=hi-.025;tmp=calc(lo)
    if not tmp:raise ValueError((i,Q,post,flood))
    if tmp[-1]<=0:break
    hi=lo
   for _ in range(40):
    mid=(lo+hi)/2
    if calc(mid)[-1]>0:hi=mid
    else:lo=mid
   r=calc(hi)
  out.append(r)
 return np.array(out)
runs={(q,m,p):run(q,p,m) for q in (26,31.5) for m in (0,1) for p in (0,1)}
def lines(q):return np.array([runs[q,m,p][:,1] for m in (0,1) for p in (0,1)]).T
for q in (26,31.5):
 print('Q',q,'里程 归槽现状 归槽拟建 漫滩现状 漫滩拟建 漫滩拟建Fr 起推提高0.20m后拟建漫滩水位')
 print(np.round(np.c_[ks,lines(q),runs[q,1,1][:,7],run(q,1,1,.20)[:,1]],4))
