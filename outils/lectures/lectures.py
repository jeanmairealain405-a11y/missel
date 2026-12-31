import json,re
from decoupe import *
from ortho import inconnus
B=json.load(open('brut.json'));PR={x['t']:x['p'] for x in json.load(open('pros.json'))};TI=json.load(open('titres.json'));VJ=json.load(open('vj.json'));QA=json.load(open('cate_qa.json'))
OEUVRES={
 'cat':dict(a='Saint Pie X',o='Grand catéchisme',e='Texte de 1905, traduction française, édition numérique de La Porte Latine',n='Le catéchisme date de 1905 : certaines règles de discipline, comme le jeûne avant la communion ou les jours de jeûne, ont changé depuis.'),
 'cite':dict(a='Saint Augustin',o='La Cité de Dieu',e='Œuvres complètes, éd. Raulx, tome XIII, Bar-le-Duc, 1869'),
 'trente':dict(a='Concile de Trente',o='Catéchisme romain',e='Traduction de Mgr Marbeau, Desclée, 1905'),
 'cyprien':dict(a='Saint Cyprien',o='De l’unité de l’Église',e='Les Pères de l’Église, éd. de Genoude, tome V bis, Paris, 1842'),
 'lerins':dict(a='Saint Vincent de Lérins',o='Commonitoire',e='Traduction Grégoire et Collombet, Lyon, 1834'),
 'proslogion':dict(a='Saint Anselme',o='Proslogion',e='Chefs-d’œuvre des Pères de l’Église, tome XV, Paris, 1838'),
 'gentils':dict(a='Saint Thomas d’Aquin',o='Somme contre les Gentils',e='Traduction de l’abbé Écalle, 1854'),
 'boece':dict(a='Boèce',o='La Consolation de la philosophie',e='Traduction Judicis de Mirandol, Hachette, 1861',n='Boèce, en prison et condamné à mort, s’entretient avec la Philosophie, venue le visiter.'),
 'acerbo':dict(a='Saint Pie X',o='Acerbo nimis, 15 avril 1905',e='Traduction des Études, reprise dans le Catéchisme du concile de Trente, Desclée, 1905'),
 'provid':dict(a='Léon XIII',o='Providentissimus Deus, 18 novembre 1893',e='Dictionnaire de la Bible de Vigouroux, tome I, Letouzey et Ané, 1912'),
 'rerum':dict(a='Léon XIII',o='Rerum novarum, 15 mai 1891',e='Montréal, 1920'),
 'quanta':dict(a='Pie IX',o='Quanta cura, 8 décembre 1864',e='Traduction française, Montréal, 1882'),
 'vehementer':dict(a='Saint Pie X',o='Vehementer Nos, 11 février 1906',e='Texte français publié à Paris en 1909'),
 'imit':dict(a='Thomas a Kempis',o='L’Imitation de Jésus-Christ',e='Traduction de Lamennais, Bonne Presse, 1890 (sans les réflexions du traducteur)'),
 'devote':dict(a='Saint François de Sales',o='Introduction à la vie dévote',e='Texte de 1619, éd. Boulenger, 1909'),
 'bossuet':dict(a='Bossuet',o='Sermon sur la mort',e='Textes choisis, Plon-Nourrit, 1913'),
 'montfort':dict(a='Saint Louis-Marie Grignion de Montfort',o='Traité de la vraie dévotion à la Sainte Vierge',e='Gaume frères, Paris, 1859'),
 'justin':dict(a='Saint Justin, martyr',o='Première Apologie, vers 150',e='Traduction Pautigny, Picard, 1904'),
 'gueranger':dict(a='Dom Guéranger',o='L’Année liturgique',e='Tome I, Paris, 1858'),
}
R={k:[] for k in('catechisme','theologie','philosophie','magistere','spirituel','marie','liturgie','avent')}
FIX=json.load(open('corrections.json'))
def corrige(t,o=''):
    t=t.replace("'",'’')
    for a,b in FIX:
        if a in t: t=re.sub((r'(?<!\w)' if a[0].isalpha() else '')+re.escape(a)+(r'(?!\w)' if a[-1].isalpha() else ''),lambda m:b,t)
    if o=='bossuet': t=t.replace('[','').replace(']','')
    if o=='lerins': t=re.sub(r'(?<=[a-zé])[XVI]{1,4}\b','',t)
    if o in('rerum','gueranger'): t=re.sub(r'\s?\(\d+\)','',t)
    return t
