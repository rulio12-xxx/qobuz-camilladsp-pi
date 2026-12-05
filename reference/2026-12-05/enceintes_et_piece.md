# Enceintes et pièce, état de référence du 05/12/2026

## Enceintes (3 voies passives, coupures 500 Hz et 8 kHz)
- Caisse : 36 × 33 × 77 cm intérieur (volume net ≈ 82 l).
- Woofer : 18 Sound 15ND930.
- Évents : 2 par enceinte, Ø 94 mm, à 6 cm du fond, flare extérieur r = 4 cm.
  - Gauche : longueur 75 mm, flare collé.
  - Droite : longueur 125 mm, flare collé (montage bricolé).
- Mesures champ proche (05/12) : creux du woofer 46,9 Hz à gauche et 49,5 Hz à droite ; coupure -3/-6 dB avec corrections 33/30 Hz à gauche et 35/31 Hz à droite.
- Mousses (dans chaque enceinte) :
  - à mi-hauteur : un pain de mousse entier, enroulé (contre le mode de caisse vertical à 212 Hz) ;
  - au fond : deux couches de mousse.
  - gauche seulement (ajout du 05/12, 16 h 39) : une demi-mousse devant l'entrée intérieure des évents (5 à 10 cm laissés libres devant l'évent, position à confirmer).

## Journal
- 05/12/2026, 16 h 39 : demi-mousse ajoutée dans l'enceinte gauche. Raison : la courbe finale montrait à gauche un excès de +6 à +7 dB par rapport à la droite vers 170-200 Hz. Le woofer est identique des deux côtés, mais le micro d'évent gauche voit 5 dB de plus à 200 Hz (+3,8 contre -1,3 dB) : c'est le mode de caisse vertical (≈ 200-210 Hz) qui sort par l'évent court de la gauche (75 mm), mieux que par celui de 125 mm à droite. Correction faite dans l'enceinte plutôt qu'au DSP (pas de coupe à 185 Hz). Effet non encore mesuré.

## Pièce
- Écart entre enceintes : 3,0 m centre à centre.
- Face avant des enceintes à 50 cm du mur arrière ; centre du HP à 50 cm des murs latéraux.
- Porche : 2,40 m de large × 2,32 m de haut. Écoute « un peu partout », mesures devant et 40 cm derrière le porche.
- Longueur apparente dans le grave : environ 5,9 à 6,5 m (modèle rectangulaire peu fiable à cause du porche).
- Bosse de pièce commune à toutes les places : 55 Hz à gauche, 42-55 Hz à droite. Creux : 67 Hz (gauche), 60-62 Hz (droite).

## Mesure
- Micros : Behringer ECM8000 (entrée 1), Dayton EMM-6 (entrée 2), omnidirectionnels, sans fichier de calibration, pointés vers le haut ; calibrés en niveau à 94 dB le 04/12.
- Scripts : mesure/event.py (champ proche), mesure/ecoute2.py (pièce, 2 micros), mesure/delais.py (délai G/D), mesure/ecoute_lissages.py (graphique multilissage).
