import sys, math, yaml, numpy as np
import os; R = os.path.dirname(os.path.abspath(__file__)) + "/../../"; sys.path.insert(0, R + "mesure")
import bande_passante as bp
FS = 44100
cfgs = {"ref": yaml.safe_load(open(R+"reference/2026-12-05/configs/camilladsp-qobuz.yml")),
        "pet": yaml.safe_load(open(R+"reference/test-petoin-2026-12-05/configs/camilladsp-qobuz-test-petoin.yml"))}
n = 1 << 18; f = np.fft.rfftfreq(n, 1/FS)
fs = 20 * 2 ** (np.arange(0, 96*np.log2(20000/15)+1)/96) * 0.75
P = {}
for c in ("G","D"):
    acc = 0
    for s in ("2026-12-05a","2026-12-05b"):
        z = np.load(R+f"mesure/resultats/ecoute/{s}/{c}.npz")
        for m in ("ir1","ir2"): acc = acc + np.abs(np.fft.rfft(z[m], n))**2
    P[c] = acc/4
def lisse(p, frac):
    out = np.empty(len(fs))
    for i,v in enumerate(fs):
        b = (f > v*2**(-frac/2)) & (f < v*2**(frac/2))
        out[i] = np.mean(p[b]) if b.any() else np.interp(v, f, p)
    return 10*np.log10(out)
def norm(y): return y - np.mean(y[(fs>=700)&(fs<=1400)])
curves = {}
for k,cfg in cfgs.items():
    for c,ch in (("G",0),("D",1)):
        curves[(k,c)] = lisse(P[c]*np.abs(bp.chaine(cfg,ch,f))**2, 1/6)
    curves[(k,"GD")] = 10*np.log10((10**(curves[(k,"G")]/10)+10**(curves[(k,"D")]/10))/2)
for k in list(curves): curves[k] = norm(curves[k])
# Petoin 2025-26 target: flat, HP 34 Hz 12 dB/oct (Butterworth), -0.8 dB/oct above 223 Hz
s = 1j*fs/34
pet = 20*np.log10(np.abs(s**2/(s**2+math.sqrt(2)*s+1))) - 0.8*np.clip(np.log2(fs/223),0,None)
pet = norm(pet)
# Ibre: estimated model, 2x38 cm in 312 L bass reflex, assumed driver Fs 22 Hz Qts .35 Vas 2x250 L, Fb 30 Hz, QL 7
Fs_, Q, QL, Vas, Vb, Fb = 22, .35, 7, 500, 312, 30
h = Fb/Fs_; al = Vas/Vb; T0 = 1/(2*math.pi*math.sqrt(Fs_*Fb)); S = 2j*math.pi*fs*T0
a1=(QL+h*Q)/(math.sqrt(h)*QL*Q); a2=(h+(al+1+h*h)*Q*QL)/(h*QL*Q); a3=(h*Q+QL)/(math.sqrt(h)*QL*Q)
G = S**4/(S**4+a1*S**3+a2*S**2+a3*S+1)
ib = norm(20*np.log10(np.abs(G)))
np.savez("curves.npz", fs=fs, pet=pet, ib=ib, **{f"{a}_{b}":v for (a,b),v in curves.items()})
for fr in (20,25,30,40,50,60,80,100,150,200,500,1000,2000,5000,10000,16000):
    i = np.argmin(abs(fs-fr))
    print(fr, *(f"{curves[(k,c)][i]:+.1f}" for k in ("ref","pet") for c in ("G","D","GD")), f"pet {pet[i]:+.1f} ib {ib[i]:+.1f}")
