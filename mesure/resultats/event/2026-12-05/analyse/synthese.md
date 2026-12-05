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
