# Évent bass-reflex, enceinte gauche : synthèse du 04/12/2026

Mesures faites depuis le Pi sans REW, avec deux micros en simultané. Entrée 1 : Behringer à 2 cm d'un évent. Entrée 2 : Dalton à 4 cm du 38 cm, près du cache-noyau.

Les micros ne sont pas calibrés : tous les niveaux sont relatifs. Source Fichiers, preamp -22,5 dB, DAC à 0 dB. Paliers de volume CamillaDSP de -40 à -2 dB, soit -62,5 à -24,5 dB effectifs.

Caisse : 0,36 × 0,33 × 0,77 m intérieur, environ 82 L net. Deux évents : col de 94 à 95 mm, 1 à 2 cm de partie droite, flares de 4 cm de rayon des deux côtés. Ils sont placés à 4 cm des côtés et à 6 cm du fond. Woofer 18 Sound 15ND930.

## 1. Accord
- Accord mesuré à 48,5 Hz : c'est le creux du woofer, mesuré avec un sweep long. Le pic de l'évent est à 53 Hz, et sa bande à -3 dB va de 46 à 80 Hz.
- La théorie, qui intègre le profil évasé, donne 66 Hz pour deux évents dans 83 L, et environ 47 Hz pour un seul.
  - L'écart vient en partie de la position des évents : deux embouchures presque jointives, et une paroi à 4 cm sur le côté et à 6 cm du fond. Ce voisinage ajoute de la masse d'air rayonnante et allonge l'évent.
  - Le rembourrage peut aussi baisser l'accord, de 8 % au plus. Le test « un évent bouché » permettra de trancher (voir la liste au retour).
- **Glissement de l'accord avec le niveau : aucun.** De -40 à -2 dB, le creux du woofer et le pic de l'évent restent au même endroit, à la résolution près des réponses fenêtrées (moins de 1 Hz). Pas de signe de compression du flux à l'accord.

## 2. Compression et souffle
- Woofer : ±0,1 dB de -40 à -2 dB. Aucune compression.
- Évent : stable à ±0,1 dB de -34 à -2 dB.
  - L'écart constant de -2,1 dB à 25 Hz par rapport au palier -40 vient du bruit de la pièce dans le palier de référence. Ce n'est pas une compression, puisqu'il ne grandit pas avec le niveau.
- Aucun signe de turbulence à ce niveau : pas de compression, pas de H3 qui monte à l'accord.
  - Repère : on considère qu'un évent souffle à partir d'environ 5 % de la vitesse du son, soit environ 17 m/s (Vanderkooy ; Roozen et al.).
  - La vitesse réelle demande la calibration du micro.
- Point de vigilance : l'embouchure intérieure n'est qu'à 6 cm du fond, alors qu'on conseille au moins un diamètre, soit environ 9,5 cm. Ce sera le premier endroit où le souffle et la compression apparaîtront à plus fort niveau.

## 3. Distorsion et origine
- **H2 à 142 Hz sur le woofer** : de 0,2 à 2,5 %, à +6 dB par palier de 6 dB, donc proportionnel au niveau. C'est la signature d'une asymétrie du moteur, par exemple le Bl(x) ou la suspension. L'évent n'y est pour rien.
- **H3** : moins de 0,7 % partout, avec un maximum vers 50-57 Hz.
  - Sur le woofer, ce pourcentage est gonflé parce que son fondamental est au fond du creux d'accord.
  - Sur l'évent, H3 reste à moins de 0,5 %. Il n'y a donc pas de non-linéarité de l'écoulement mesurable (Roozen et al., Salvatti et al. : la turbulence se voit d'abord en H3).
- **H2 de 1 à 2,3 % vers 20-25 Hz sur l'évent** : c'est une zone où le signal dépasse peu le bruit de la pièce, très fort vers 26 Hz. À confirmer.

