# Réglage de référence du 05/12/2026 (tag reglage-2026-12-05)

Mesures dans la pièce : 2 micros sur pied (Behringer ECM8000 entrée 1, Dayton EMM-6 entrée 2), devant puis 40 cm derrière le porche (sessions resultats/ecoute/2026-12-05a et 2026-12-05b). Corrections calculées sur la moyenne des 4 points de mesure. Installées sur toutes les sources (Qobuz, Fichiers, Bluetooth, CD, Vinyle, démarrage, bases du bouton Lampes).

| Étape | Filtres | Retour arrière |
| --- | --- | --- |
| Bosse de pièce 40-55 Hz | G `piece_L_54` 54 Hz -8 dB Q5 ; D `piece_R_44` 44 Hz -6 dB Q2,5, `piece_R_55` 55 Hz -4 dB Q5 | restaurer-avant-bosse.sh |
| Délai | `delai_L` 0,97 ms sur la gauche (3 mesures G/D dans le même enregistrement, droite ~1 ms plus loin) | restaurer-avant-delai.sh |
| Équilibre du grave et creux | D `grave_R_100` lowshelf 100 Hz +3 dB, `poche_R_62` 62 Hz +3 dB Q3 ; G `poche_L_68` 68 Hz +3 dB Q3 ; `creux_L_78` retiré du pipeline | restaurer-avant-poche.sh |
| Pic gauche 80-95 Hz | `coupe_L_88` 88 Hz -5 dB Q2 | restaurer-avant-coupe88.sh |
| Extrême grave gauche | `infra_L_39` lowshelf 39 Hz +2,5 dB Q3 (+3,5 à +5 dB de 22 à 35 Hz, -2 dB vers 45 Hz) | restaurer-avant-infraG.sh |
| Balance | `balance_L_1dB` gauche +1 dB (demande de Rulio12 ; mesure : gauche 1,2 dB sous la droite entre 500 et 2000 Hz) | restaurer-avant-balanceG.sh |
| Niveau global | `preamp` +3 dB sur toutes les sources (Qobuz -26,5 ; Fichiers et CD -19,5 ; Bluetooth -15,5 ; Vinyle -16,5). Marge restante pour un 30 Hz plein niveau : de -0,8 dB (Bluetooth) à -11,8 dB (Qobuz) | restaurer-avant-preamp3.sh |
| Niveau global (2) | `preamp` encore +1 dB (Bluetooth +0,5 dB) : Qobuz -25,5 ; Fichiers et CD -18,5 ; Bluetooth -15,0 ; Vinyle -15,5. Marge pire cas (30 Hz plein niveau) : Bluetooth -0,3 dB, Vinyle -0,8 dB, CD/Fichiers -3,8 dB, Qobuz -10,8 dB | restaurer-avant-preamp4.sh |

Conservés : ext2 (bump 30 Hz +6, HP 18 Hz o4), grave_shelf (90 Hz +3,5), corrections du 04/12.

Matériel ce jour : évents gauche 75 mm + flare collé, évents droite 125 mm + flare collé.
Courbe finale : lissages_GD_final.png.