def ajoute(th,o,t,s,P,cible=480,par=1):
    """P : liste de paragraphes ; découpe en autant de pages que nécessaire"""
    P=[net(corrige(p,o)) for p in P if p.upper()!=p]
    if o in('cite','montfort'):   # paragraphes coupés par une fin de page
        Q=[]
        for p in P:
            if Q and re.search(r'[a-zà-ÿ]$',Q[-1]): Q[-1]+=' '+p
            else: Q.append(p)
        P=Q
    P=[x for p in P for x in coupe(p)]
    G=groupe(P,cible) if sum(map(n,P))>680 else [P]
    for i,g in enumerate(G): R[th].append(dict(o=o,t=t,s=s,p=g,**({'n':[i+1,len(G)]} if len(G)>1 else {})))
# --- lundi : catéchisme de saint Pie X, dans l'ordre
PART=['Leçon préliminaire','Le Credo','La prière','Les commandements','Les sacrements','Les vertus']
L=[]
for s in QA:
    U=[['¿'+x['q'],*x['a']] for x in s['qa']];W=sum(n(y) for u in U for y in u)
    L.append(dict(part=s['part'],ch=s['ch'],t=s['titre'],c=s['chap'],U=U,W=W))
def tcat(s):
    t=s['t'].replace('Ceux qui sont hommes d’Église','Ceux qui sont hors de l’Église').replace('saint-Esprit','Saint-Esprit')
    if re.match('Le .* article$',t): t+=' du Credo'
    return t[0].upper()+t[1:]
i=0;M=[]
while i<len(L):   # les sections très courtes sont réunies à la suivante du même chapitre
    a=[L[i]];
    while sum(x['W'] for x in a)<260 and i+len(a)<len(L) and L[i+len(a)]['part']==a[0]['part'] and L[i+len(a)]['ch']==a[0]['ch'] and sum(x['W'] for x in a)+L[i+len(a)]['W']<620: a.append(L[i+len(a)])
    M.append(a);i+=len(a)
for a in M:
    sur=PART[a[0]['part']]+(' · '+a[0]['c'] if a[0]['c'] and a[0]['c'].lower()!=a[0]['t'].lower() else '')
    if len(a)>1:
        U=[]
        for x in a: U+=[['# '+tcat(x)]+x['U'][0]]+x['U'][1:]
        ti=' ; '.join([tcat(a[0])]+[tcat(x)[0].lower()+tcat(x)[1:] for x in a[1:]])
    else: U=a[0]['U'];ti=tcat(a[0])
    U=[[('¿'+net(corrige(y[1:])) if y[0]=='¿' else net(corrige(y))) for y in u] for u in U]
    W=sum(n(y) for u in U for y in u);G=groupe(U,430) if W>620 else [U]
    for k,g in enumerate(G): R['catechisme'].append(dict(o='cat',t=ti,s=sur,p=[y for u in g for y in u],**({'n':[k+1,len(G)]} if len(G)>1 else {})))
# --- Cité de Dieu
CD={}
for x in B['cite']:
    l=x['t'].split('Livre ')[-1];c=None
    tt=dict(zip(range(99),[b for a,b in dict(TI['cite'])['Livre '+l]]));k=-1
    for p in x['p']:
        if p.startswith('# '): k+=1;CD[(l,k)]=[tt.get(k,'?'),[]];continue
        if k>=0: CD[(l,k)][1].append(p)
def cite(th,l,*chs):
    for c in chs:
        t,P=CD[(l,c)];ajoute(th,'cite',TC.get(f'{l}.{c}') or titre(t),f'Livre {l}, chapitre {c}',P)
