"""Lectures des Pères de l'Église. Textes de départ : peres_brut.json (dans sources.tgz).
Un extrait = (œuvre, titre donné par l'appli, sous-titre, [morceaux]) ; un morceau = paragraphe,
ou (paragraphe, début, fin) ; '…' signale une coupure, notée […] dans le texte."""
import json,re
from decoupe import net,n
S=json.load(open('peres_brut.json'))
BK='texte numérisé par la Bibliothek der Kirchenväter, université de Fribourg';WS='texte numérisé par Wikisource'
DO='Leçons des matines du bréviaire romain, traduction du projet Divinum Officium'
TERT='Tertullien a quitté l’Église à la fin de sa vie. Ce texte date d’avant cette rupture.'
OEUVRES={ # clé : (G grec ou L latin, source, auteur, œuvre, édition, note)
'didache':('G','La Doctrine des Douze','Didachè','La Doctrine des douze Apôtres, vers 100','Traduction Hemmer, Oger et Laurent, Picard, 1907 ; '+BK),
'clement':('G','Corinth','Saint Clément de Rome','Épître aux Corinthiens, vers 96','Les Pères de l’Église, éd. de Genoude, tome I, 1837 ; '+WS),
'ignrom':('G','Romains','Saint Ignace d’Antioche','Épître aux Romains, vers 107','Les Pères de l’Église, éd. de Genoude, tome I, 1837 ; '+WS,'Conduit à Rome pour y être livré aux bêtes, Ignace demande aux chrétiens de la ville de ne pas chercher à le sauver.'),
'igneph':('G','Éphésiens','Saint Ignace d’Antioche','Épître aux Éphésiens, vers 107','Les Pères de l’Église, éd. de Genoude, tome I, 1837 ; '+WS),
'ignsmy':('G','Smyrniens','Saint Ignace d’Antioche','Épître aux Smyrniens, vers 107','Les Pères de l’Église, éd. de Genoude, tome I, 1837 ; '+WS),
'diognete':('G','Diognète','Épître à Diognète','auteur inconnu, IIe siècle','Les Pères de l’Église, éd. de Genoude, tome II, 1838 ; '+WS),
'aristide':('G',"L'Apologie d'Aristide",'Aristide d’Athènes','Apologie, IIe siècle','Paris, imprimerie Noblet, 1892 ; '+BK,'Aristide présente les chrétiens à l’empereur.'),
'tryphon':('G','Dialogue de Saint Justin','Saint Justin, martyr','Dialogue avec Tryphon, vers 160','Traduction de Genoude, 1843 ; '+BK),
'irenee':('G','Irénée','Saint Irénée de Lyon','Contre les hérésies, vers 180','Les Pères de l’Église, éd. de Genoude, tome III, 1838 ; '+WS),
'eusebe':('G','Histoire ecc','Eusèbe de Césarée','Histoire ecclésiastique, vers 325','Traduction Grapin, Picard, 1911 ; '+BK,'Eusèbe recopie ici une lettre écrite par les chrétiens de l’époque.'),
'antoine':('G','La vie de sainte Antoine','Saint Athanase','Vie de saint Antoine, vers 360','Traduction d’Arnauld d’Andilly, Paris, 1733, orthographe modernisée ; '+BK),
'basile':('G','Homélies et discours choisis de S. B','Saint Basile le Grand','Homélies, vers 370','Traduction de l’abbé Auger, Lyon, 1827 ; '+BK),
'hexa':('G',"Homélies sur l'Hexa",'Saint Basile le Grand','Homélies sur les six jours de la création, vers 378','Traduction de l’abbé Auger, Lyon, 1827 ; '+BK),
'nysse':('G','Discours Catéch','Saint Grégoire de Nysse','Discours catéchétique, vers 385','Traduction Méridier, Picard, 1908 ; '+BK),
'cesaire':('G','Césaire','Saint Grégoire de Nazianze','Éloge funèbre de son frère Césaire, vers 369','Traduction Sommer, Hachette, 1853 ; '+WS),
'cyrille':('G','DO','Saint Cyrille de Jérusalem','Catéchèses mystagogiques, vers 350',DO),
'sacerdoce':('G','Traité du Sacerdoce','Saint Jean Chrysostome','Traité du sacerdoce, vers 390','Œuvres complètes, éd. Jeannin, tome I, Bar-le-Duc, 1864 ; '+BK),
'matthieu':('G',"Commentaire sur l'Evangile selon Saint M",'Saint Jean Chrysostome','Homélies sur saint Matthieu, vers 390','Œuvres complètes, éd. Jeannin, tomes VII et VIII, Bar-le-Duc, 1865 ; '+BK),
'apologetique':('L','Apologétique','Tertullien','Apologétique, 197','Traduction de Genoude, 1852 ; '+BK,TERT),
'femme':('L','À sa femme','Tertullien','À sa femme, vers 205','Traduction de Genoude, 1852 ; '+BK,TERT),
'martyrs':('L','Aux martyrs','Tertullien','Aux martyrs, 197','Traduction de Genoude, 1852 ; '+BK,'Lettre à des chrétiens emprisonnés pour leur foi. '+TERT),
'octavius':('L','OCTAVIUS','Minucius Félix','Octavius, vers 200','Société du Panthéon littéraire, Paris, 1843 ; '+BK),
'cypor':('L',"De l'Oraison Dominicale",'Saint Cyprien','De l’oraison dominicale, vers 252','Traduction de l’abbé Thibaut, Tours, 1869 ; '+BK),
'cypmort':('L','De la mortalit','Saint Cyprien','De la mortalité, vers 252','Traduction de l’abbé Thibaut, Tours, 1869 ; '+BK,'Cyprien parle à ses fidèles pendant une grande épidémie.'),
'cyppat':('L','Avantages des la','Saint Cyprien','Les avantages de la patience, 256','Traduction de l’abbé Thibaut, Tours, 1869 ; '+BK),
'cypaum':('L','Des bonnes Oeuvres','Saint Cyprien','Des bonnes œuvres et de l’aumône, vers 253','Traduction de l’abbé Thibaut, Tours, 1869 ; '+BK),
'cypact':('L','Les actes proc','Actes de saint Cyprien','récit de son procès, 14 septembre 258','Dom Leclercq, Paris et Poitiers, 1909 ; '+BK),
'confessions':('L','Les confessions de Saint','Saint Augustin','Les Confessions, vers 400','Traduction Moreau, 1864 ; '+BK),
'proba':('L','Lettres de Saint Augustin','Saint Augustin','Lettre à Proba sur la prière, 412','Traduction Poujoulat, Œuvres complètes, Bar-le-Duc, 1864 ; '+BK),
'jean':('L',"Traités sur l'Épître de Saint Jean",'Saint Augustin','Sermons sur la première épître de saint Jean, vers 415','Traduction de l’abbé Aubert, Œuvres complètes, éd. Raulx, Bar-le-Duc ; '+BK),
'cassien':('L','Conférences de Cassien','Saint Jean Cassien','Conférences, vers 420','Traduction Cartier, Poussielgue, 1868 ; '+BK,'Cassien rapporte l’enseignement de l’abbé Isaac, un Père du désert d’Égypte.'),
'martin':('L','Vie de Saint Martin','Sulpice Sévère','Vie de saint Martin, vers 397','Traduction Viot, Tours, 1861 ; '+BK),
'martinl':('L','Lettres de Sulpice','Sulpice Sévère','Lettre sur la mort de saint Martin, vers 398','Traduction Viot, Tours, 1861 ; '+BK),
'ambsac':('L','DO','Saint Ambroise','Des sacrements, vers 390',DO),
'ambjos':('L','DO','Saint Ambroise','Sur le patriarche Joseph, vers 388',DO),
'ambvie':('L','DO','Saint Ambroise','Sur les vierges, vers 377',DO),
'jerome':('L','DO','Saint Jérôme','Lettre à Népotien, vers 394',DO),
'leon':('L','DO','Saint Léon le Grand','Sermons, vers 450',DO),
'gregdia':('L','DO','Saint Grégoire le Grand','Dialogues, vers 593',DO),
'gregeva':('L','DO','Saint Grégoire le Grand','Homélies sur les Évangiles, vers 591',DO),
}
X=[ # ----- Pères grecs
('didache','Les deux chemins','Chapitre 1',['2.1','2.2','2.3']),
('didache','Les prières de l’Eucharistie','Chapitres 9 et 10',[('10.1','10.2','10.3','10.4','10.5'),('10.6','10.7','10.8','10.9','10.10'),('10.11','10.12','10.13'),'10.14',('11.1','11.2','11.3','11.4','11.5','11.6','11.7'),('11.8','11.9','11.10','11.11'),('11.12','11.13'),('11.14','11.15','11.16','11.17','11.18'),('11.19','11.20','11.21','11.22','11.23','11.24')]),
('didache','Le jour du Seigneur et l’attente de son retour','Chapitres 14 et 16',['15.1','…','17.1','17.2']),
('clement','Pierre et Paul, et le sang du Christ','Première partie',[('22','23'),'24','25',('26','27'),'…',('31','32'),('33','34')]),
('clement','La paix de Dieu dans la création','Troisième partie',['88',('89','90','91','92'),('93','94'),('95','96','97','98'),('99','100','101','102'),'103']),
('clement','La grandeur de la charité','Cinquième partie',['237',('238','239'),('240','241'),'242']),
('ignrom','Je suis le froment de Dieu','',['6','7',('8','9'),'10','11',('12','13')]),
('ignrom','Laissez-moi aller à la vie','',['15','16','17','18',('19','20'),'…',('22','23'),'24']),
('igneph','Un seul chœur autour de l’évêque','',['9','10','11','12',('13','14')]),
('igneph','Mieux vaut se taire et être chrétien','',['32','33','34','35']),
('igneph','Les mystères accomplis dans le silence','',[('40','41'),'42','43',('44','45')]),
('ignsmy','Où est Jésus-Christ, là est l’Église catholique','',['17','18',('19','20'),'21',('22','23','24'),('25','26'),'27']),
('diognete','Les chrétiens sont l’âme du monde','Chapitres 5 et 6',['14','15']),
('diognete','Dieu a envoyé son Verbe','Chapitre 7',['17']),
('diognete','L’échange admirable','Chapitres 8 et 9',['20','…','22']),
('diognete','Imiter la bonté de Dieu','Chapitre 10',['23','24']),
('aristide','Comment vivent les chrétiens','Chapitre 15',[('16.1','Ceux qui se soumettent',None),'16.2']),
('tryphon','À la recherche de la sagesse','Chapitre 2',['3.1']),
('tryphon','Le vieillard et les prophètes','Chapitres 7 et 8',['8.1','8.2','9.1']),
('irenee','L’Église de Rome et la foi des Apôtres','Livre III, chapitre 3',['III3.2','III3.3']),
('irenee','Saint Polycarpe, disciple des Apôtres','Livre III, chapitre 3',['III3.5']),
('irenee','Le trésor de la vérité est dans l’Église','Livre III, chapitre 4',['III4.1','III4.2']),
('irenee','Marie a dénoué ce qu’Ève avait noué','Livre III, chapitre 22',[('III22.5',None,'la compagne d’Adam'),'…',('III22.5','et cette désobéissance',None)]),
('irenee','L’Eucharistie et la résurrection de la chair','Livre V, chapitre 2',[('V2.3',None,'infinie envers nous')]),
('eusebe','Il y a quatre-vingt-six ans que je le sers','Livre IV, chapitre 15 : le martyre de saint Polycarpe',['99.7']),
('eusebe','La prière de saint Polycarpe sur le bûcher','Livre IV, chapitre 15 : le martyre de saint Polycarpe',[('99.8','Quand le bûcher fut prêt',None)]),
('eusebe','Saint Pothin et les martyrs de Lyon','Livre V, chapitre 1',['117.13','117.14']),
('eusebe','Sainte Blandine','Livre V, chapitre 1',['117.10','…','117.19','…','117.25']),
('antoine','L’appel de saint Antoine','Chapitres 2 et 3',['4.1','5.1']),
('antoine','Recommencer chaque jour','Chapitre 16',['18.1',('18.2','18.3','18.4','18.5','18.6'),'18.7']),
('antoine','Ce que nous emporterons avec nous','Chapitre 17',['19.1']),
('antoine','La mort de saint Antoine','Chapitres 91 et 92',['93.1','94.1']),
('basile','Je détruirai mes greniers','Homélie sur l’avarice',['9.2']),
('basile','Le pain que vous enfermez est à celui qui a faim','Homélie sur l’avarice',['10.1','10.2']),
('basile','Comment être toujours dans la joie','Homélie sur l’action de grâces',['74.1']),
('basile','Jeûner sans se montrer','Première homélie sur le jeûne',['97.1']),
('basile','Prenez garde à votre âme','Homélie sur ces paroles : Prenez garde à vous',['111.1']),
('basile','S’examiner soi-même','Homélie sur ces paroles : Prenez garde à vous',['113.3','113.4']),
('basile','Les quarante martyrs de Sébaste','Panégyrique des quarante martyrs',['135.1']),
('basile','La quarantième couronne','Panégyrique des quarante martyrs',[('135.2',None,'jeûne de quarante jours'),'…',('135.2','Telle était la prière',None),'136.1']),
('hexa','La fleur de l’herbe','Cinquième homélie',['49.2']),
('nysse','Dieu montre sa puissance en s’abaissant','Chapitre 24',['77.1','77.2','77.3']),
('nysse','Les quatre bras de la croix','Chapitre 32',[('101.2','Or le propre de la Divinité',None),'101.3']),
('cesaire','Adieu à un frère','Chapitre 17',['17']),
('cesaire','Une rosée du matin','Chapitre 19',['19']),
('cesaire','Je suis petit et grand','Chapitre 23',['23']),
('cyrille','Ne juge pas d’après le goût','Quatrième catéchèse : l’Eucharistie',['Tempora/Pent02-4/4']),
('sacerdoce','Le prêtre à l’autel','Livre III, chapitre 4',[('25.1','25.2'),'25.3','25.4']),
('sacerdoce','Le pouvoir de remettre les péchés','Livre III, chapitre 5',['26.1','26.2']),
('matthieu','Suivons les mages','Septième homélie',['57.1','57.2','…','57.5','57.6']),
('matthieu','L’humilité, fondement de tout','Quinzième homélie',['109.1','109.2','109.3','109.4']),
('matthieu','Une vie qui éclaire','Quinzième homélie',['116.1','116.2']),
('matthieu','Prier avec le cœur','Dix-neuvième homélie',[('149.1',None,'que Dieu nous écoute\u00a0?'),'…','149.2']),
('matthieu','Honorer le corps du Christ','Cinquantième homélie',['346.7','346.8','347.1','347.2']),
('matthieu','Tu es Pierre','Cinquante-quatrième homélie',['369.5',('369.6','369.7'),'369.8',('369.9','369.10'),'…',('369.11','Lorsqu’il lui donne ces',None)]),
('matthieu','Toute notre gloire est dans la croix','Cinquante-quatrième homélie',['372.1','372.2','372.3','372.4']),
('matthieu','Dieu est toujours proche','Cinquante-quatrième homélie',['372.5','372.6','372.7']),
('matthieu','La table du Seigneur','Quatre-vingt-deuxième homélie',['538.2','538.3','538.4','538.5']),
# ----- Pères latins
('apologetique','Voyez comme ils s’aiment','Chapitre 39',['40.1','40.2']),
('apologetique','Le repas des premiers chrétiens','Chapitre 39',['40.5','40.6']),
('apologetique','Le sang des martyrs est une semence','Chapitre 50',['51.2','…','51.6']),
('femme','Le mariage chrétien','Livre II, chapitre 8',['20.1',('20.2',None,'est absent')]),
('martyrs','La prison des martyrs','Chapitre 2',['3.1','…',('3.2','Ce que le désert donnait',None)]),
('octavius','Le chrétien dans l’épreuve','Chapitres 36 et 37',[('37.1',None,'Dieu leur inspire'),'…',('37.1','ceux qui ne connaissent point',('la différence parmi les hommes'))]),
('cypor','La prière que le Christ nous a donnée','Chapitres 2 et 3',['4.1','4.2','5.1']),
('cypor','Notre Père','Chapitres 9 et 11',['13.1','13.2',('13.3',None,'réside dans le ciel'),'…','15.1']),
('cypor','Que votre nom soit sanctifié','Chapitre 12',['16.1','16.2']),
('cypor','Notre pain de chaque jour','Chapitres 18 et 19',[('22.1','22.2'),'23.1','23.2']),
('cypor','Pardonnez-nous comme nous pardonnons','Chapitres 22 et 23',['26.1','26.2','27.1','27.2']),
('cypor','Les cœurs en haut','Chapitre 31',['37.1','37.2']),
('cypor','La prière et les bonnes œuvres','Chapitre 33',['39.1','39.2','39.3']),
('cypmort','Notre patrie, c’est le ciel','Chapitres 22 et 26',['29.1','29.2','…','34.1']),
('cyppat','La patience du Christ','Chapitres 6 à 8',['10.1','…','11.1','…','12.1']),
('cyppat','Se supporter les uns les autres','Chapitres 15 et 16',['21.1','22.1','22.2']),
('cypaum','Donner sans craindre de manquer','Chapitres 9 et 10',['10.1','11.1']),
('cypaum','La récompense de l’aumône','Chapitre 26',['27.1','27.2','27.3']),
('cypact','Le martyre de saint Cyprien','Chapitres 3 à 5',['4.1','4.2','4.3','4.4','4.5','4.6','4.7','4.8','4.9','5.1',('5.2','5.3'),'6.1',('6.2','6.3')]),
('confessions','Notre cœur est inquiet','Livre I, chapitres 1 et 5',['3.1','3.2','…','7.1']),
('confessions','Le songe de sainte Monique','Livre III, chapitre 11',['45.1','45.2','45.3','45.4']),
('confessions','Le fils de tant de larmes','Livre III, chapitres 11 et 12',['45.5','46.1','46.2']),
('confessions','Prends, lis !','Livre VIII, chapitre 12',[('130.1','130.2'),'130.3','130.4','130.5']),
('confessions','À la fenêtre d’Ostie','Livre IX, chapitre 10',['141.1','141.2','141.3','141.4','…','141.7']),
('confessions','Souvenez-vous de moi à l’autel','Livre IX, chapitre 11',['142.1','142.2','142.3']),
('confessions','Je vous ai aimée tard','Livre X, chapitres 26 à 29',['171.1','172.1','173.1','…','174.1']),
('confessions','Le chant dans l’Église','Livre X, chapitre 33',['178.1','178.2','178.3','178.4']),
('proba','Le pain, le poisson et l’œuf','Chapitre 16',['995.1']),
('proba','Pourquoi prier, puisque Dieu sait tout ?','Chapitres 17 et 18',['996.1','997.1']),
('proba','Prier beaucoup, parler peu','Chapitres 20 et 21',['999.1','1000.1']),
('jean','Nous le verrons tel qu’il est','Quatrième sermon',['50.1']),
('jean','Aime, et fais ce que tu voudras','Septième sermon',[('94.1','Le Père a livré le Christ',None),'95.1']),
('cassien','Préparer son âme avant de prier','Neuvième conférence, chapitre 3',[('210.1','210.2')]),
('cassien','La prière des enfants de Dieu','Neuvième conférence, chapitre 18',['225.1','225.2','…',('225.4','Ces mots',None)]),
('cassien','D’où viennent les larmes de la prière','Neuvième conférence, chapitres 26 et 29',['233.1','…','236.1']),
('cassien','Mon Dieu, venez à mon aide','Dixième conférence, chapitre 10',[('254.a','Voici cette règle','succomberait de toute manière')]),
('martin','Le manteau de saint Martin','Chapitre 3',['5.1']),
('martin','La prière continuelle de saint Martin','Chapitres 26 et 27',[('28.1','Jamais il ne laissait',None),('29.1',None,'la paix et la miséricorde')]),
('martinl','La mort de saint Martin','Troisième lettre',[('4.1','Étant arrivé à l’église de Cande','entre les mains de Dieu'),'…',('4.1','Ainsi, malgré l’ardeur',None)]),
('ambsac','La parole du Christ change le pain','Livre IV, chapitre 4',['Tempora/Pent02-3/4']),
('ambjos','Joseph pardonne à ses frères','Chapitre 1',['Tempora/Quad3-0/4']),
('ambvie','Sainte Agnès','Livre I',['Sancti/01-21/4']),
('jerome','La sagesse et les années','Lettre 52',['Tempora/Pent07-0/5']),
('leon','Reconnais, ô chrétien, ta dignité','Premier sermon sur la Nativité',['Sancti/12-25/4']),
('leon','Voici le temps favorable','Quatrième sermon sur le Carême',['Tempora/Quad1-0/4']),
('leon','Les quarante jours après Pâques','Premier sermon sur l’Ascension',['Tempora/Pasc2-0/4']),
('leon','Croire sans voir','Deuxième sermon sur l’Ascension',['Tempora/Pasc5-5/4']),
('gregdia','Le dernier entretien de saint Benoît et de sainte Scholastique','Livre II, chapitre 33',['Sancti/02-10/4']),
('gregeva','Chercher Jésus comme Madeleine','Vingt-cinquième homélie',['Sancti/07-22/4']),
]
# lectures placées dans la semaine d'une fête : numéro de semaine depuis le 28 décembre 2026 (voir semaines() plus bas)
FETES={'Suivons les mages':'01-06','Recommencer chaque jour':'01-17','Sainte Agnès':'01-21','Il y a quatre-vingt-six ans que je le sers':'01-26','Je suis le froment de Dieu':'02-01','Le dernier entretien de saint Benoît et de sainte Scholastique':'02-10','Voici le temps favorable':'P-41','Les quarante martyrs de Sébaste':'03-10','La quarantième couronne':'03-15','Toute notre gloire est dans la croix':'P-5','Les quarante jours après Pâques':'P+8','Croire sans voir':'P+39','Ne juge pas d’après le goût':'P+60','Sainte Blandine':'06-02','Tu es Pierre':'06-29','Chercher Jésus comme Madeleine':'07-22','Prends, lis !':'08-28','Le martyre de saint Cyprien':'09-16','Le manteau de saint Martin':'11-11','Reconnais, ô chrétien, ta dignité':'12-25'}
# fautes de numérisation, corrigées une par une : œuvre -> (lu, corrigé)
FAUTES=json.load(open('peres_fautes.json'))
OE=re.compile(r'\b((?:c|ch|s|b|m|v|n)?)oe(?=(?:ur|urs|uf|ufs|uvre|uvres|il|ux|uvé|ud|uds|u)\b)')
def corrige(t,k):
    t=t.replace("'",'’').replace('\u00ad','').replace('\x9c','œ')
    for a,b in FAUTES.get(k,[]):
        if a in t: t=t.replace(a,b)
    t=re.sub(r'\s*↩','',t);t=re.sub(r'\[\^?\d+\]','',t)
    t=OE.sub(lambda m:m[1]+'œ',t).replace('Oeuvre','Œuvre').replace('oeuvre','œuvre').replace('moeurs','mœurs')
    t=re.sub(r'\s*\(\s*(?:\d\s?){1,3}\)','',t)                                       # numéros de page et de verset
    REF.update(re.findall(REFB,t));t=re.sub(r'\s*'+REFB,'',t)                          # renvois bibliques
    if k=='tryphon': t=re.sub(r'(?:(?<=^)|(?<=\s))\d\s+(?=\S)','',t)
    if k=='confessions': t=re.sub(r'^\d+\. ','',t)
    if k[:3]=='cyp': t=re.sub(r'^\d° ','',t)
    if k=='apologetique': t=re.sub(r'^-+ ','',t)
    if k=='octavius': t=re.sub(r'^« ','',t)
    t=re.sub(r' \((?:S\. Jean, VII, 18\.|4, 8)\)','',t)
    if k in('diognete','cesaire'): t=re.sub(r'^[IVX]+\. ','',t)
    if k=='eusebe': t=re.sub(r'^« ?','',t)
    if k in('martin','martinl'): t=re.sub(r'^(--- |\.+)','',t)
    for a,b in(('Eglise','Église'),('Ecriture','Écriture'),('Evangile','Évangile'),('Egypte','Égypte'),('Ephèse','Éphèse'),('Elie ','Élie '),('Ecoute','Écoute'),('Etant ','Étant '),('Epoux','Époux'),('Epître','Épître'),('Etait','Était'),('Etats','États'),('avénement','avènement'),('cortége','cortège'),('piége','piège'),('privilége','privilège'),('compâtir','compatir')): t=t.replace(a,b)
    t=re.sub(r'(?<![\w’])A(?= [a-zà-ÿl])','À',t)
    t=re.sub(r'\bO(?= [a-zA-Zà-ÿ])','Ô',t)
    t=net(t);t=re.sub(r'([.!?…])\s*([.;,])(?=\s|$)',r'\1',t) if '..' not in t else t
    t=re.sub(r'(?<!\.)\.\s?\.(?!\.)','.',t);t=re.sub(r'»(?=\w)','» ',t);t=re.sub(r':«',':\u00a0«',t);t=re.sub(r'(?<=[a-zà-ÿ]\u00a0») (?=Comment )','. ',t)
    t=re.sub(r'\s+,',',',t);t=re.sub(r',\s*,',',',t)
    t=re.sub(r'([!?])\u00a0;\u00a0?;',r'\1',t)
    return t
