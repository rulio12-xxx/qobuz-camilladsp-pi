import numpy as np, sys, json
from multiprocessing import Pool
import importlib.util
spec=importlib.util.spec_from_file_location('M','fit.py'); M=importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
# geometrie imposee : enceintes a 3,0 m centre a centre, ecoute a 2,6 / 3,0 m
# -> ecoute 2,34 m devant la ligne des enceintes, 1,13 m du centre de la gauche
DX, DY = 2.343, 1.127
# p: Lx,Ly,Lz, xs (meme recul des 2), ysL, zs, zl, Q, dxR (ecart de recul droite-gauche)
LO=np.array([3.2,3.9,2.3, .45,.45, .3, .9, 4, -.05])
HI=np.array([9,4.1,3.2, .55,.55, 1.0, 1.25, 25, .05])
def full(q):
    Lx,Ly,Lz,xs,ysL,zs,zl,Q,dxR=q
    return np.array([Lx,Ly,Lz, xs,ysL, xs+dxR,ysL+3.0, zs, xs+DX,ysL+DY,zl, Q])
def cost(q):
    p=full(q)
    if p[6]>p[1]-0.15 or p[8]>p[0]-0.3 or p[5]<0.1: return 1e9
    N,fn=M.modes(*p[:3]); sL,sR,l=M.unpack(p); e=0
    for s,T in ((sL,M.TL),(sR,M.TR)):
        y=M.resp(p,s,l,N,fn); y=y-np.mean(y[M.F>100]); y=np.maximum(y,-15); e+=np.mean((y-T)**2)
    return np.sqrt(e/2)
def search(seed):
    r=np.random.default_rng(seed); best=None
    for i in range(6000):
        q=LO+(HI-LO)*r.random(9); c=cost(q)
        if best is None or c<best[0]: best=(c,q)
    c,q=best; step=(HI-LO)*0.1
    for it in range(6000):
        z=np.clip(q+step*r.normal(size=9)*(r.random(9)<0.4),LO,HI); cz=cost(z)
        if cz<c: c,q=cz,z
        if it%1200==1199: step*=0.6
    return c,full(q).tolist()
if __name__=='__main__':
    with Pool(4) as pool: res=pool.map(search,range(int(sys.argv[1])))
    res.sort(key=lambda x:x[0]); json.dump(res,open('fit4.json','w'))
    for c,p in res[:10]: print(round(c,2),[round(v,2) for v in p])
