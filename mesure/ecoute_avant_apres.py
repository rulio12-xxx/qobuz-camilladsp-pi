#!/usr/bin/env python3
"""Avant / apres un changement de config, dans la piece (moyenne 4 micros), lissage 1/6 oct.
    python3 ecoute_avant_apres.py avant.yml apres.yml --png f.png session [session ...]"""
import sys, yaml
import numpy as np
import bande_passante as bp
FS = 44100
a = sys.argv[1:]; png = a[a.index("--png") + 1]; cfgs = [yaml.safe_load(open(x)) for x in a[:2]]
sessions = [x for x in a if x.startswith("20")]
n = 1 << 18; f = np.fft.rfftfreq(n, 1 / FS); fs = 20 * 2 ** (np.arange(0, 48 * np.log2(500 / 20) + 1) / 48)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(10, 5.5), dpi=130)
ref = None
for c, ch, col, nom in (("G", 0, "#2e8b3a", "Gauche"), ("D", 1, "#c8502a", "Droite")):
    p = 0
    for s in sessions:
        z = np.load(f"resultats/ecoute/{s}/{c}.npz")
        for m in ("ir1", "ir2"): p = p + np.abs(np.fft.rfft(z[m], n)) ** 2
    if ref is None: ref = 10 * np.log10(np.mean(p[(f > 200) & (f < 2000)]))
    for cfg, ls, lw, lab in ((cfgs[0], "--", 1.1, "avant"), (cfgs[1], "-", 2, "après")):
        q = p * np.abs(bp.chaine(cfg, ch, f)) ** 2
        y = np.array([10 * np.log10(np.mean(q[(f > v * 2 ** (-1 / 12)) & (f < v * 2 ** (1 / 12))])) for v in fs]) - ref
        ax.semilogx(fs, y, color=col, ls=ls, lw=lw, label=f"{nom} {lab}")
ax.axhline(0, color="#999", lw=.6); ax.set_ylim(-20, 18); ax.grid(alpha=.25, which="both"); ax.set_ylabel("dB (0 = moyenne 200-2000 Hz)")
t = [20, 30, 40, 50, 60, 70, 80, 100, 150, 200, 300, 500]; ax.set_xlim(20, 500); ax.set_xticks(t); ax.set_xticklabels(t); ax.set_xlabel("Hz")
ax.set_title("Dans la pièce, lissage 1/6 octave : avant / après", fontsize=11); ax.legend(fontsize=8, ncol=2)
fig.tight_layout(); fig.savefig(png)