TC=json.load(open('titres_cite.json'))
d={x['t'].split('/')[-1]:x['p'] for k in('divers','trente','magist') for x in B[k]}
# --- mardi : théologie
F=d['Chapitre 1'];ajoute('theologie','trente','De la foi et du Symbole','Première partie, chapitre 1',[F[2],F[4]]);ajoute('theologie','trente','Les articles du Symbole','Première partie, chapitre 1',[F[6]])
V=[re.sub(r'^[IVXL]+[.,] ','',p) for p in VJ['vincent']]
ajoute('theologie','lerins','Interroge tes pères','Chapitre 1',V[2:4]);ajoute('theologie','lerins','Ce qui a été cru partout, toujours et par tous','Chapitre 2',[V[4]]);ajoute('theologie','lerins','Que faire quand l’erreur se répand ?','Chapitre 3',[V[5]]);ajoute('theologie','lerins','Le ravage des nouveautés','Chapitre 4',[V[6]])
cite('theologie','XI',1,2,3,4,6,8,10,12,16,17,18,21,22,24,28)
C=d['Unité de l’Église (saint Cyprien)']
for t,i in (('L’Église bâtie sur un seul',[3,4]),('Un seul troupeau, un seul pasteur',[5]),('La charité ne finira jamais',[9,10]),('Debout, mes frères !',[16,18,19])): ajoute('theologie','cyprien',t,'',[C[j] for j in i])
cite('theologie','X',4,5,6,7,12,14,17,19,20,22,24,25,29,32)
cite('theologie','IX',5,14,15,17)
cite('theologie','V',9,10,11,14,21,24,26)
cite('theologie','I',1,8,9,10,12,13,14,29,35)
# --- mercredi : philosophie
P=PR['Proslogion']
def pro(t,s,i): ajoute('philosophie','proslogion',t,s,[P[j] for j in i])
for a in (('Cherche Dieu, ô mon âme','Chapitre 1',[4,5]),('Je désire comprendre ce que je crois','Chapitre 1, suite',[6]),('Dieu, l’être au-dessus duquel on ne peut rien concevoir','Chapitre 2',[8]),('On ne peut concevoir que Dieu n’existe pas','Chapitres 3 et 4',[10,11,13,14]),
 ('Dieu est tout ce qu’il vaut mieux être','Chapitres 5 et 6',[16,18,19]),('Comment Dieu est tout-puissant','Chapitre 7',[21,22,23]),('Comment Dieu est miséricordieux et juste','Chapitres 8 et 9',[25,27,28,29,30,31]),('La justice de Dieu','Chapitres 10 et 11',[33,35,36,37]),
 ('Dieu est la vie même ; il est sans limite','Chapitres 12 et 13',[39,41,42]),('Pourquoi l’âme cherche encore Dieu','Chapitres 14 à 16',[44,45,46,48,50,51]),('Seigneur, qu’êtes-vous ?','Chapitres 17 et 18',[53,54,56,57,58]),('L’éternité de Dieu','Chapitres 19 à 21',[60,62,63,64,65,67]),('Dieu seul est ce qu’il est ; Père, Fils et Saint-Esprit','Chapitres 22 et 23',[69,71,72,73]),
 ('Les biens de ceux qui posséderont Dieu','Chapitres 24 et 25',[75,76,78,79,80,81]),('Que ma joie soit parfaite','Chapitre 26',[83,84,85])): pro(*a)
