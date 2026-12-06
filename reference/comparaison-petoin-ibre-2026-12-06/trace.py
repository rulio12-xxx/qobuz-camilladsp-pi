import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
d = np.load("curves.npz"); fs = d["fs"]; m = (fs >= 15) & (fs <= 20000)
fig, ax = plt.subplots(figsize=(11, 6.2), dpi=140)
ax.semilogx(fs[m], d["ref_G"][m], color="#257de0", lw=.8, alpha=.35)
ax.semilogx(fs[m], d["ref_D"][m], color="#257de0", lw=.8, alpha=.35, ls="--")
L = [("ref_GD", "#257de0", "-", 2.2, "Nous : réglage de référence 05/12 (mesuré dans la pièce, moyenne G+D)"),
     ("pet_GD", "#f47230", "-", 1.8, "Nous : variante « D.Petoin » du bouton (mesuré, moyenne G+D)"),
     ("pet", "#00a888", "--", 2.0, "D. Petoin : sa courbe cible 2025-26 (reconstruite de son site)"),
     ("ib", "#6b6b6b", ":", 2.2, "F. Ibre : estimation théorique de sa voie grave (aucune mesure publiée)")]
for k, c, ls, lw, lab in L:
    ax.semilogx(fs[m], d[k][m], color=c, ls=ls, lw=lw, label=lab)
ax.plot([], [], color="#257de0", lw=.8, alpha=.5, label="(fin : notre gauche trait plein, droite pointillé)")
t = [20, 30, 40, 50, 60, 80, 100, 150, 200, 300, 500, 1000, 2000, 5000, 10000, 20000]
ax.set_xticks(t); ax.set_xticklabels([str(x) if x < 1000 else f"{x//1000}k" for x in t]); ax.minorticks_off()
ax.set_xlim(15, 20000); ax.set_ylim(-30, 12); ax.axhline(0, color="#999", lw=.6); ax.grid(alpha=.25)
ax.set_xlabel("Fréquence (Hz)"); ax.set_ylabel("dB (0 dB = niveau autour de 1 kHz)")
ax.set_title("Notre réponse en fréquence comparée à Dominique Petoin et Francis Ibre", fontsize=12)
ax.legend(fontsize=8, loc="lower center", frameon=True)
fig.text(.01, .005, "Nos courbes : mesures du 05/12 (2 micros, devant et derrière le porche) + filtres CamillaDSP de chaque réglage, lissage 1/6 oct. "
         "Petoin : plat, passe-haut 34 Hz 12 dB/oct, -0,8 dB/oct au-dessus de 223 Hz.\n"
         "Ibre : 2 x 38 cm Davis dans 312 L (charge Onken) ; paramètres du HP non publiés, supposés (Fs 22 Hz, Qts 0,35, accord 30 Hz), sans effet de pièce ; au-dessus de 400 Hz inconnu, tracé plat.",
         fontsize=6.8, color="#555", va="bottom")
fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig("reponse_nous_petoin_ibre.png")
