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

## À faire au retour
1. Calibrer les deux micros au calibrateur 94 dB : `event.py calib 2026-12-04 --niveau 94 --entree 1`, puis `--entree 2`. On obtiendra ainsi le SPL, la vitesse de l'air, le rapport évent/woofer et des notes justes.
2. ~~Baisser le gain du Scarlett et refaire les paliers~~ : fait à 13 h (2026-12-04b).
3. Test d'un évent bouché par un coussin serré. Si l'accord descend vers 35 Hz, les deux évents travaillent bien.
4. Dire où se trouve le rembourrage et en quelle quantité.
5. Même série sur l'enceinte droite.
6. Essai d'un absorbant haut et bas contre le mode à 212 Hz, puis remesure.