ajoute('philosophie','gentils','L’existence de Dieu est-elle évidente ?','Livre I, chapitre 10',PR['Somme contre les Gentils/Livre premier/10']);ajoute('philosophie','gentils','Pourquoi il faut démontrer que Dieu existe','Livre I, chapitre 11',PR['Somme contre les Gentils/Livre premier/11'])
cite('philosophie','VIII',1,3,4,6,7,8,9,10,11);cite('philosophie','XI',25,26,27)
B3,B5=d['III'],d['V']
for t,i in (('Où les hommes cherchent le bonheur',[4,5]),('Les richesses ne suffisent pas',[8]),('Les dignités ne rendent pas digne',[10]),('Le pouvoir et la faveur des rois',[14,15]),('La gloire et la noblesse',[18,19,20,21]),('Les plaisirs et les avantages du corps',[24,26]),('Du faux bonheur au vrai',[29]),('Le vrai bonheur est en Dieu',[32]),('L’Un et le Bien, fin de toutes choses',[33]),('Tous les êtres tendent à l’unité et au bien',[36]),('Dieu gouverne le monde par sa bonté',[38,39,40])): ajoute('philosophie','boece',t,'Livre III',[B3[j] for j in i])
for t,i in (('Le hasard existe-t-il ?',[1]),('Le libre arbitre',[4]),('Si Dieu prévoit tout, sommes-nous libres ?',[7]),('Prévoir n’est pas contraindre',[10,11]),('Les degrés de la connaissance',[14]),('L’éternité et la Providence',[16])): ajoute('philosophie','boece',t,'Livre V',[B5[j] for j in i])
# --- jeudi : magistère
A=d['Lettre encyclique Acerbo nimis'];Q=d['Encyclique'];RN=d['Rerum Novarum'];VN=[v for k,v in d.items() if 'Vehementer' in k][0]
PV=[v for k,v in d.items() if 'Providentissimus' in k][0];PV=[p for p in PV if len(re.findall(r'\b(le|la|les|des|et|que|qui|dans|une|est)\b',p.lower()))>len(p.split())*0.12]
def mag(o,src,L):
    for t,i in L: ajoute('magistere',o,t,'Extrait de l’encyclique',[src[j] for j in i],cible=520)
z=VN[42];VN[42]=z[:z.index(' : Dominus noster')]+'. » […] Saint Cyprien affirme que tout cela est fondé sur une loi divine.'
VN[41]=VN[41];mag('acerbo',A,(('L’ignorance de la religion, cause de bien des maux',[4,5]),('La volonté a besoin d’être éclairée',[6,7]),('Ce que la doctrine chrétienne nous apprend',[8,9]),('Le devoir d’instruire',[10,11,12,13]),('Le premier devoir des curés',[14,15,16]),('L’humble catéchisme vaut mieux que l’éloquence',[17,18,19]),('Une ignorance qui perd les âmes',[20,21,22]),('Les règles de saint Pie X pour le catéchisme',[23,24,25,26,27,28,29,30]),('Rien n’est plus beau que d’instruire',[31,32,33])))
mag('provid',PV,(('Dieu, auteur des saintes Écritures',[0,1,2]),('Pourquoi étudier l’Écriture',[5,6]),('La force de la parole de Dieu',[7,8]),('Les Pères et l’Écriture',[9,10]),('L’Église, gardienne des Livres saints',[11,12]),('On ne lit pas l’Écriture sans guide',[30,31]),('Le sentiment commun des Pères',[32,33,34]),('L’Écriture, âme de la théologie',[36,37]),('L’Écriture et les sciences de la nature',[42,43]),('L’Écriture est sans erreur',[47,48,49]),('Quand un passage semble contredire la vérité',[50,51]),('Dans quel esprit aborder les Livres saints',[58,59,60])))
mag('rerum',RN,(('La question ouvrière',[1,3,5,7]),('D’où vient la misère des ouvriers',[9,10,11]),('La propriété privée est de droit naturel',[13,15]),('La terre et le travail de l’homme',[17,18]),('La famille est antérieure à l’État',[21,22]),('L’homme doit prendre en patience sa condition',[27,28,29]),('Riches et ouvriers ont besoin les uns des autres',[31,32,34]),('Les devoirs des patrons',[36,37,38,39]),('La vie future éclaire la vie présente',[40,41]),('Le bon usage des richesses',[42,43,44,45,46]),('La dignité des pauvres',[47,48]),('Tous frères en Jésus-Christ',[49,50,51]),('Ce que la foi a changé dans la société',[52,53,54,55]),('La charité des premiers chrétiens',[56,57]),('Le repos du dimanche et la dignité de l’âme',[74,75,76,77]),('Le juste salaire',[82,83,84]),('L’épargne et la petite propriété',[86,87,88,89,90]),('La charité, reine des vertus',[121,122])))
mag('quanta',Q,(('Le devoir de dénoncer l’erreur',[1,2,3]),('Contre l’indifférence religieuse',[4,5]),('Une société sans religion',[6,7,8]),('La famille et l’éducation',[9,10]),('Le recours à la prière',[17,19])))
mag('vehementer',VN,(('La séparation de l’Église et de l’État',[20,21,22,23,24]),('L’Église, fondée par Jésus-Christ',[41,42]),('Aux catholiques de France',[55,56,57])))
# --- vendredi : vie spirituelle
LIV={'premier':'I','deuxième':'II','troisième':'III','quatrième':'IV'};IM=[];DV=[]
ti={x[0]:x for x in TI['imit']}
bi={x['t'].split('/',1)[1]:x['p'] for x in B['imit']}
cle=lambda x:re.sub(r'[^a-zà-ÿœ]','',x.lower())[:38]
for l in LIV:
    for k in sorted(c for c in ti if c.startswith('Livre '+l+'/')):
        x=ti[k];p=[q for q in bi[k] if not q.startswith('# ')]
        r=cle(x[5]);c=[j for j,q in enumerate(p) if cle(q)[:len(r)]==r]
        if len(c)!=1: print('!! réflexion introuvable',k,len(c),x[5][:50]);continue
        IM.append((titre(x[2]),f"Livre {LIV[l]}, chapitre {int(k.split('/')[-1][:2])}",p[:c[0]]))
