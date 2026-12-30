import json
H=lambda t:{'h':t}
G=lambda g,l='':{'g':g,'l':l}
N=lambda *x:{'n':[list(y) for y in x]}
T=lambda *x:{'tab':[list(y) for y in x]}
C=lambda *x:{'c':[str(y) for y in x]}
L=[
('Qu’est-ce que le chant grégorien ?',"C’est le chant propre de l’Église romaine",[
"Le chant grégorien est une prière chantée. Il est né des textes de la messe et de l’office, presque tous tirés de la Bible, et il n’a pas d’autre but que de les porter jusqu’à Dieu.",
"On le chante à l’unisson, tous sur la même mélodie, sans accompagnement obligé, en latin, avec un rythme libre qui suit la parole. Il n’y a ni mesure, ni battue, ni effet.",
"La tradition lui a donné le nom du pape saint Grégoire le Grand, mort en 604, qui organisa la liturgie romaine. Les mélodies que nous chantons ont surtout pris forme aux huitième et neuvième siècles, entre Rome et le pays des Francs, et les premiers manuscrits notés datent des environs de l’an 900.",
"Abîmé au fil des siècles, il a été restauré au dix-neuvième par les moines de Solesmes, à partir de ces vieux manuscrits. Saint Pie X l’a remis à l’honneur en 1903, et le concile Vatican II lui reconnaît la première place dans la liturgie romaine.",
H("Dans cette section"),
"Quatorze petites leçons, à lire dans l’ordre, avec des exemples à écouter : touche une portée pour l’entendre. Deux exercices pour s’entraîner à lire. Et chaque jour, un chant à travailler, choisi selon la messe et le temps liturgique.",
C(1860,2435)]),
('La portée et les clés',"Quatre lignes et un repère",[
"La portée grégorienne a quatre lignes. Les notes se placent sur les lignes et dans les espaces, du grave en bas à l’aigu en haut.",
"Au début, une clé montre où se trouve une note. Il y en a deux. La clé de do, en forme de C, entoure la ligne du do.",
G("(c4) do(c) ré(d) mi(e) fa(f) sol(g) la(h) si(i) do(j) (::)","Clé de do sur la quatrième ligne"),
"Elle peut être placée sur une autre ligne, pour que la mélodie tienne dans la portée. Ici, le do est sur la troisième.",
G("(c3) fa(d) sol(e) la(f) si(g) do(h) ré(i) mi(j) fa(k) (::)","Clé de do sur la troisième ligne"),
"La clé de fa porte en plus une petite note devant le C. Elle entoure la ligne du fa.",
G("(f3) do(e) ré(f) mi(g) fa(h) sol(i) la(j) si(k) (::)","Clé de fa sur la troisième ligne"),
H("Le guidon"),
"À la fin de chaque ligne, une demi-note annonce la première note de la ligne suivante. On ne la chante pas : elle prépare l’œil et la voix.",
H("Une hauteur libre"),
"Le do n’est pas celui du piano. On prend la note de départ à la hauteur qui convient aux voix. Dans l’appli, les boutons « plus grave » et « plus aigu » servent à cela."]),
('Lire les notes',"Do, ré, mi, et deux endroits plus serrés",[
"Les sept notes se suivent toujours dans le même ordre : do, ré, mi, fa, sol, la, si, puis do. Entre deux notes voisines, il y a un ton, sauf à deux endroits où il n’y a qu’un demi-ton : entre mi et fa, et entre si et do.",
G("(c4) mi(e) fa(f) mi(e) (;) si(i) do(j) si(i) (::)","Les deux demi-tons : la voix bouge à peine"),
"C’est pour cela que la clé est toujours placée juste au-dessus d’un demi-ton : elle montre le do, ou le fa.",
H("Le si bémol"),
"Une seule note peut être abaissée d’un demi-ton : le si. Le bémol se place devant, et il vaut jusqu’à la fin du mot ou jusqu’à la barre suivante.",
G("(c4) la(h) si(i) la(h) (;) la(h) si(ixi) la(h) (::)","Le si naturel, puis le si bémol"),
H("D’où viennent ces noms ?"),
"Vers l’an 1030, le moine Gui d’Arezzo apprenait à ses jeunes chanteurs l’hymne de saint Jean-Baptiste. Chaque demi-vers y commence un degré plus haut que le précédent. Il prit la première syllabe de chacun : Ut queant laxis, Resonare fibris, Mira gestorum, Famuli tuorum, Solve polluti, Labii reatum. Ut est devenu do.",
C(2539)]),
('Une et deux notes',"Les premiers neumes",[
"Un neume est un signe qui réunit une ou plusieurs notes chantées sur une même syllabe. Les notes d’un neume se chantent liées, d’un seul souffle.",
N(["(c4)(g)(::)","Punctum","Une seule note, carrée. C’est le signe de base."],["(c4)(gv)(::)","Virga","Une seule note avec une queue. Elle se chante comme le punctum."],["(c4)(fh)(::)","Podatus, ou pes","Deux notes montantes. On chante d’abord celle du bas."],["(c4)(hf)(::)","Clivis","Deux notes descendantes. On chante d’abord celle du haut."],["(c4)(hh)(::)","Bipunctum","Deux fois la même note : la voix tient, avec un très léger appui sur la seconde."],["(c4)(gsgsgs)(::)","Tristropha","Trois notes légères à la même hauteur, comme un frémissement de la voix."]),
"Attention au podatus : les deux notes sont l’une au-dessus de l’autre, mais on ne les chante pas ensemble. La note du bas vient toujours en premier."]),
('Trois notes',"Cinq dessins à connaître par cœur",[
N(["(c4)(fgf)(::)","Torculus","Grave, aigu, grave : la voix monte puis redescend."],["(c4)(hfg)(::)","Porrectus","Aigu, grave, aigu. Le gros trait oblique représente deux notes : son début et sa fin."],["(c4)(fgh)(::)","Scandicus","Trois notes qui montent."],["(c4)(hvGF)(::)","Climacus","Trois notes qui descendent. Les losanges se chantent aussi légèrement que les autres : ils ne sont pas plus brefs."],["(c4)(e!f'g)(::)","Salicus","Il monte comme le scandicus, mais la deuxième note, marquée d’un petit trait, est un peu élargie : la voix s’y élance vers la troisième."]),
"Pour les retenir, chante-les sur la voyelle a, lentement, en reliant bien les notes."]),
('Quatre notes et plus',"Les mêmes, prolongés",[
"Les longs neumes sont faits des petits. Un nom suffit pour dire ce qui s’ajoute : flexus, quand la voix redescend ; resupinus, quand elle remonte ; subpunctis, quand des losanges descendants suivent.",
N(["(c4)(fgfh)(::)","Torculus resupinus","Un torculus, puis une note plus haute."],["(c4)(gfgf)(::)","Porrectus flexus","Un porrectus, puis une note plus basse."],["(c4)(fghg)(::)","Scandicus flexus","Trois notes qui montent, puis une plus basse."],["(c4)(hvGFg)(::)","Climacus resupinus","Trois notes qui descendent, puis une plus haute."],["(c4)(fhvGF)(::)","Pes subpunctis","Un podatus suivi de losanges qui descendent."]),
"Une longue vocalise sur une seule syllabe s’appelle un mélisme ou, à la fin de l’alléluia, le jubilus. Saint Augustin disait : celui qui jubile ne dit plus de mots, c’est le cri d’une âme débordante de joie.",
G("(c4) Al(fg)le(gh)lú(jvIHGhvGF)ia.(gf..) (::)","Un petit mélisme")]),
('Les notes spéciales',"Quilisma, liquescentes, pressus",[
N(["(c4)(fgwh)(::)","Quilisma","La note dentelée au milieu d’une montée. On allonge un peu la note qui la précède, et on passe légèrement sur elle."],["(c4)(fg~)(::)","Épiphonus","Un podatus dont la seconde note est toute petite. C’est une liquescence : la voix ferme la syllabe sur la consonne, comme dans « hosánna »."],["(c4)(gf~)(::)","Céphalicus","La même chose en descendant : une clivis dont la seconde note se fond dans la consonne."],["(c4)(gho)(::)","Oriscus","Une note ondulée, légère, qui conduit vers la suite."],["(c4)(hg/gf)(::)","Pressus","Deux notes à la même hauteur qui se touchent, à la rencontre de deux neumes. On chante une seule note, double et bien appuyée."]),
"Une liquescence se rencontre quand deux consonnes se suivent, ou devant un m, un g ou un j entre voyelles. Il ne faut pas chercher à la produire : il suffit de bien articuler."]),
('Les signes de rythme',"Le point, le trait et l’appui",[
"Ces petits signes ont été ajoutés par les moines de Solesmes, d’après les plus vieux manuscrits, pour aider les chœurs.",
N(["(c4)(g.)(::)","Le point","Il double la note. On le trouve surtout en fin de phrase."],["(c4)(g_)(::)","L’épisème horizontal","Un trait au-dessus de la note : on l’élargit un peu, avec souplesse, sans la doubler."],["(c4)(g')(::)","L’épisème vertical, ou ictus","Un petit trait vertical. Il ne change ni la durée ni la force : il montre où la voix se repose, au début de chaque groupe de deux ou trois notes."]),
G("(c4) Sal(g')ve(h) Re(g_)gí(f)na.(g.) (::)","Un ictus, un épisème, un point")]),
('Les barres et la respiration',"Où s’arrêter, où respirer",[
"Les barres verticales ne découpent pas des mesures. Elles séparent les phrases, comme la ponctuation d’un texte.",
N(["(c4)(g)(,)","Quart de barre","Petite division. On ne respire que si c’est nécessaire, en prenant le temps sur la note d’avant."],["(c4)(g)(;)","Demi-barre","Fin d’un membre de phrase. On respire vite, sans couper l’élan."],["(c4)(g)(:)","Grande barre","Fin d’une phrase. On ralentit légèrement et on respire."],["(c4)(g)(::)","Double barre","Fin d’un morceau ou d’une partie, ou changement de chœur."]),
"L’astérisque rouge marque l’endroit où le chœur prend la suite du chantre : quand on chante seul, on ne s’y arrête pas.",
"Règle simple : on ne respire jamais au milieu d’un mot."]),
('Le rythme',"Libre, mais pas désordonné",[
"Dans l’école de Solesmes, toutes les notes simples ont à peu près la même durée : c’est le temps premier. On ne le divise jamais. On peut seulement l’allonger, avec le point, l’épisème ou devant le quilisma.",
"Ces temps se groupent naturellement par deux ou par trois. L’oreille sent un petit élan, puis un repos. En enchaînant ces groupes, la mélodie avance comme une marche tranquille.",
G("(c4) Ky(g')ri(h)e(i') e(h)lé(g)i(h')son.(g.) (::)","Des groupes de deux et de trois"),
H("Quelques conseils"),
"Chante lié, sans marteler les notes. L’accent latin est léger et lancé vers le haut, jamais lourd. La phrase monte vers son sommet, puis s’apaise. La fin des phrases s’adoucit.",
"Ne chante pas trop vite, ni trop fort. Il faut pouvoir écouter les autres et comprendre ce que l’on dit."]),
('Les huit modes',"La couleur de chaque chant",[
"Chaque pièce appartient à un mode, indiqué par un chiffre. Deux notes le définissent : la finale, où la mélodie se repose, et la teneur, autour de laquelle elle tourne.",
T(["Mode","Finale","Teneur"],["1","ré","la"],["2","ré","fa"],["3","mi","si ou do"],["4","mi","la"],["5","fa","do"],["6","fa","la"],["7","sol","ré"],["8","sol","do"]),
"Les modes impairs, dits authentes, montent haut au-dessus de la finale. Les modes pairs, dits plagaux, restent autour d’elle et descendent plus bas.",
"Les anciens leur trouvaient chacun un caractère. Un vieil adage dit que le premier est grave, le deuxième triste, le troisième mystique, le quatrième harmonieux, le cinquième joyeux, le sixième dévot, le septième angélique et le huitième parfait. Ce n’est pas une loi, mais écoute ces chants, l’un après l’autre, et tu sentiras la différence.",
C(2064,2435,1860,2134,1843)]),
('Chanter un psaume',"Une formule simple pour tous les versets",[
"Aux offices, les psaumes se chantent sur huit tons, un par mode. La formule est toujours la même, et on y place tous les versets.",
"L’intonation monte vers la teneur : on ne la fait qu’au premier verset. La teneur est une note récitée, sur laquelle on dit presque tout. La médiante marque le milieu du verset, à l’astérisque, où l’on respire vraiment. La terminaison conclut et ramène à l’antienne.",
G("(c4) Di(g)xit(h) Dó(j)mi(j)nus(j) Dó(j)mi(j)no(j) <b>me</b>(k)o:(j.) *(:) Se(j)de(j) a(j) dex(i)tris(j) <b>me</b>(h)is.(g.) (::)","Psaume 109 sur le huitième ton"),
"« Le Seigneur a dit à mon Seigneur : Siège à ma droite. »",
"Une croix † dans un long verset indique la flexe : la voix baisse un peu et on reprend, avec un court souffle.",
"Le secret est de réciter la teneur au rythme de la parole, sans courir ni traîner, et de garder un vrai silence à la médiante. Deux groupes se répondent, verset après verset."]),
('Prononcer le latin',"À la romaine",[
"Le latin de l’Église se prononce comme en Italie. Toutes les lettres se disent, et chaque voyelle garde toujours le même son.",
T(["On écrit","On dit"],["u","ou : Dóminus se dit « dominousse »"],["e, æ, œ","é ou è, jamais muet : cæli se dit « tchéli »"],["c devant e, i, æ, œ","tch : cælum, « tchéloum »"],["g devant e, i","dj : regína, « rédjina »"],["sc devant e, i","ch : ascéndit, « achèndite »"],["gn","comme dans agneau : Agnus"],["ti suivi d’une voyelle","tsi : grátia, « gratsia »"],["ch","k : Chérubim, « kéroubime »"],["j","y : Jesus, « yésousse »"],["h","muet, sauf mihi et nihil, « miki », « nikil »"],["x","ks ; excélsis se dit « èkchèlsis »"],["r","légèrement roulé"],["an, en, in, on","jamais de son nasal : in se dit « inn »"]),
"L’accent écrit sur une voyelle montre la syllabe à lancer : Dóminus, allelúia, glória. Dans les mots de deux syllabes, il est toujours sur la première.",
"Avant de chanter, lis toujours le texte à voix haute."]),
('Travailler un chant',"Dix minutes par jour suffisent",[
H("1. Lire"),"Dis le texte latin à voix haute, lentement, avec les accents. Lis la traduction : on ne chante bien que ce que l’on comprend.",
H("2. Regarder"),"Repère la clé, les bémols, la note la plus haute et les barres. Combien y a-t-il de phrases ?",
H("3. Écouter"),"Lance le chant à vitesse lente, en suivant des yeux. Le nom de chaque note s’affiche en bas.",
H("4. Phrase par phrase"),"Active « Répéter la phrase ». Fredonne d’abord sur a, puis chante avec les mots. Touche une note pour repartir de là.",
H("5. Enchaîner"),"Reprends tout à vitesse normale, d’abord avec l’appli, puis sans elle.",
H("6. Prier"),"Chante-le une dernière fois en ne pensant plus aux notes. C’est pour cela qu’on les a apprises.",
"La voix de l’appli est un son d’orgue très simple : elle donne les notes et les durées, mais pas l’art du chant. Écoute aussi de vrais chœurs, comme celui des moines de Solesmes, et si tu peux, chante avec une schola.",
C(1860,2435,3020,2923)]),
]
D='/home/claude/depot/missel/data/'
import re
def typo(x):
    if isinstance(x,str): return re.sub(r' ([;:!?»])','\u00a0\\1',x.replace('« ','«\u00a0'))
    if isinstance(x,(list,tuple)): return [typo(y) for y in x]
    return {k:(v if k in('g','c') else [[g[0]]+typo(g[1:]) for g in v] if k=='n' else typo(v)) for k,v in x.items()}
json.dump([dict(t=typo(t),s=typo(s),b=typo(b)) for t,s,b in L],open(D+'chant-lecons.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(L))
c=json.load(open(D+'chants.json'))['c'];print([i for t,s,b in L for x in b if isinstance(x,dict) and 'c' in x for i in x['c'] if i not in c], {i:c[i][2] for i in ('2064','2435','1860','2134','1843')})
