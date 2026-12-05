#!/usr/bin/env python3
"""Compare plusieurs positions de mesure (moyenne en puissance des deux micros), avec corrections.
    python3 ecoute_compare.py --png f.png session:libelle [session:libelle ...]"""
import sys
import numpy as np
import ecoute_analyse as E
a = sys.argv[1:]; png = a[a.index("--png") + 1]; ses = [x for x in a if ":" in x]
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, axs = plt.subplots(2, 1, figsize=(9, 7.5), dpi=130, sharex=True)
styles = ["-", "--", ":", "-."]
for i, sl in enumerate(ses):
    s, lab = sl.split(":", 1); fs, res = E.main(s)
    for ax, c, col in ((axs[0], "G", "#2e8b3a"), (axs[1], "D", "#c8502a")):
        y = 10 * np.log10((10 ** (res[(c, "ir1")]["corrige"] / 10) + 10 ** (res[(c, "ir2")]["corrige"] / 10)) / 2)
        ax.semilogx(fs, y, color=col, ls=styles[i], lw=2, label=lab)
for ax, t in ((axs[0], "Enceinte gauche"), (axs[1], "Enceinte droite")):
    ax.axhline(0, color="#999", lw=.6); ax.set_ylim(-25, 18); ax.grid(alpha=.25, which="both")
    ax.set_ylabel("dB (0 = 60-150 Hz)"); ax.set_title(t + " : moyenne des deux micros, corrections Qobuz actuelles", fontsize=10)
    ax.legend(fontsize=8, loc="lower right")
axs[1].set_xlim(20, 300); t = [20, 25, 30, 40, 50, 60, 80, 100, 150, 200, 300]
axs[1].set_xticks(t); axs[1].set_xticklabels(t); axs[1].set_xlabel("Hz")
fig.tight_layout(); fig.savefig(png)