td={x[0]:x for x in TI['devote']};bd={x['t'].split('/',1)[1]:x['p'] for x in B['devote']}
for l,a in (('Première','I'),('Seconde','II'),('Quatrième','IV'),('Cinquième','V')):
    for k in sorted(c for c in td if c.startswith(l)):
        DV.append((td[k][2],f"Partie {a}, chapitre {int(k.split('/')[-1])}",[q for q in bd[k] if not q.startswith('# ')],k))

MED={9:'De la création',10:'De la fin pour laquelle nous sommes créés',11:'Des bénéfices de Dieu',12:'Des péchés',13:'De la mort',14:'Du jugement',15:'De l’enfer',16:'Du paradis',17:'Le choix du paradis',18:'Le choix de la vie dévote'}
TD=json.load(open('titres_devote.json'));TM=json.load(open('titres_imit.json'))
S1=[];S2=[]
R['spirituel']=[]
for t,q,p in IM: ajoute('spirituel','imit',TM.get(t,t),q,p,cible=470)
S1=R['spirituel'];R['spirituel']=[]
_v=DV.index(next(x for x in DV if x[3].endswith('Cinquième partie/09')));DV[_v+1]=(DV[_v+1][0],'Partie V, chapitres 9 et 10',DV[_v][2]+DV[_v+1][2],DV[_v+1][3]);DV.pop(_v)
for t,q,p,k in DV:
    c=int(k.split('/')[-1])
    if k.startswith('Première') and c in MED: t='Méditation : '+MED[c][0].lower()+MED[c][1:]
    else: t=titre(t)
    ajoute('spirituel','devote',TD.get(t,t),q,p,cible=470)
S2=R['spirituel']
BO=d['Sermon sur la mort']
R['spirituel']=[]
ajoute('spirituel','bossuet','Apprendre à penser à la mort','Exorde',BO[2:9]);ajoute('spirituel','bossuet','L’homme n’est rien','Premier point',BO[10:17]);ajoute('spirituel','bossuet','L’homme est grand : l’image de Dieu','Second point',BO[18:29]);ajoute('spirituel','bossuet','La mort vaincue par Jésus-Christ','Second point, fin',BO[29:34])
S3=R['spirituel'];R['spirituel']=S1+S2+S3
# le vendredi, on alterne l'Imitation et la Vie dévote
a=list(range(len(S1)));b=list(range(len(S1),len(S1)+len(S2)+len(S3)));OR=[]
while a or b:
    if a: OR.append(a.pop(0));
    while a and R['spirituel'][a[0]].get('n',[1])[0]>1: OR.append(a.pop(0))
    if b: OR.append(b.pop(0))
    while b and R['spirituel'][b[0]].get('n',[1])[0]>1: OR.append(b.pop(0))
