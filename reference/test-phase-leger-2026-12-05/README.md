# Test léger : correction de phase du grave à 35 % (05/12/2026)

Même méthode que `test-phase-2026-12-05`, mais 35 % au lieu de 70 %. À l'écoute, Rulio12 a préféré l'attaque de la référence à la version 70 %.

- Qobuz seulement, référence `reglage-2026-12-05` inchangée.
- Retard de groupe 20-40 Hz : environ 30-43 ms avant, 18-26 ms après.
- Pré-écho ≈ 0,05 % de l'énergie, amplitude du FIR à ±0,25 dB près, latence ajoutée 186 ms.
- A/B : `~/camilladsp/choisir-phase.sh test|fort|reference` (test = 35 %, fort = 70 %).