REF=set();REFB=r'\(\s*(?:[1-3IVl]{0,3}\s*[A-ZÉ1l][A-Za-zéèêüï]{0,11}\.?,?\s*,?)\s*(?:[ivxlcIVXLCn1]+[.,]?|\d+[.,]?)[\d\s.,;IVXLCivxl et-]*(?:suiv\.)?\s*\.?\s*\)'
def par(k,p):
    src=OEUVRES[k][1]
    if src=='DO': return S['DO'][p]
    if src=='Irénée': a,b=p.split('.');return S['ws'][a][int(b)]
    if src in S['ws']: return S['ws'][src][int(p)]
    a,b=p.split('.')
    if b=='a': return ' '.join(x for x in S['bkv'][src][a] if x and x[0]!='#')
    return S['bkv'][src][a][int(b)]
def morceau(k,m):
    if isinstance(m,str): return [corrige(x,k) for x in (par(k,m) if OEUVRES[k][1]=='DO' else [par(k,m)])]
    if len(m)==3 and not (m[1] and re.match(r'^[IV]*\d+(\.\w+)?$',m[1])):
        t=corrige(par(k,m[0]),k);a,b=m[1],m[2]
        if a: assert a in t,(k,a);t=t[t.index(a):]
        if b: assert b in t,(k,b);t=t[:t.index(b)+len(b)]
        t=t.rstrip(' ;:,\u00a0');t+='' if t[-1] in '.!?»' else '.'
        return [t[0].upper()+t[1:]]
    L=[corrige(par(k,x),k) for x in m]
    if k=='didache': L=[L[0]]+[b if re.search(r'[.!?:»]$',a) else b[0].lower()+b[1:] for a,b in zip(L,L[1:])] # vers réunis en un paragraphe
    return [' '.join(L)]