# --- samedi : la Sainte Vierge
M=[x['p'] for x in B['montfort']];M=[None]+[next(x['p'] for x in B['montfort'] if x['t'].endswith('/'+str(k))) for k in(3,4,5)]
def mo(k,partie,L):
    for t,i in L: ajoute('marie','montfort',t,partie,[M[k][j] for j in i],cible=480)
r=lambda a,b:list(range(a,b+1))
mo(1,'Introduction',(('Marie, cachée aux yeux du monde',r(2,5)),('Le chef-d’œuvre du Très-Haut',r(6,8)),('On n’a pas encore assez loué Marie',r(9,13))))
mo(2,'Première partie, excellence de cette dévotion',(('Dieu a voulu avoir besoin de Marie',r(2,5)),('Dieu fait homme, soumis à sa Mère',r(6,8)),('Le Saint-Esprit et Marie',r(9,11)),('Marie, trésorière des grâces de Dieu',r(12,14)),('L’empire de Marie dans le ciel',r(15,19)),('Qui n’a pas Marie pour Mère n’a pas Dieu pour Père',r(20,23)),('Jésus, fruit de Marie dans les âmes',r(24,26)),('Marie et le Saint-Esprit forment les saints',r(27,30)),('Marie, Reine des cœurs',r(31,34)),('Marie seule a trouvé grâce devant Dieu',r(35,38)),('Les grands saints aimeront Marie',r(39,42)),('Pourquoi Marie doit être connue à la fin des temps',r(43,44)),('La femme et le serpent',r(45,48)),('Le combat entre Marie et le démon',r(49,50)),('Les apôtres des derniers temps',r(51,54))))
mo(2,'Première partie, la vraie dévotion',(('Jésus-Christ, fin dernière de toute dévotion',r(56,58)),('Honorer Marie, est-ce offenser Jésus ?',r(59,60)),('Ceux que la dévotion à Marie inquiète',r(61,63)),('Nous appartenons à Jésus et à Marie',r(68,72)),('Serviteur ou esclave d’amour',r(73,75)),('Esclaves de Jésus, esclaves de Marie',r(76,80)),('Nous vider de ce qu’il y a de mauvais en nous',r(81,84)),('Mourir à soi-même',r(85,87)),('Un médiateur auprès du Médiateur',r(88,90)),('Aller à Jésus par Marie',r(91,92)),('Le trésor que nous portons est fragile',r(93,94)),('Les dévots critiques',r(95,98)),('Les dévots scrupuleux',r(99,100)),('Les dévots extérieurs et les présomptueux',r(101,105)),('Les dévots inconstants, hypocrites et intéressés',r(106,109)),('La vraie dévotion : intérieure, tendre, sainte',r(110,114)),('La vraie dévotion : constante et désintéressée',r(115,118))))
mo(3,'Deuxième partie, la consécration',(('Les pratiques de la vraie dévotion',r(1,2)),('La plus parfaite des dévotions',r(4,6)),('Se donner tout entier à Jésus par Marie',r(8,10)),('Tout remettre entre les mains de Marie',r(11,13)),('Renouveler les vœux du baptême',r(14,17)),('Objections et réponses',r(18,20)),('Servir Dieu tout entier',r(24,27)),('L’exemple de Jésus, soumis à Marie',r(29,30)),('Marie, humble chemin vers Dieu',r(36,39)),('Marie se donne à qui se donne à elle',r(40,42)),('Marie purifie et embellit nos œuvres',r(43,48)),('Pour la plus grande gloire de Dieu',[50]),('Un chemin aisé',r(52,53)),('Un chemin court',[54]),('Un chemin parfait',r(55,56)),('Un chemin assuré',r(64,68)),('Un chemin frayé par Jésus-Christ',r(69,70)),('La liberté des enfants de Dieu',r(71,72)),('De grands biens pour le prochain',r(73,75)),('Un moyen admirable de persévérance',[76]),('La Vierge fidèle',r(77,78)),('Il faut du temps et de la fidélité',r(79,82))))
mo(3,'Deuxième partie, Rébecca et Jacob',(('L’histoire de Rébecca et de Jacob',r(83,85)),('Ésaü, figure de ceux qui se perdent',r(86,87)),('Jacob, figure des élus',r(88,94)),('Aimer et honorer Marie comme une Mère',r(95,97)),('Obéir à Marie et se confier en elle',r(98,101)),('Imiter les vertus de Marie',r(102,103)),('Marie aime ses enfants',r(104,108)),('Marie veille sur ses enfants',r(109,111)),('Marie nous dépouille du vieil homme',[112]),('Marie nous obtient la bénédiction du Père',[113]),('Marie nourrit ses enfants',[114]),('Marie nous conduit et nous défend',r(115,116)),('Marie intercède pour nous',r(117,119))))
mo(3,'Deuxième partie, les effets de cette dévotion',(('Connaissance de soi et part à la foi de Marie',r(121,123)),('Le pur amour et la confiance',r(124,126)),('L’âme de Marie en nous',[127]),('Marie, l’arbre de vie et le moule de Dieu',r(128,131)),('La plus grande gloire de Jésus-Christ',r(132,136))))
mo(3,'Deuxième partie, les pratiques',(('Une préparation de trente-trois jours',r(138,143)),('La dévotion au mystère de l’Incarnation',r(153,158)),('Bien dire l’Ave Maria',r(159,164)),('Le Magnificat',r(165,166)),('Tout faire par Marie',r(167,169)),('Tout faire avec Marie',r(170,172)),('Tout faire en Marie',r(173,178)),('Tout faire pour Marie',r(179,180)),('Avant et pendant la communion',r(182,185)),('Après la communion',r(186,187)),('Consécration à Jésus par les mains de Marie',r(189,197))))
# --- dimanche : liturgie et sacrements
J={re.match(r'[IVXL]+',p)[0]:re.sub(r'^[IVXL]+\. ','',p) for p in VJ['justin']}
for t,c,i in (('Le baptême, nouvelle naissance','Chapitre 61',['LXI']),('La Messe au deuxième siècle : l’Eucharistie','Chapitres 65 et 66',['LXV','LXVI']),('La Messe au deuxième siècle : le dimanche','Chapitre 67',['LXVII']),('Ce que la foi a changé en nous','Chapitres 13 et 14',['XIII','XIV'])): ajoute('liturgie','justin',t,c,[J[x] for x in i])
g={x['t'].split('/')[-1]:x['p'] for x in B['gueranger']};GP=next(v for k,v in g.items() if 'réface' in k)
for t,i in (('La prière de l’Église',r(1,3)),('Quand les peuples ont cessé de prier avec l’Église',r(4,6)),('Renouer avec la prière liturgique',r(7,10)),('Suivre l’Église dans sa prière',r(11,12)),('La liturgie, lait et pain de l’âme',r(13,14)),('Le calendrier, vie de Jésus-Christ en nous',r(15,16)),('Contre la tiédeur ; le culte des saints',r(17,18))): ajoute('liturgie','gueranger',t,'Préface générale',[GP[j] for j in i])
T1,T2=d['Chapitre 26'],d['Chapitre 27']
def tr(P,ch,L):
    for t,i in L: ajoute('liturgie','trente',t,ch,[P[j] for j in i],cible=500)
