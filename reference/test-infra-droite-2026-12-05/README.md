# Test : infra de la droite alignée sur la gauche (05/12/2026)

Inspiré de « March To Scutari » (We Lost The Sea), qui tient une note de 30-32 Hz pendant 4 minutes : la gauche la rendait pleinement, la droite 9 dB plus bas.

- Qobuz seulement, référence `reglage-2026-12-05` (+ loudness) inchangée.
- Ajout : `infra_R_46`, Lowshelf 46 Hz +8 dB Q 1,0 sur la voie droite. Écart gauche-droite en champ proche ramené de 7-10 dB à 0-2,5 dB entre 25 et 50 Hz.
- Crête de sortie de la droite sur le morceau : -14,0 dBFS au lieu de -15,8 (volume à 0), marge numérique large.
- Excursion : la droite reçoit maintenant sous son accord (≈ 41 Hz) le même renfort que la gauche ; le passe-haut 18 Hz reste en place.
- A/B : `~/camilladsp/choisir-test.sh test|petoin|phase|fort|reference`.
