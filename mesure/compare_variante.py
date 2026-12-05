"""Compare la reference et la variante test « a la Petoin » (sans renfort infra, passe-haut 41 Hz)
sur les mesures champ proche actuelles (G 05c, D 05d) : coupures -3/-6 dB, gain max de la chaine, graphique."""
import sys, yaml, numpy as np
from bande_passante import courbe, coupure, chaine
CFG = "/home/rulio12/camilladsp/configs/camilladsp-qobuz-%s.yml"
VAR = {"reference": "Référence 05/12", sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "test-petoin": sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "Test à la Petoin (HP 41 Hz, sans infra)"}
MES = [("Gauche", "2026-12-05c", "G", 0), ("Droite", "2026-12-05d", "D", 1)]
res = {}
for v in VAR:
    cfg = yaml.safe_load(open(CFG % v))
    pre = cfg["filters"]["preamp"]["parameters"]["gain"]
    for nom, ses, cote, ch in MES:
        F, c = courbe(ses, cote, ch, cfg); res[(v, nom)] = (F, c["corrige"])
        g = 20*np.log10(np.abs(chaine(cfg, ch, F[(F > 10) & (F < 20000)]))).max()
        print(f"{v:12} {nom:7} -3/-6 dB : {coupure(F, c['corrige'], 3)} / {coupure(F, c['corrige'], 6)} Hz  gain max chaine (sans preampli) {g:+.1f} dB, marge avec preampli {-(g+pre):.1f} dB")
if "--png" in sys.argv:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 5), dpi=130)
    col = {"Gauche": "#2e8b3a", "Droite": "#c8502a"}
    for (v, nom), (F, y) in res.items():
        m = (F >= 15) & (F <= 200)
        ax.semilogx(F[m], y[m], color=col[nom], lw=2 if v != "reference" else 1.3, ls="-" if v != "reference" else "--",
                    label=f"{nom}, {VAR[v]} : -3 dB {coupure(F, y, 3)} Hz, -6 dB {coupure(F, y, 6)} Hz")
    ax.set_xticks([15, 20, 25, 30, 40, 50, 60, 80, 100, 150, 200]); ax.set_xticklabels([15, 20, 25, 30, 40, 50, 60, 80, 100, 150, 200])
    ax.set_ylim(-24, 9); ax.grid(alpha=.3, which="both"); ax.axhline(-3, color="0.6", lw=.8); ax.axhline(-6, color="0.6", lw=.8)
    ax.set_xlabel("Hz"); ax.set_ylabel("dB (0 = moyenne 60-150 Hz)")
    ax.set_title("Grave de l enceinte + correction (champ proche) : référence / " + list(VAR.values())[1])
    ax.legend(fontsize=7.5, loc="lower right"); fig.tight_layout(); fig.savefig(sys.argv[sys.argv.index("--png") + 1])