## 4. Résonances qui apparaissent et disparaissent
- **Pic étroit à 212 Hz, vu par l'évent** (+11,5 dB au-dessus de la tendance, seulement 1 dB sous le pic d'accord). C'est la première onde stationnaire verticale de la caisse : c/(2 × 0,77 m) = 223 Hz, abaissée d'environ 5 % par les tasseaux et le rembourrage. Elle sort par l'évent à peu près au niveau du woofer à cette fréquence.
- Autres modes de caisse : 459 Hz (largeur 36 cm, 476 Hz calculés) et 527 Hz (profondeur 33 cm, 520 Hz calculés).
- Ces pics ont la même hauteur relative à tous les niveaux. Ils sont donc **linéaires**. S'ils apparaissent puis disparaissent, c'est parce qu'ils ne sonnent qu'avec les notes qui tombent dessus : vers 212 Hz, entre le sol dièse 3 (208 Hz) et le la 3 (220 Hz), et vers 460 et 527 Hz.
- La résonance propre du tube, très court, tombe vers 1,5 kHz. Elle correspond au pic mesuré à 1522 Hz et reste sans conséquence.
- Remède classique : un absorbant épais sur les faces haute et basse, ou une couche au milieu de la hauteur, pour le mode à 212 Hz. On peut aussi corriger par DSP, avec un filtre coupe-bande étroit vers 212 Hz. C'est moins propre, car le mode sort aussi par l'évent.

## 5. Phase
- Avec deux micros simultanés, on dispose de la vraie phase. Le retard de groupe de la somme vaut 11,9 ms à l'accord. C'est normal pour un accord à 48 Hz : moins d'un cycle, la note est de 10/10.
- La remontée sous 25 Hz (80 ms à 21 Hz) vient de la pente raide sous l'accord (19 dB/octave mesurés) et du bruit.
- Les « déphasages bizarres » entendus viennent probablement du mode à 212 Hz : un pic étroit de résonance tourne vite en phase et traîne dans le temps. Ils peuvent aussi venir de la pièce, que ces mesures en champ proche excluent.

## 6. Notes (provisoires, micros non calibrés)
Les points forts sont la compression, H2, H3, la bosse et le retard de groupe : tous 10/10 au niveau mesuré.

Deux notes sont fausses tant que les micros ne sont pas calibrés :
- l'extension (-3 dB à 105 Hz), car elle dépend du rapport des sensibilités des micros ;
- la résonance vs woofer, car au-dessus de 300 Hz le woofer en champ proche ne sert plus de référence.

## Complément de 13 h : jusqu'à 0 dB, gain du Scarlett baissé d'environ 9 dB (session 2026-12-04b, ca278b4)
- Aucun arrêt jusqu'à 0 dB de volume CamillaDSP, soit -22,5 dB effectifs. Pic des micros à -9,5 dBFS au plus fort.
- **Compression : aucune.** Le niveau suit le volume dB pour dB. Les écarts constants à 25 Hz (-0,2 dB sur l'évent, -1,65 dB sur le woofer) ne grandissent pas avec le niveau : c'est le palier de référence qui est trop près du bruit.
- **Accord stable** : creux du woofer et pic de l'évent (53,2 → 53,5 Hz) identiques de -28 à 0 dB.
- **Mode à 212 Hz** : de +1,4 à +1,1 dB par rapport au pic d'accord, quasi constant, donc linéaire.
- **H3** : 0,75 % au plus. **H2 du woofer à 142 Hz** : 3,2 % à 0 dB, proportionnel au niveau. C'est le moteur.
- Valeurs isolées et sans suite : H2 à 15,9 % à 25 Hz sur le woofer à -20 dB, H3 à 2,3 % sur l'évent à -40 dB. Elles retombent au palier suivant : c'est du bruit.
- Conclusion : au niveau d'écoute maximum que permet la config actuelle, l'évent ne souffle pas, ne comprime pas et ne glisse pas d'accord.

## Complément de 14 h : niveaux absolus (micros calibrés à 94 dB)
Calibration du 04/12 à 13 h 47 : entrée 1 (Behringer) 0 dBFS = 125,9 dB SPL, entrée 2 (Dayton EMM-6) 0 dBFS = 122,9 dB SPL. Pas de fichier de réponse du EMM-6 : on le suppose plat dans le grave, à ±1 dB.

Les mesures du matin sont ramenées aux mêmes unités grâce à l'écart de gain mesuré sur les mêmes paliers : -9,27 dB sur l'entrée 1, -10,07 dB sur l'entrée 2 (fichier calibration_derivee.json).

Au palier 0 dB, le plus fort permis par la config actuelle (-22,5 dB effectifs), en crête du sweep :

| | Valeur | Repère |
| --- | --- | --- |
| Évent, 2 cm de l'embouchure | 115 dB SPL à 53 Hz | env. 94 dB à 1 m pour les 2 évents |
| Vitesse de l'air au col | 1,4 m/s | souffle vers 10-17 m/s |
| Woofer, 4 cm | 113 dB SPL | env. 91 dB à 1 m |
| Excursion du woofer | 0,15 mm vers 28 Hz, moins de 0,6 mm partout | Xmax 7 mm |

- Au niveau maximum de la config actuelle, l'évent travaille à environ 1/10 de la vitesse où il commence à souffler. Il faudrait environ **17 à 22 dB de plus** pour l'atteindre. **Le souffle n'explique donc pas ce que tu entends à l'écoute.**
- Les notes « vitesse de l'air » et « niveau propre » au niveau cible (105 dB à la place d'écoute) demandent encore une mesure au sonomètre à la place d'écoute (event.py rose G --mesure).
- Le micro de l'évent capte aussi le woofer au-dessus d'environ 60 Hz : la somme calculée surestime le haut du grave. Sur la courbe, le -3 dB réel du système est vers 45 Hz et le -6 dB vers 39 Hz. Le « f3 89 Hz » du tableau est un artefact.

