import numpy as np, sys
sys.path.insert(0,'/home/rulio12/audiohub/mesure'); sys.argv=sys.argv[:1]
import event, event_analyse as ea
S='/tmp/claude-1000/-home-rulio12/c81400e7-f77c-5631-afb2-82a90fe6622d/scratchpad'
FS=44100; K=(94+80)/330*2
raw=np.load(S+'/brut.npz')
fs=np.round(20*2**(np.arange(0,int(np.log2(250/20)*24)+1)/24),2)
out={'f':fs}
for ch,ses,c in (('L','2026-12-04e','G'),('R','2026-12-04m','D')):
    mes=event.charger_session(ses)
    W,_=ea.complexe(mes[ea.trouver(mes,'woofer',c)[0]]); E,_=ea.complexe(mes[ea.trouver(mes,'event',c)[0]])
    nf_db=ea.lisser(ea.db(W+K*E),24); nf=np.interp(fs,ea.FGRID,nf_db)
    x=raw[ch]; n=1<<18; X=np.fft.rfft(x,n); f=np.fft.rfftfreq(n,1/FS); m=np.abs(X)**2
    lp=np.array([10*np.log10(np.mean(m[(f>v*2**(-1/48))&(f<v*2**(1/48))])) for v in fs])
    room=lp-nf; room-=np.mean(room[(fs>100)&(fs<250)])
    out[ch]=room; out[ch+'_ecoute']=lp-np.mean(lp[(fs>100)&(fs<250)])
np.savez(S+'/cible.npz',**out)
for i in range(0,len(fs),4): print(fs[i], round(out['L'][i],1), round(out['R'][i],1))
