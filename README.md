# Missel et bréviaire

Appli web pour Android : messe et offices de 1962 en latin et en français, lecture quotidienne, prières et carnet personnel.

- Aucune inscription, aucun suivi. Le carnet reste sur le téléphone.
- Fonctionne sans réseau après la première ouverture.
- Textes du 27 décembre 2026 au 31 décembre 2028.

## Sources

- Textes de 1962 : [Divinum Officium](https://github.com/DivinumOfficium/divinum-officium), licence MIT.
- Lectures de la forme Paul VI : AELF. Elles ne sont pas copiées ici, l'appli les charge depuis leur site pour un usage personnel.
- Prières : la source est indiquée sous chaque prière.
- Lecture quotidienne : textes d'éditions anciennes libres de droits (saint Pie X, saint Augustin, saint Thomas, saint François de Sales, saint Louis-Marie de Montfort, dom Guéranger, encycliques...), pris sur Wikisource et, pour le catéchisme de saint Pie X, dans l'édition numérique de La Porte Latine. L'édition est indiquée sous chaque lecture. Rien n'est réécrit : seules des fautes de numérisation sont corrigées, et les titres des extraits sont donnés par l'appli.
- Polices : Alegreya et UnifrakturCook (OFL), DejaVu Sans. Voir `licences/`.

## Modifier l'appli

Lectures : `outils/lectures/` contient les textes de départ (`sources.tgz`) et le script ; `python3 lectures.py ecrire ../../data` recrée les fichiers `data/lecture*.json`.

Après chaque changement, lancer `python3 outils/version.py`, puis envoyer sur `main`. Les téléphones se mettent à jour à la deuxième ouverture.