## Rembourrage (info du 04/12)
Toutes les mesures du matin et de 13 h ont été faites avec **toutes les mousses** en place. Vers 13 h 50, Rulio12 les a retirées, sauf une en bas. La série 2026-12-04c sert de comparaison avant/après (mode à 212 Hz, accord).

Résultat avant/après, niveaux calibrés et ramenés à 0 dB de volume, au micro de l'évent :

| | Toutes les mousses (matin) | Une seule mousse en bas (14 h) |
| --- | --- | --- |
| Pic d'accord de l'évent | 53,2 Hz, 115,6 dB | 53,0 Hz, 114,7 dB |
| Mode à 212 Hz, par rapport au pic d'accord | +1,3 dB (saillie 8,5 dB) | **+5,7 dB (saillie 13,2 dB)** |
| Mode à 459 Hz | -15,7 dB | -15,7 dB |
| Mode à 525 Hz | -15,5 dB | -15,5 dB |
| Résonance du tube vers 1,5 kHz | -18,5 dB | -21,8 dB |

- **Les mousses amortissaient le mode à 212 Hz d'environ 4,5 dB.** Sans elles, il dépasse le pic d'accord de près de 6 dB à la sortie de l'évent : ce mode est la résonance qu'on entend.
- L'accord ne bouge pas : le rembourrage n'est pas la cause de l'accord bas.
- **Essai d'une mousse à mi-hauteur (session 2026-12-04d, 14 h)** : le mode à 212 Hz tombe à **+0,3 dB** du pic d'accord, contre +5,7 dB sans elle et +1,3 dB avec toutes les mousses du matin. Sa saillie passe de 13,2 à 8,5 dB : c'est au moins aussi bien que le matin, avec une seule mousse bien placée. Le pic d'accord, à 54 Hz, est environ 3 dB plus bas au micro de l'évent. Ça peut venir d'un léger amortissement de l'évent ou d'un micro déplacé. Les mesures à -20 et -10 dB sont identiques.
- **Mousse du bas doublée (2026-12-04e)** : le mode à 212 Hz passe de +0,3 à 0,0 dB, donc pratiquement aucun effet. C'est logique : pour ce mode, l'air ne bouge pas contre la paroi du bas, et c'est à mi-hauteur qu'un absorbant travaille. L'accord ne bouge pas (48,3 Hz).
- Pour descendre encore, l'objectif restant à -10 dB : une couche plus épaisse ou plus dense à mi-hauteur (laine polyester ou laine de roche sur 5 à 10 cm, sur toute la section), en gardant la mousse du bas.
- Conseil initial : remettre les mousses, et en ajouter là où le mode vertical est le plus fort, c'est-à-dire sur les faces haute et basse (ventres de pression) ; ou mettre une couche de laine épaisse à mi-hauteur, là où la vitesse de l'air est maximale. Puis remesurer : le but est que le pic à 212 Hz descende sous le pic d'accord, à -10 dB ou moins.

