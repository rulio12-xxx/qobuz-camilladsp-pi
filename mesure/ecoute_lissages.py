#!/usr/bin/env python3
"""Reponses dans la piece (moyenne en puissance des 2 micros x positions), gauche et droite,
sans et avec les corrections installees, a plusieurs lissages.
    python3 ecoute_lissages.py --png f.png session [session ...]"""
import sys, yaml
import numpy as np
import bande_passante as bp
FS = 44100
a = sys.argv[1:]; png = a[a.index("--png") + 1]; sessions = [x for x in a if x.startswith("20")]
cfg = yaml.safe_load(open(bp.CFG))
fs = 20 * 2 ** (np.arange(0, 96 * np.log2(20000 / 20) + 1) / 96)
n = 1 << 18; f = np.fft.rfftfreq(n, 1 / FS)
P = {}
for c, ch in (("G", 0), ("D", 1)):
    acc = 0
    for s in sessions:
        z = np.load(f"resultats/ecoute/{s}/{c}.npz")
        for m in ("ir1", "ir2"):
            acc = acc + np.abs(np.fft.rfft(z[m], n)) ** 2
    P[c] = (acc / (2 * len(sessions)), np.abs(bp.chaine(cfg, ch, f)) ** 2)
def lisse(p, frac):
    out = np.empty(len(fs))
    for i, v in enumerate(fs):
        b = (f > v * 2 ** (-frac / 2)) & (f < v * 2 ** (frac / 2))
        out[i] = np.mean(p[b]) if b.any() else np.interp(v, f, p)
    return 10 * np.log10(out)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, axs = plt.subplots(4, 1, figsize=(10, 13), dpi=120, sharex=True)
for ax, (frac, lab) in zip(axs, ((1 / 48, "presque sans lissage (1/48 oct)"), (1 / 12, "lissage 1/12 octave"),
                                 (1 / 6, "lissage 1/6 octave"), (1 / 3, "lissage 1/3 octave"))):
    ref = None
    for c, col, nom in (("G", "#2e8b3a", "Gauche"), ("D", "#c8502a", "Droite")):
        p, h = P[c]
        yb = lisse(p, frac); yc = lisse(p * h, frac)
        if ref is None: ref = np.mean(lisse(p, 1 / 3)[(fs >= 200) & (fs <= 2000)])
        ax.semilogx(fs, yb - ref, color=col, lw=.9, alpha=.55, ls="--", label=f"{nom} sans correction")
        ax.semilogx(fs, yc - ref, color=col, lw=1.6, label=f"{nom} avec corrections installées")
    ax.axhline(0, color="#999", lw=.6); ax.set_ylim(-30, 25); ax.grid(alpha=.25, which="both")
    ax.set_title(lab, fontsize=10); ax.set_ylabel("dB")
    ax.legend(fontsize=7, loc="lower left", ncol=2)
t = [20, 30, 40, 50, 60, 80, 100, 150, 200, 300, 500, 1000, 2000, 5000, 10000, 20000]
axs[-1].set_xlim(20, 20000); axs[-1].set_xticks(t); axs[-1].set_xticklabels([str(x) if x < 1000 else f"{x // 1000}k" for x in t])
axs[-1].set_xlabel("Hz")
fig.suptitle("Dans la pièce : moyenne des 2 micros, devant et derrière le porche (0 dB = moyenne 200-2000 Hz)", fontsize=11)
fig.tight_layout(); fig.savefig(png)
