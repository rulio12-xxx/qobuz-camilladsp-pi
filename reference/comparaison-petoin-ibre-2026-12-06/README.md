# Comparaison de notre réponse avec D. Petoin et F. Ibre (06/12/2026)

Graphique : `reponse_nous_petoin_ibre.png` (0 dB = moyenne 700-1400 Hz, lissage 1/6 oct).

- Nos courbes : mesures dans la pièce du 05/12 (sessions ecoute 2026-12-05a et b, 2 micros) + filtres des configs Qobuz `reference/2026-12-05` et `reference/test-petoin-2026-12-05`.
- Petoin : sa cible publiée sur dome-acoustique.fr/php/cible.php (plat, passe-haut 34 Hz 12 dB/oct, -0,8 dB/oct au-dessus de 223 Hz), reconstruite à partir du texte.
- Ibre : aucune courbe mesurée publiée (cf. « La voie grave de Francis Ibre 15 ans plus tard », petoindominique.fr/pdf/grave_ibre_version5.pdf). Estimation : 2 x 38 cm Davis 40RCA15 dans 312 L, paramètres du HP supposés (Fs 22 Hz, Qts 0,35, Vas 2x250 L, accord 30 Hz), sans pièce ; au-dessus de 400 Hz, inconnu.

Reproduire : `python3 superpose.py && python3 trace.py` depuis ce dossier.
