# Test « à la Petoin » (05/12/2026)

Variante de test sur Qobuz seulement. La référence `reglage-2026-12-05` est inchangée.

- Retirés : `ext2_bump` (+6 dB à 30 Hz), `ext2_hp` (passe-haut 18 Hz) et `infra_L_39` (renfort infra gauche).
- Ajouté : un passe-haut Butterworth d'ordre 4 par voie, environ 7 Hz sous l'accord de l'évent. Gauche 41 Hz (évent 75 mm, accord ≈ 48 Hz), droite 34 Hz (évent 125 mm, accord ≈ 41 Hz). Un seul passe-haut à 41 Hz aurait trop coupé la droite.
- Tout le reste est identique à la référence : coupes de bosses, poches, balance, délai, grave_shelf, préampli -25,5 dB (même niveau dans le médium pour un A/B honnête).
- Champ proche (`grave_reference_vs_petoin.png`, `mesure/petoin_compare.py`) : gauche -3 dB à 40 Hz (au lieu de 25 Hz) ; droite moins de -6 dB sous 50 Hz à cause du creux champ proche vers 45 Hz, que la pièce comble en partie.
- Marge de saturation : de 11,8 à 16,0 dB ; le préampli pourrait monter d'environ 4 dB si cette version est retenue.
- A/B : `~/camilladsp/choisir-test.sh test|phase|fort|reference` ; retour : `~/camilladsp/restaurer-avant-phase.sh`.
