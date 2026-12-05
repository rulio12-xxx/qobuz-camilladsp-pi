import sys, yaml, numpy as np
sys.path.insert(0,'/home/rulio12/audiohub/mesure')
from bande_passante import courbe
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
d=np.load('spec.npz'); f,P=d['f'],d['Pd']
# lissage 1/6 octave
def liss(f,y,o=6):
    out=np.empty_like(y)
    for i,fc in enumerate(f):
        m=(f>=fc*2**(-1/(2*o)))&(f<=fc*2**(1/(2*o))); out[i]=10*np.log10(np.mean(10**(y[m]/10))) if m.any() else y[i]
    return out
k=(f>=10)&(f<=300); f=f[k]; P=liss(f,P[k])
# evolution temporelle : energie 20-28 Hz vs 50-100 Hz
fs,ts,S=d['fs'],d['ts'],d['Sd']
lo=10*np.log10(np.mean(10**(S[(fs>=20)&(fs<=28)]/10),0)); mid=10*np.log10(np.mean(10**(S[(fs>=50)&(fs<=100)]/10),0))
for t,l,mm in zip(ts[::20],lo[::20],mid[::20]): print(f"13:{int(t)//60*0:02d} t+{t:5.0f}s  20-28 Hz {l-mm:+6.1f} dB vs 50-100")
res={}
for v,lab in (("reference","Référence"),("test-petoin","À la Petoin")):
    cfg=yaml.safe_load(open(f"/home/rulio12/camilladsp/configs/camilladsp-qobuz-{v}.yml"))
    for nom,ses,c,ch in (("G","2026-12-05c","G",0),("D","2026-12-05d","D",1)):
        F,cc=courbe(ses,c,ch,cfg); res[(lab,nom)]=np.interp(f,F,cc["corrige"])
fig,ax=plt.subplots(figsize=(9,5),dpi=130)
ax.semilogx(f,P,color="0.15",lw=2.4,label="Contenu du morceau (13:00 → fin), sans traitement")
col={("Référence","G"):"#2e8b3a",("Référence","D"):"#c8502a",("À la Petoin","G"):"#2e8b3a",("À la Petoin","D"):"#c8502a"}
for (lab,nom),r in res.items():
    ax.semilogx(f,P+r,color=col[(lab,nom)],lw=1.6,ls="-" if lab=="Référence" else ":",label=f"Reproduit, {lab}, {'gauche' if nom=='G' else 'droite'}")
ax.set_xticks([12,15,20,25,30,40,50,60,80,100,150,200,300]); ax.set_xticklabels([12,15,20,25,30,40,50,60,80,100,150,200,300])
ax.set_xlim(12,300); ax.set_ylim(-40,15); ax.grid(alpha=.3,which="both")
ax.set_xlabel("Hz"); ax.set_ylabel("dB (0 = moyenne 60-200 Hz du morceau)")
ax.set_title("We Lost The Sea – March To Scutari, de 13:00 à la fin : grave du morceau et ce qu'en rendent les enceintes")
ax.title.set_fontsize(9.5); ax.legend(fontsize=7.5,loc="lower right"); fig.tight_layout(); fig.savefig("scutari_grave.png")
for fc in (20,22,25,28,31,35,40):
    i=np.argmin(abs(f-fc)); print(fc, f"morceau {P[i]:+.1f}", " ".join(f"{a[0][:3]}{a[1]} {P[i]+r[i]:+.1f}" for a,r in res.items()))