## Test d'un évent bouché (2026-12-04f, 14 h 15)
- L'accord descend : le pic de l'évent ouvert passe de 53 à 41 Hz, et le creux du woofer vers 35 Hz.
- Somme woofer + évent à 1 m, rapportée au woofer seul à 150-200 Hz, mêmes micros et même calibration :

| Hz | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 évents ouverts | -18,4 | -13,2 | -9,6 | -4,2 | +1,0 | +0,3 | +3,8 | +4,4 |
| 1 évent bouché | -18,6 | -12,9 | -9,8 | -4,8 | -1,3 | -4,2 | -1,9 | -0,9 |

- **Boucher un évent ne fait rien gagner sous 35 Hz et fait perdre 2 à 6 dB entre 40 et 55 Hz.** On garde les deux évents.
- Au-dessus de 60 Hz, le micro de l'évent capte aussi le woofer, et la somme y est surestimée d'environ 3 dB. La comparaison reste valable sous 55 Hz, là où l'évent domine.
- **Deux évents bouchés (2026-12-04g, caisse close)** : -12,6 dB à 40 Hz, -12,4 à 50 Hz, -5,7 à 80 Hz, -3,6 à 100 Hz, toujours par rapport au woofer seul à 150-200 Hz. Le bass-reflex à deux évents donne **10 à 16 dB de plus entre 30 et 55 Hz**. Ce 15" pro, avec son Qts bas, est fait pour le bass-reflex : en clos, il faudrait plus de 12 dB de correction DSP.
- Pour plus d'extension, le plus efficace est une remontée douce à la DSP entre 25 et 40 Hz, avec un passe-haut vers 20 Hz pour protéger le woofer sous l'accord. La marge est énorme : 0,14 mm d'excursion à 20 Hz au volume 0 dB, pour un Xmax de 7 mm.


## Variante DSP d'extension (2026-12-04h, 14 h 30)
Variante camilladsp-fichiers-ext.yml : Lowshelf 40 Hz +4 dB (slope 6) puis passe-haut Butterworth 20 Hz d'ordre 4. Mesurée à -20 dB, puis l'original a été rechargé.

| Hz | 15 | 20 | 25 | 30 | 35 | 40 | 50 | 80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Écart variante − origine (dB) | -7,7 | -1,0 | +1,1 | +1,0 | +1,1 | +1,2 | +0,8 | +0,4 |

- Effet trop discret : environ +1 dB entre 25 et 40 Hz, car le plateau centré à 40 Hz n'atteint ses +4 dB que bien plus bas, là où le passe-haut coupe. Le passe-haut fait bien son travail sous 20 Hz.
- Excursion inchangée (0,13 mm à 20 Hz au volume 0 dB).
- Version plus franche proposée : plateau à 55 Hz, +6 dB, et passe-haut à 18 Hz d'ordre 4. On peut attendre environ +3 à +5 dB entre 25 et 40 Hz, à vérifier par la mesure.

