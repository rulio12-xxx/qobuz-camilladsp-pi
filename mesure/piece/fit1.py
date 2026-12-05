import numpy as np, sys, json, os
CH=os.environ['CH']
from multiprocessing import Pool
S='/tmp/claude-1000/-home-rulio12/c81400e7-f77c-5631-afb2-82a90fe6622d/scratchpad'
c=343.0
t=np.load(S+'/cible.npz'); F=t['f']; sel=(F>=24)&(F<=200); F=F[sel]
TL=np.maximum(t['L'][sel],-15); TR=np.maximum(t['R'][sel],-15)
k=2*np.pi*F/c
# p: Lx,Ly,Lz, xsL,ysL, xsR,ysR, zs, xl,yl,zl, Q
LO=np.array([3,2.5,2.3, .15,.2, .15,.2, .3, 1.5,.5,.9, 4])
HI=np.array([9,7,3.2, 1.6,3.5, 1.6,7, 1.0, 9,7,1.25, 25])
def modes(Lx,Ly,Lz,fmax=320):
    nx=np.arange(0,int(2*fmax*Lx/c)+1); ny=np.arange(0,int(2*fmax*Ly/c)+1); nz=np.arange(0,int(2*fmax*Lz/c)+1)
    N=np.array(np.meshgrid(nx,ny,nz,indexing='ij')).reshape(3,-1)
    fn=c/2*np.sqrt((N[0]/Lx)**2+(N[1]/Ly)**2+(N[2]/Lz)**2)
    m=(fn<fmax)&(fn>0); return N[:,m], fn[m]
def resp(p,src,rcv,N,fn):
    Lx,Ly,Lz=p[:3]; Q=p[11]
    eps=np.prod(np.where(N==0,1,2),axis=0)
    ps=np.cos(np.pi*N[0]*src[0]/Lx)*np.cos(np.pi*N[1]*src[1]/Ly)*np.cos(np.pi*N[2]*src[2]/Lz)
    pr=np.cos(np.pi*N[0]*rcv[0]/Lx)*np.cos(np.pi*N[1]*rcv[1]/Ly)*np.cos(np.pi*N[2]*rcv[2]/Lz)
    kn=2*np.pi*fn/c
    H=(eps*ps*pr)[None,:]/(kn[None,:]**2-k[:,None]**2-1j*k[:,None]*kn[None,:]/Q)
    H=H.sum(1)+ 1/(-k**2-1j*k*0.5)   # mode 0 (pression)
    return 20*np.log10(np.abs(H)*k+1e-12)
def unpack(p):
    Lx,Ly,Lz,xsL,ysL,xsR,ysR,zs,xl,yl,zl,Q=p
    return (xsL,ysL,zs),(xsR,ysR,zs),(xl,yl,zl)
def cost(p):
    Lx,Ly,Lz=p[:3]
    sL,sR,l=unpack(p)
    s=sL if CH=='L' else sR
    if not (s[1]<Ly-0.15 and l[0]<Lx-0.3 and l[1]<Ly-0.2 and l[0]>s[0]+1): return 1e9
    dd=np.linalg.norm(np.subtract(l,s))
    pen=20*(dd-(2.6 if CH=='L' else 3.0))**2
    N,fn=modes(Lx,Ly,Lz)
    e=0
    for s,T in (((sL,TL),) if CH=='L' else ((sR,TR),)):
        y=resp(p,s,l,N,fn); y=y-np.mean(y[F>100]); y=np.maximum(y,-15)
        e+=np.mean((y-T)**2)
    return np.sqrt(e)+pen
def search(seed):
    r=np.random.default_rng(seed); best=None
    for i in range(15000):
        p=LO+(HI-LO)*r.random(12); cc=cost(p)
        if best is None or cc<best[0]: best=(cc,p)
    cc,p=best; step=(HI-LO)*0.1
    for it in range(8000):
        q=np.clip(p+step*r.normal(size=12)*(r.random(12)<0.3),LO,HI); cq=cost(q)
        if cq<cc: cc,p=cq,q
        if it%1500==1499: step*=0.6
    return cc,p.tolist()
if __name__=='__main__':
    with Pool(4) as pool: res=pool.map(search,range(int(sys.argv[1])))
    res.sort(key=lambda x:x[0]); json.dump(res,open(S+'/fit_'+CH+'.json','w'))
    for cc,p in res[:8]: print(round(cc,2),[round(v,2) for v in p])
