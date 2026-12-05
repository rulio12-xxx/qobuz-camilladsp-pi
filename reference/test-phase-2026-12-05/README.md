# Test : correction de phase du grave (05/12/2026)

Version de TEST, distincte du réglage de référence (tag `reglage-2026-12-05`, inchangé).

- Source : Qobuz uniquement. Les autres sources restent sur la référence.
- Principe « à la rePhase » : un FIR par voie annule 70 % de la phase minimale de l'enceinte (champ proche woofer + évents, mesures 05c gauche / 05d droite) et des filtres de la config. On ne corrige que l'enceinte, pas la pièce ; transition douce vers aucune correction entre 200 et 500 Hz.
- 70 % plutôt que 100 % : reste doux sous 100 Hz, pré-écho limité (énergie avant le pic ≈ 0,2 %). Ondulation d'amplitude du FIR ≤ 0,1 dB.
- Retard de groupe 20-40 Hz : environ 30-43 ms avant, 10-15 ms après (voir `retard_groupe_avant_apres.png`).
- FIR : 16384 points à 44,1 kHz, latence ajoutée 8192 échantillons ≈ 186 ms (gênant pour la vidéo, pas pour la musique).
- Calcul : `FRACTION=0.7 mesure/phase_fir.py ~/camilladsp/configs/camilladsp-qobuz.yml <sortie> --png <png>`.
- A/B : `~/camilladsp/choisir-phase.sh test|reference` ; retour : `~/camilladsp/restaurer-avant-phase.sh`.