tr(T1,'Chapitre 26, le sacrement de l’Ordre',(('Pourquoi connaître le sacrement de l’Ordre',[1]+r(3,7)),('Ceux que Dieu appelle au sacerdoce',r(8,12)),('La puissance ecclésiastique',r(14,21)),('L’Ordre est un vrai sacrement',r(23,25)),('La tonsure',r(27,32)),('Les ordres mineurs',r(34,37)),('Le sous-diaconat et le diaconat',r(39,45)),('Les deux sacerdoces',r(47,52)),('Les fonctions du prêtre',r(54,59)),('Du prêtre au pape : les degrés du sacerdoce',r(60,68)),('Les qualités demandées au prêtre',r(70,74)),('Les effets de l’Ordre',r(79,81))))
tr(T2,'Chapitre 27, le sacrement du Mariage',(('Mariage et virginité',r(1,2)),('Ce qu’est le mariage',r(4,12)),('Le consentement des époux',r(13,19)),('Le mariage institué par Dieu',r(21,23)),('Pourquoi l’on se marie',r(25,30)),('Le mariage, sacrement de la Loi nouvelle',r(32,34)),('Un seul époux, une seule épouse, pour toujours',r(35,39)),('Le lien ne peut être rompu',r(41,44)),('Les trois biens du mariage',r(45,51)),('Les devoirs des époux',r(53,56)))) 
# --- Avent
for k,t,a in (('Chapitre2','Le mystère de l’Avent',2),('Chapitre3','Vivre l’Avent',3),('Chapitre1','Histoire de l’Avent',1)):
    ajoute('avent','gueranger',t,f'Chapitre {a}',[p for p in g[k] if p[0]!='#'],cible=480)