def lectures():
    R=[]
    for k,t,s,P in X:
        Q=[]
        for m in P:
            if m=='…': Q[-1]+=' […]'
            else: Q+=morceau(k,m)
        R.append(dict(o=k,t=t,s=s,p=[q for q in Q if q]))
    return R
def ordre():
    """rang des lectures, semaine après semaine (semaine 1 = 4 janvier 2027) : grec et latin en alternance, fêtes à leur place"""
    from datetime import date,timedelta
    L0=date(2026,12,28);PAQUES=date(2027,3,28);N=len(X);T=[x[1] for x in X];place={}
    for t,q in FETES.items():
        d=PAQUES+timedelta(int(q[1:])) if q[0]=='P' else date(2027,*map(int,q.split('-')))
        s=(d-L0).days//7;assert s>=1 and s not in place,(t,s);place[s]=T.index(t)
    reste={'G':{},'L':{}}
    for i,x in enumerate(X):
        if i not in place.values(): reste[OEUVRES[x[0]][0]].setdefault(OEUVRES[x[0]][2],[]).append(i)
    som={g:sum(map(len,reste[g].values())) for g in 'GL'}
    tot={a:len(l) for g in reste.values() for a,l in g.items()};vu={};R=[]
    for s in range(1,N+1):
        if s in place: i=place[s]
        else:
            q={g:sum(map(len,reste[g].values())) for g in 'GL'};g='G' if q['G']*som['L']>=q['L']*som['G'] else 'L'
            # l'auteur dont il reste la plus grande part, sauf s'il vient d'être lu
            a=max(reste[g],key=lambda a:(s-vu.get(a,-99)>3,len(reste[g][a])/tot[a],s-vu.get(a,-99),tot[a]));i=reste[g][a].pop(0)
            if not reste[g][a]: del reste[g][a]
        vu[OEUVRES[X[i][0]][2]]=s;R.append(i)
    assert sorted(R)==list(range(N));return R
def oeuvres(): return {k:dict(a=v[2],o=v[3],e=v[4],**({'n':v[5]} if len(v)>5 else {}),x=1,g='grec' if v[0]=='G' else 'latin') for k,v in OEUVRES.items()}
if __name__=='__main__':
    import sys
    from ortho import inconnus
    R=lectures();I=inconnus([' '.join(x['p']) for x in R]);W=[sum(map(n,x['p'])) for x in R]
    print(len(R),'lectures',sum(OEUVRES[x['o']][0]=='G' for x in R),'grecques',sum(W),'mots, min',min(W),'max',max(W))
    for i,(x,w) in enumerate(zip(R,W)):
        if 'mots' in sys.argv: print(i,w,x['o'],x['t'],'|',I[i])
    if 'ordre' in sys.argv:
        for s,i in enumerate(ordre(),1): print(s,OEUVRES[X[i][0]][0],OEUVRES[X[i][0]][2],'|',X[i][1])
    if 'refs' in sys.argv: print(sorted(REF))
    if 'texte' in sys.argv:
        a,b=map(int,sys.argv[-2:])
        for i in range(a,b): print('=====',i,R[i]['o'],R[i]['t'],W[i]);print('\n'.join(R[i]['p']))
