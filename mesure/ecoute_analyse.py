#!/usr/bin/env python3
"""Analyse des mesures dans la piece (ecoute2.py) : reponse de chaque enceinte aux deux
micros, sans et avec les corrections Qobuz actuelles, et effet de la piece
(= mesure / champ proche woofer+events). python3 ecoute_analyse.py <session> [--png f]"""
import sys, json, yaml
import numpy as np
import event, event_analyse as ea, bande_passante as bp
FS = 44100
CHAMP = {"G": ("2026-12-05c", 0), "D": ("2026-12-05d", 1)}
def spectre(ir, fs_out):
    n = 1 << 18; X = np.abs(np.fft.rfft(ir, n)) ** 2; f = np.fft.rfftfreq(n, 1 / FS)
    return np.array([10 * np.log10(np.mean(X[(f > v * 2 ** (-1 / 48)) & (f < v * 2 ** (1 / 48))])) for v in fs_out])
def main(session, png=None):
    cfg = yaml.safe_load(open(bp.CFG))
    fs = 20 * 2 ** (np.arange(0, 24 * np.log2(300 / 20) + 1) / 24)
    res = {}
    for cote in "GD":
        z = np.load(f"resultats/ecoute/{session}/{cote}.npz")
        ses, ch = CHAMP[cote]
        corr = 20 * np.log10(np.abs(bp.chaine(cfg, ch, fs)))
        _, nf = bp.courbe(ses, cote, ch, None)
        nfi = np.interp(fs, ea.FGRID, nf["brut"])
        for m in ("ir1", "ir2"):
            y = spectre(z[m], fs); ref = np.mean(y[(fs >= 60) & (fs <= 150)]); y = y - ref
            res[(cote, m)] = dict(brut=y, corrige=y + corr - np.mean(corr[(fs >= 60) & (fs <= 150)]), piece=y - nfi)
    return fs, res
def graphique(session, png):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fs, res = main(session)
    fig, axs = plt.subplots(2, 1, figsize=(9, 7.5), dpi=130, sharex=True)
    noms = {"ir1": "micro 1 Behringer (côté gauche)", "ir2": "micro 2 Dayton (côté droit)"}
    for ax, c, col in ((axs[0], "G", "#2e8b3a"), (axs[1], "D", "#c8502a")):
        for m, ls in (("ir1", "-"), ("ir2", "--")):
            ax.semilogx(fs, res[(c, m)]["corrige"], color=col, ls=ls, lw=2, label=noms[m] + ", avec corrections")
            ax.semilogx(fs, res[(c, m)]["brut"], color="#888", ls=ls, lw=1, label=noms[m] + ", sans correction")
        ax.axhline(0, color="#999", lw=.6); ax.set_ylim(-25, 18); ax.grid(alpha=.25, which="both"); ax.set_ylabel("dB (0 = 60-150 Hz)")
        ax.set_title(("Enceinte gauche" if c == "G" else "Enceinte droite") + " dans la pièce (pied au milieu, avant le porche)", fontsize=10)
        ax.legend(fontsize=7, loc="lower right", ncol=2)
    axs[1].set_xlim(20, 300); t = [20, 25, 30, 40, 50, 60, 80, 100, 150, 200, 300]
    axs[1].set_xticks(t); axs[1].set_xticklabels(t); axs[1].set_xlabel("Hz")
    fig.suptitle(f"Mesure comparative dans la pièce ({session}), corrections Qobuz actuelles", fontsize=11)
    fig.tight_layout(); fig.savefig(png)

if __name__ == "__main__":
    a = sys.argv[1:]; fs, res = main(a[0])
    if "--png" in a: graphique(a[0], a[a.index("--png") + 1])
    for k, r in res.items():
        print(k, "brut", [round(float(r["brut"][np.argmin(abs(fs - f))]), 1) for f in (25, 30, 35, 40, 45, 50, 60, 80, 100, 125, 160, 200)])
    for k, r in res.items():
        print(k, "corr", [round(float(r["corrige"][np.argmin(abs(fs - f))]), 1) for f in (25, 30, 35, 40, 45, 50, 60, 80, 100, 125, 160, 200)])
    for c in "GD":
        d = res[(c, "ir1")]["brut"] - res[(c, "ir2")]["brut"]; print(c, "ecart micros 20-300 Hz rms", round(float(np.sqrt(np.mean(d ** 2))), 1))