## Un flare interne retiré sur un des deux évents (2026-12-04i, 14 h 35)
- L'accord est quasi identique (creux du woofer à 48,4 Hz contre 48,0 ; pic de l'évent à 53,3 contre 53,1 Hz). Le mode à 212 Hz ne change pas (-0,4 dB par rapport au pic d'accord).
- Somme : environ **1 dB de moins entre 25 et 45 Hz** sans le flare interne.
- À 0 dB de volume, la réponse est identique à -20 dB à ±0,3 dB : pas de compression à ce niveau, même sans flare.
- Conseil : remettre le flare interne. Il ne coûte rien, il donne un léger plus dans le grave, et il protège contre le souffle à fort niveau (Salvatti et al. 2002).

## Sans aucun flare interne (2026-12-04j, 14 h 40)

| Somme (dB, rapportée au woofer à 150-200 Hz) | 25 Hz | 30 | 35 | 40 | 45 | 50 |
| --- | --- | --- | --- | --- | --- | --- |
| 2 flares internes | -13,2 | -9,6 | -4,2 | +1,0 | +0,3 | +3,8 |
| 1 retiré | -14,0 | -10,7 | -5,2 | +0,2 | -0,4 | +3,6 |
| 0 flare interne | -14,8 | -11,7 | -6,1 | -0,6 | -1,0 | +3,3 |

- Sans les flares internes, l'évent est plus court : l'accord monte un peu (48,8 contre 48,3 Hz) et on perd **1,5 à 2 dB entre 25 et 45 Hz**. L'effet est progressif, un flare puis deux.
- Pas de compression à 0 dB, même sans flare. Le pic à 212 Hz ne change pas.
- **Conclusion : remettre les deux flares internes.**

## Évent imprimé en 3D sur l'évent sans micro (2026-12-04k, 14 h 45)
- Accord (creux du woofer) : 47,9 Hz, contre 48,8 Hz en 04j et 48,3 Hz en 04e. Il redescend un peu.
- Réponse du woofer et pic de l'évent mesuré : identiques à ±0,5 dB. Le mode à 212 Hz ne change pas. Pas de compression à 0 dB.
- Le micro n'étant pas sur l'évent imprimé, sa contribution propre n'est pas mesurée. Les cotes de l'évent imprimé sont introuvables (ni dans le dépôt, ni sur le Pi, ni sur le PC).

## Variante DSP ext2 (2026-12-04l, 14 h 50), évents d'origine avec flares
Filtres : Peaking 30 Hz +6 dB Q 1,5, puis passe-haut Butterworth 18 Hz d'ordre 4 (camilladsp-fichiers-ext2.yml et camilladsp-qobuz-ext2.yml).

| Hz | 15 | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 60 | 80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Écart mesuré ext2 − origine (dB) | -4,8 | +1,2 | +4,7 | +6,1 | +5,0 | +3,5 | +2,4 | +1,9 | +1,2 | +0,6 |

- Conforme au calcul à 0,3 dB près. Le -3 dB du grave descend d'environ 36 à 31 Hz, et le 80-150 Hz reste quasi inchangé.
- Excursion maximale entre 18 et 45 Hz au volume 0 dB : 0,26 mm, contre 0,18 mm sans correction (Xmax 7 mm).

## Enceinte droite (2026-12-04m, 15 h 05), sans correction
- Accord : 51,1 Hz (creux du woofer), contre 48,3 à gauche ; pic de l'évent à 55,2 Hz, contre 53,2. Les deux indices bougent ensemble : l'écart de 3 Hz est réel. Le creux du woofer ne dépend pas de la position du micro.
- Somme (dB, rapportée au woofer à 150-200 Hz) :

| Hz | 20 | 25 | 30 | 35 | 40 | 45 | 50 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Gauche | -18,4 | -13,2 | -9,6 | -4,2 | +1,0 | +0,3 | +3,8 |
| Droite | -18,6 | -14,2 | -10,0 | -5,0 | +0,4 | -0,9 | +0,5 |

- Sous 40 Hz, les deux enceintes sont à 1 dB près : **la même correction ext2 convient aux deux.** Entre 45 et 55 Hz, la droite a 1 à 3 dB de moins (accord plus haut, ou micro moins bien centré sur l'évent).
- Mode à 212 Hz : -2,7 dB par rapport au pic d'accord à droite, contre 0,0 à gauche.

## Réserve sur les tests d'évents bouchés
Les bouchons n'étaient sans doute pas étanches. Avec les deux évents bouchés, le woofer garde un creux de 18 dB vers 46 Hz, alors qu'une caisse vraiment close n'en aurait pas. Les chiffres « clos » de 04g sont donc pessimistes, et ceux de 04f ne correspondent pas exactement à un seul évent. La conclusion pratique tient toujours (garder les deux évents), mais il faudrait un bouchage étanche (carton et ruban adhésif, ou bouchon serré) pour des chiffres exacts.

## Reste à faire
1. Mesure au sonomètre du bruit rose à la place d'écoute (event.py rose G --mesure), pour les notes au niveau cible.
2. Épaissir l'absorbant à mi-hauteur (5 à 10 cm de laine), viser 212 Hz à -10 dB sous le pic d'accord.
3. Variante DSP plus franche, à mesurer puis à écouter ; si elle est retenue, la porter dans la config Qobuz.
4. Même série sur l'enceinte droite.

Fait : calibration des micros (13 h 47), paliers jusqu'à 0 dB (2026-12-04b), rembourrage (une mousse en bas, puis mi-hauteur), tests d'un et de deux évents bouchés.