THEMES=[('catechisme','Catéchisme de saint Pie X','lundi'),('theologie','Théologie','mardi'),('philosophie','Philosophie chrétienne','mercredi'),('magistere','Textes du magistère','jeudi'),('spirituel','Vie spirituelle','vendredi'),('marie','La Sainte Vierge','samedi'),('liturgie','Liturgie et sacrements','dimanche'),('avent','L’Avent','les dimanches de l’Avent')]
if __name__=='__main__':
    import sys,os
    sel=sys.argv[1:]
    tot=0
    for th,nom,j in THEMES:
        W=[sum(map(n,x['p'])) for x in R[th]];tot+=sum(W)
        print('=====',nom,len(W),'lectures',sum(W),'mots, min',min(W),'max',max(W),'moy',sum(W)//len(W), '>700:',sum(w>700 for w in W),'<150:',sum(w<150 for w in W))
        if th in sel:
            for x,w in zip(R[th],W): print(w,x['o'],x['s'],'|',x['t'],x.get('n',''),'|',x['p'][0][:70],'…',x['p'][-1][-50:])
    print('TOTAL',tot)
    if 'ecrire' in sel:
        D=sys.argv[-1].rstrip('/')+'/'
        for k in OEUVRES:
            if k not in('cat','imit','devote'): OEUVRES[k]['x']=1
        import peres
        idx=dict(oeuvres={**OEUVRES,**peres.oeuvres()},themes=[])
        for th,nom,j in THEMES:
            json.dump(R[th],open(D+f'lecture-{th}.json','w'),ensure_ascii=False,separators=(',',':'))
            e=dict(id=th,nom=nom,jour=j,l=[[x['t'],x['o'],x['s']]+([x['n']] if 'n' in x else []) for x in R[th]])
            if th=='spirituel': e['ordre']=OR
            idx['themes'].append(e)
        P=peres.lectures();json.dump(P,open(D+'lecture-peres.json','w'),ensure_ascii=False,separators=(',',':'))
        idx['themes'].append(dict(id='peres',nom='Pères de l’Église',jour='une fois par semaine',l=[[x['t'],x['o'],x['s']] for x in P],ordre=peres.ordre()))
        json.dump(idx,open(D+'lectures.json','w'),ensure_ascii=False,separators=(',',':'))
        print({f:os.path.getsize(D+f)//1024 for f in sorted(os.listdir(D)) if f.startswith('lecture')})
