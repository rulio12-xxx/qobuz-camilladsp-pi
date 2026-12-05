import sys, yaml, numpy as np
sys.path.insert(0, '/home/rulio12/audiohub/mesure')

def frames(x,N,H):
    w=np.hanning(N); idx=range(0,len(x)-N,H)
    return np.array([np.abs(np.fft.rfft(x[i:i+N]*w))**2 for i in idx]), np.array(list(idx))
def welch(x,fs,nperseg):
    F,_=frames(x,nperseg,nperseg//2); return np.fft.rfftfreq(nperseg,1/fs), F.mean(0)
def spectrogram(x,fs,nperseg,noverlap):
    F,i=frames(x,nperseg,nperseg-noverlap); return np.fft.rfftfreq(nperseg,1/fs), (i+nperseg/2)/fs, F.T
from bande_passante import courbe
FS=44100
x=np.fromfile('/home/rulio12/analyse-scutari/scutari.f32','<f4').reshape(-1,2)
m=x.mean(1); n=len(m)/FS
# debut du morceau (apres silence eventuel) : premier instant ou RMS > -60 dBFS
b=int(FS*0.5); rms=np.array([np.sqrt(np.mean(m[i:i+b]**2))+1e-12 for i in range(0,len(m)-b,b)])
on=np.where(20*np.log10(rms)>-60)[0]; t0=on[0]*0.5 if len(on) else 0
print(f"duree {n:.0f} s, son a partir de {t0:.1f} s, crete {20*np.log10(np.abs(x).max()):.1f} dBFS")
seg=m[int(t0*FS):]
f,P=welch(seg,FS,nperseg=1<<16); Pd=10*np.log10(P+1e-20)
ref=Pd[(f>=60)&(f<=200)].mean()
for fc in [12,15,18,20,22,25,28,31,35,40,45,50,60,80,100]:
    k=np.argmin(abs(f-fc)); print(f"{fc:4} Hz : {Pd[k]-ref:+6.1f} dB")
fs_,ts,S=spectrogram(seg,FS,nperseg=1<<15,noverlap=1<<14)
Sd=10*np.log10(S+1e-20)
np.savez('/home/rulio12/analyse-scutari/spec.npz',f=f,Pd=Pd-ref,fs=fs_,ts=ts+t0,Sd=Sd)
