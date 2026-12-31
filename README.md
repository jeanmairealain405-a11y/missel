# Missel et bréviaire

Appli web pour Android : messe et offices de 1962 en latin et en français, saint du jour, lecture quotidienne, chant grégorien, prières et carnet personnel.

- Aucune inscription, aucun suivi. Le carnet reste sur le téléphone.
- Fonctionne sans réseau après la première ouverture.
- Textes du 27 décembre 2026 au 31 décembre 2028.

## Sources

- Textes de 1962 : [Divinum Officium](https://github.com/DivinumOfficium/divinum-officium), licence MIT.
- Lectures de la forme Paul VI : AELF. Elles ne sont pas copiées ici, l'appli les charge depuis leur site pour un usage personnel.
- Prières : la source est indiquée sous chaque prière.
- Lecture quotidienne : textes d'éditions anciennes libres de droits (saint Pie X, saint Augustin, saint Thomas, saint François de Sales, saint Louis-Marie de Montfort, dom Guéranger, encycliques...), pris sur Wikisource et, pour le catéchisme de saint Pie X, dans l'édition numérique de La Porte Latine. L'édition est indiquée sous chaque lecture. Rien n'est réécrit : seules des fautes de numérisation sont corrigées, et les titres des extraits sont donnés par l'appli.
- Pères de l'Église (une lecture par semaine) : traductions anciennes libres de droits (1733 à 1911), prises dans la [Bibliothek der Kirchenväter](https://bkv.unifr.ch) de l'université de Fribourg et sur Wikisource ; quelques sermons viennent des leçons des matines de Divinum Officium. Seules des fautes de numérisation sont corrigées ; les renvois bibliques entre parenthèses et les notes sont retirés ; une coupure est signalée par […].
- Saint du jour : leçons du bréviaire et martyrologe en français de Divinum Officium ; calendrier actuel calculé avec [romcal](https://github.com/romcal/romcal) (MIT). Les vies absentes du bréviaire sont des résumés rédigés par une IA, signalés comme tels dans l'appli.
- Images : Jacques Callot, *Les images de tous les saints*, 1636 (Rijksmuseum, CC0) ; Julius Schnorr von Carolsfeld, *Die Bibel in Bildern*, 1860, Max Schmalzl et *Très Riches Heures du duc de Berry* (domaine public) ; portraits de Wikimedia Commons, passés en gris et réduits, avec auteur et licence sous chaque image (`data/images.json`). Les images sous licence CC BY-SA gardent cette licence.
- Chant grégorien : partitions de [GregoBase](https://gregobase.selapa.net) (CC0) et de [jgabc](https://github.com/bbloomf/jgabc) (domaine public), dessinées par [exsurge](https://github.com/frmatthew/exsurge) (MIT). Chaque introït et chaque communion a été rapproché des paroles de la messe de 1962. Leçons rédigées par une IA, signalées dans l'appli.
- Polices : Alegreya et UnifrakturCook (OFL), DejaVu Sans. Voir `licences/`.

## Modifier l'appli

Lectures : `outils/lectures/` contient les textes de départ (`sources.tgz`) et le script ; `python3 lectures.py ecrire ../../data` recrée les fichiers `data/lecture*.json`. Les Pères de l'Église sont dans `peres.py` (choix des extraits, ordre des semaines, contrôles).

Saints et images : `outils/saints/` contient les scripts, les résumés (`resumes.py`, `resumes2.py`) et leurs données (`sources.tgz`).

Chant : `outils/chant/` contient le répertoire (`repertoire.py`), les leçons (`lecons.py`) et le calendrier des chants (`chants.py`), à relancer avec une copie de jgabc et de la base GregoBase.

Après chaque changement, lancer `python3 outils/version.py`, puis envoyer sur `main`. Les téléphones se mettent à jour à la deuxième ouverture.
