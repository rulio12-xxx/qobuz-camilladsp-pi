# Enceinte droite, nouveaux évents (2026-12-05, 9 h 57)

Changement : deux évents de 75 mm sans flare interne (avant : flares des deux côtés).
Mesure identique au 04/12 (04m) : config « fichiers sans traitement » (préampli -22,5 dB), volume -20 dB,
Behringer devant un évent (entrée 1), Dayton au woofer (entrée 2), calibration 94 dB du 04/12.
Bruit de fond plus élevé qu'hier (pic -38,6 dBFS contre -50,5), sans gêne : sweep à -28 dBFS.
Comparaison : `compare_event_d.py` (même méthode pour les trois mesures), détail dans `comparaison.json`.

| | Gauche 04/12 | Droite 04/12 | Droite 05/12 |
| --- | --- | --- | --- |
| Accord (creux du woofer) | 48,0 Hz | 51,1 Hz | **50,4 Hz** |
| Somme moyenne 25-80 Hz (dB / woofer 150-200 Hz) | -1,3 | -2,4 | -4,3 |
| Somme moyenne 25-45 Hz | -5,8 | -6,2 | -8,2 |
| Mode de caisse ~200 Hz vs pic d'accord (évent) | -0,2 dB | -2,7 dB | -2,5 dB |

- L'accord ne descend que de 0,7 Hz : il reste 2,4 Hz au-dessus de la gauche.
- Le woofer seul est identique à hier à 0,5 dB près. C'est le micro de l'évent qui lit environ 2 dB de moins,
  de façon uniforme de 30 à 100 Hz. Un écart aussi plat ressemble davantage à un placement de micro différent
  qu'à un vrai changement de débit de l'évent, mais on ne peut pas trancher avec une seule mesure.
- Le mode de caisse ne change pas (normal, il ne dépend pas des évents).

## Évents de 125 mm (2026-12-05b, 10 h 07)
Même mesure, refaite une fois (la première était bruitée : même résultat à 0,1 Hz près).

| | Gauche 04/12 | Droite 75 mm | Droite 125 mm |
| --- | --- | --- | --- |
| Creux du woofer vers 50 Hz | 48,0 Hz | 50,4 Hz | **49,8 Hz** (prévu 42,7) |
| Somme moyenne 30-60 Hz | -0,5 dB | -3,3 dB | -2,8 dB |
| Somme moyenne 25-45 Hz | -5,8 dB | -8,2 dB | -6,9 dB |
| Somme à 30 / 35 Hz | -9,8 / -4,2 | -12,3 / -6,8 | -11,0 / -5,1 |

- La prévision est fausse : le creux vers 50 Hz ne bouge que de 0,6 Hz pour 50 mm de plus.
  Ce creux ne suit donc presque pas la longueur des évents : il vient sans doute en bonne partie d'autre chose
  (caisse ou interaction avec la pièce), et le modèle calé dessus ne vaut pas pour de grands changements.
- Le woofer a un second creux plus bas, vers 36-38 Hz avec 75 mm, qui descend vers 34-36 Hz avec 125 mm
  et devient plus profond : c'est plutôt là que l'allongement agit.
- Gain avec 125 mm : +1,3 dB entre 25 et 45 Hz, +0,5 dB entre 30 et 60 Hz. La droite reste environ 2 dB
  sous la gauche entre 30 et 60 Hz (en partie à cause du placement du micro de l'évent).
- Pour trancher sur l'accord réel, il faudrait une mesure d'impédance du haut-parleur.
