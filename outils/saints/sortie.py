import json,re,os,shutil,datetime,sys
sys.path.insert(0,'.')
import vies1962 as V
from resumes import R; from resumes2 import R2
B=json.load(open('saints_brut.json'));F=B['F'];O=B['O'];CRED=B['CRED'];VIES=B['VIES']
C=json.load(open('credits.json'));AU=json.load(open('auteurs.json'));OF=json.load(open('/home/claude/ofcal.json'))
DEP='/home/claude/depot/missel/'
CAL=json.load(open(DEP+'data/calendrier.json'))
IMG={} # id -> [légende, crédit]
CALL,SCHN=0,1
def cred(t):
    if t not in CRED: CRED.append(t)
    return CRED.index(t)
HEU=cred('Miniature des Très Riches Heures du duc de Berry, vers 1412-1416 (musée Condé)');SMA=cred('Gravure de Max Schmalzl, missel Pustet, vers 1900')
# corrections de noms
fem=re.compile(r'^Saint (Agnès|Agathe|Monique|Émérentienne)\b')
for L in F.values():
    for x in L:
        x[0]=fem.sub(r'Sainte \1',x[0]).replace('Jean de saint Facond','Jean de Saint-Facond').replace('Saint Jean Damascène, confesseur','Saint Jean Damascène, confesseur et docteur de l’Église').replace('sept Fils','sept fils').replace('pape et confesseur et docteur','pape, confesseur et docteur').replace('Valérien, et Maxime','Valérien et Maxime').replace('Pierre, et Erasme','Pierre et Érasme').replace('Saint Ignace, confesseur','Saint Ignace de Loyola, confesseur').replace('Sainte Thérèse, vierge','Sainte Thérèse d’Avila, vierge').replace('Saint Basile le Grand, confesseur','Saint Basile le Grand, évêque, confesseur').replace('Saint Louis, roi','Saint Louis, roi de France').replace('Saints Euphémie, vierge, Lucie et Géminien, martyrs','Saintes Euphémie et Lucie et saint Géminien, martyrs').replace('Sainte Marguerite, reine et veuve','Sainte Marguerite, reine d’Écosse').replace('Tryphon, Respice et Nymphe, vierge, martyrs','Tryphon, Respice et Nymphe, martyrs').replace('Sainte Brigitte, veuve','Sainte Brigitte de Suède, veuve').replace('Sainte Élisabeth, veuve','Sainte Élisabeth de Hongrie, veuve').replace('Sainte Élisabeth, reine du Portugal, veuve','Sainte Élisabeth, reine du Portugal')
def wk(k):
    a=k.replace(':','_');f,l=C[k];f=f.replace('_',' ').rsplit('.',1)[0]
    li={'Public domain':'domaine public','Copyrighted free use':'usage libre','Attribution':'usage libre avec mention'}.get(l,l);au=AU.get(k)
    return [a,cred('Image : Wikimedia Commons, « '+f[:70]+' »'+(', '+au if au else '')+', '+li)]
c=lambda i:['c'+i.replace('.','-'),CALL]
def pose(d,n,im,D=F):
    for x in D[d]:
        if n in x[0]: x[2]=im;return
    raise SystemExit('introuvable '+d+n)
pose('12-31','Sylvestre',c('29.2'));pose('12-13','Lucie',wk('A:lucie'));pose('12-29','Becket',wk('A:becket'));pose('07-03','Irénée',wk('A:irenee'));pose('09-12','Nom',c('97.3'));pose('09-01','douze',None)
pose('12-31','Sylvestre',c('29.2'),O);pose('12-13','Lucie',wk('A:lucie'),O);pose('12-29','Becket',wk('A:becket'),O);pose('06-28','Irénée',wk('A:irenee'),O);pose('09-12','Nom',c('97.3'),O)
pp=[x for x in F['06-29']][0][2];pose('11-18','Dédicace',pp);pose('11-18','Dédicace',pp,O)
# images des jours sans saint au calendrier de 1962 : la gravure de Callot du jour
A={'01-02':('3.2','Sainte Euphrosyne d’Alexandrie'),'01-03':('44.0','Sainte Geneviève'),'01-04':('44.1','Saint Tite'),'01-07':('105.0','La fuite en Égypte'),'01-08':('105.1','Saint Apollinaire de Hiérapolis'),'01-09':('105.2','Saints Julien et Basilisse'),'01-10':('105.3','Saint Paul, premier ermite'),'01-11':('87.0','Saint Théodose'),'01-12':('87.1','Sainte Tatienne'),'02-13':('36.1','Saintes Fusca et Maura'),'02-16':('37.2','Saint Onésime'),'02-17':('37.3','Saint Polychrone'),'02-19':('82.1','Saint Gabin'),'02-20':('82.2','Saint Eucher d’Orléans'),'02-21':('38.0','Saint Félix de Metz'),'02-25':('66.0','Saint Nicéphore'),'02-26':('66.1','Saint Nestor'),'02-28':('66.3','Translation des reliques de saint Augustin'),'03-01':('2.0','L’Ange gardien'),'03-02':('2.1','Saint Simplice, pape'),'03-03':('2.2','Sainte Cunégonde'),'03-05':('75.0','Saint Phocas'),'03-11':('65.1','Saint Firmin'),'03-13':('65.3','Sainte Euphrasie'),'03-14':('60.0','Sainte Mathilde'),'03-15':('60.1','Saint Longin'),'03-16':('60.3','Saint Héribert de Cologne'),'03-20':('53.1','Saint Joachim'),'03-22':('53.3','Sainte Catherine de Suède'),'03-23':('40.0','Saint Fidèle'),'03-26':('0.1','Saint Castule'),'04-01':('49.0','Saint Hugues de Grenoble'),'04-03':('49.2','Saint Richard de Chichester'),'04-06':('11.2','Saint Célestin Ier, pape'),'04-07':('11.3','Saint Lazare'),'04-08':('72.0','Saint Perpet de Tours'),'04-09':('72.1','Sainte Marie de Cléophas'),'04-10':('72.2','Saint Ézéchiel, prophète'),'04-12':('92.0','Saint Victor de Braga'),'04-15':('92.3','Saintes Basilisse et Anastasie'),'04-16':('99.0','La Vierge au pied de la croix'),'04-18':('99.2','Saint Apollonius'),'04-19':('99.3','Saint Timon'),'04-20':('86.1','Sainte Agnès de Montepulciano'),'05-06':('15.2','Saint Jean devant la Porte latine'),'06-03':('67.2','Saint Érasme'),'06-07':('98.3','Saint Robert de Newminster'),'06-08':('63.0','Saint Médard de Noyon'),'06-23':('94.0','Saint Zénon et ses compagnons'),'06-27':('54.0','Saint Ladislas de Hongrie'),'06-28':('54.1','Saintes Potamienne et Marcelle'),'07-04':('35.0','Sainte Élisabeth du Portugal'),'07-06':('35.2','Saint Isaïe, prophète'),'07-09':('76.2','Sainte Anatolie'),'07-13':('5.3','Saint Anaclet, pape'),'08-03':('104.2','Découverte du corps de saint Étienne'),'08-09':('9.2','Saint Démétrius et ses compagnons'),'09-04':('57.2','Saint Moïse'),'09-06':('33.0','Saint Éleuthère de Spolète'),'09-07':('33.1','Sainte Reine d’Alise'),'09-13':('69.2','Saint Amé de Sion'),'09-25':('85.3','Saint Cléophas'),'10-12':('62.0','Saint Maximilien'),'10-22':('91.1','Sainte Marie Salomé'),'10-27':('27.3','Saint Frumence d’Éthiopie'),'10-29':('83.1','Saint Narcisse'),'10-30':('83.2','Saint Marcel de Tanger'),'10-31':('83.3','Saint Quentin'),'11-03':('18.2','Saint Hubert de Liège'),'11-05':('74.0','Saints Philothée et Théotime'),'11-06':('74.1','Saint Léonard de Noblat'),'11-07':('74.2','Saint Florent de Strasbourg'),'11-28':('55.0','Saint Livier de Marsal'),'12-01':('34.0','Saint Éloi de Noyon'),'12-09':('79.1','Sainte Léocadie de Tolède'),'12-22':('42.0','Saint Flavien'),'12-23':('42.1','Sainte Victoire'),'12-24':('42.3','Sainte Tarsille'),'12-30':('29.1','Saints Sabin et Vénustien')}
SEUL={}
for d,(i,n) in A.items(): im=c(i);IMG[im[0]]=[n,CALL];SEUL[d]=im[0]
def pr(L):
    for x in L:
        if x[2]:
            if x[2][0] not in IMG: IMG[x[2][0]]=[x[0].split(',')[0],x[2][1]]
            x[2]=x[2][0]
nom=F.pop('01-00')
for D in(F,O,{'x':nom},B['MOB']):
    for L in D.values(): pr(L)
S=json.loads(json.dumps(dict(f=F,o=O,mo=B['MOB'],mf={d:nom for d,v in CAL.items() if 'Nom de Jésus' in v[0]},v=VIES,s=SEUL),ensure_ascii=False))
# --------- martyrologe
MD=V.W+'horas/Francais/Martyrologium/';MA={}
for f in sorted(os.listdir(MD)):
    if not re.match(r'\d\d-\d\d\.txt',f): continue
    P=[];sec=None
    for l in open(MD+f,encoding='utf8').read().lstrip('\ufeff').split('\n'):
        l=l.strip();m=re.match(r'\[(.*?)\]',l)
        if m: sec=m[1];continue
        if not l or sec in('Titulus',None) or l.startswith(('(','@','_','!','#')): 
            if l and sec!='Titulus' and l[0] in '(@!#': MA.setdefault('zz',[]).append(f+':'+l[:60])
            continue
        P.append(re.sub(r'\s+',' ',l.replace('/:','').replace(':/','')))
    MA[f[:5]]=P
zz=MA.pop('zz',[]);print('restes martyrologe',len(zz),zz[:6]);print(len(MA),[k for k,v in MA.items() if not v],sum(len(v) for v in MA.values()))
# --------- image de chaque messe de 1962
LEG={'s162':'L’Annonciation','s163':'La Visitation','s164':'La naissance de Jean-Baptiste','s165':'L’annonce aux bergers','s166':'La Nativité','s168':'La Présentation au Temple','s169':'L’adoration des mages','s171':'La fuite en Égypte','s172':'Les saints Innocents','s173':'Jésus parmi les docteurs','s174':'Jean-Baptiste prêche au désert','s175':'Le baptême de Jésus','s176':'La tentation au désert','s177':'Voici l’Agneau de Dieu','s178':'L’appel des premiers disciples','s179':'Les noces de Cana','s183':'La guérison du paralytique','s184':'La fille de Jaïre','s186':'Le sermon sur la montagne','s188':'Jésus et la femme à genoux','s189':'Jésus à Béthanie','s190':'La tempête apaisée','s191':'Jésus chasse les démons','s193':'La multiplication des pains','s195':'La Transfiguration','s197':'Le bon Samaritain','s198':'Le retour du fils prodigue','s199':'Le mauvais riche et le pauvre Lazare','s200':'Le pharisien et le publicain','s201':'Jésus et la femme adultère','s202':'La résurrection de Lazare','s203':'Laissez venir à moi les petits enfants','s205':'L’entrée à Jérusalem','s206':'Le lavement des pieds','s207':'La Cène','s208':'L’agonie au jardin des Oliviers','s212':'La flagellation','s213':'Voici l’homme','s215':'Le portement de croix','s216':'La crucifixion','s217':'La mise au tombeau','s218':'La Résurrection','s219':'Les saintes femmes au tombeau','s221':'Jésus apparaît à Marie-Madeleine','s222':'Les disciples d’Emmaüs','s223':'Jésus et saint Thomas','s224':'Jésus au bord du lac','s225':'L’Ascension','s226':'La Pentecôte','s227':'Pierre guérit un infirme au Temple','s228':'La mort de saint Étienne','s230':'La conversion de saint Paul','s231':'La vision de saint Pierre à Joppé','s236':'Le Christ en gloire','s238':'La foule des élus','s239':'Saint Michel terrasse le dragon','s240':'Les noces de l’Agneau'}
for k,v in LEG.items(): IMG.setdefault(k,[v,SCHN]);IMG[k]=[v,SCHN]
for k,v in {'h26':'L’Annonciation','h38':'La Visitation','h44':'La Nativité','h48':'L’annonce aux bergers','h52':'L’adoration des mages','h54':'La Présentation au Temple','h57':'La fuite en Égypte','h60':'Le couronnement de la Vierge'}.items(): IMG[k]=[v,HEU]
IMG['hcene']=['La Cène',SMA]
for k,v in {'100.0':'La Sainte Trinité couronne la Vierge','97.2':'L’adoration du Saint-Sacrement','101.0':'Notre-Dame du Rosaire','97.3':'La Vierge Marie et les scènes de sa vie'}.items(): IMG[c(k)[0]]=[v,CALL]
SEM={2:'s240',3:'s198',4:'s178',5:'s186',6:'s193',7:'s186',8:'s186',9:'s205',10:'s200',11:'s183',12:'s197',13:'s188',14:'s186',15:'s184',16:'s183',17:'s186',18:'s183',19:'s240',20:'s184',21:'s200',22:'s186',23:'s184',24:'s236'}
RG=[('Nom de Jésus',None),('Vendredi des Quatre-Temps de l’Avent','s163'),('Mercredi des Quatre-Temps de l’Avent','s162'),('Sainte Famille','s173'),('Baptême','s175'),('Épiphanie du Seigneur','s169'),('Sainte Vierge au samedi','c97-3'),('Vigile de la Nativité de notre Seigneur','s162'),(r'^(La )?Nativité (du Seigneur|de Notre)','s166'),('Dimanche dans l’octave de la Nativité','s168'),('octave de la Nativité|Octave de la Nativité|temps de Noël','s165'),('temps de l’Épiphanie|après l’Épiphanie','E'),('Septuagésime','s178'),('Sexagésime','s186'),('Quinquagésime','s183'),('Cendres','s198'),
('Mercredi des Quatre-Temps de Carême|Vendredi des Quatre-Temps de Carême','s183'),('Samedi des Quatre-Temps de Carême','s195'),('1re semaine de Carême|1er dimanche de Carême','s176'),('2e dimanche de Carême','s195'),('Jeudi de la 2e semaine de Carême','s199'),('Samedi de la 2e semaine de Carême','s198'),('2e semaine de Carême','s195'),('Jeudi de la 3e semaine de Carême','s184'),('Samedi de la 3e semaine de Carême','s201'),('3e (semaine|dimanche) de Carême','s191'),('Vendredi de la 4e semaine de Carême','s202'),('4e (semaine|dimanche) de Carême','s193'),('Rameaux','s205'),('Dimanche de la Passion|semaine de la Passion','s208'),('Lundi [Ss]aint|Lundi de la semaine sainte','s189'),('Mardi [Ss]aint|Mardi de la semaine sainte','s212'),('Mercredi [Ss]aint|Mercredi de la semaine sainte','s213'),('Jeudi [Ss]aint','s207'),('Vendredi [Ss]aint','s216'),('Samedi [Ss]aint','s217'),('Dimanche de la Résurrection','s218'),('Lundi dans l’octave de Pâques','s222'),('Mercredi dans l’octave de Pâques','s224'),('Jeudi dans l’octave de Pâques','s221'),('Samedi in Albis','s219'),('octave de Pâques, in Albis|dans l’octave de Pâques|première semaine après l’Octave de Pâques|1re semaine après l’Octave','s223'),('(Deuxième dimanche|deuxième semaine|2e semaine) .*Pâques','s178'),('(Troisième dimanche|troisième semaine|3e semaine).*Pâques','s222'),('(Quatrième dimanche|quatrième semaine|4e semaine).*Pâques','s224'),('Rogations(?!, Vigile)|(Cinquième dimanche|cinquième semaine|5e semaine).*Pâques','s186'),('Ascension','s225'),('Trinité','c100-0'),('Corps du Christ|Saint-Sacrement','hcene'),('Sacré-Cœur','s216'),('Quatre-Temps de septembre','s191'),('(Dimanche|Lundi|Mardi|Jeudi) (de|dans l’octave de) la Pentecôte|Quatre-Temps de Pentecôte|Vigile de la Pentecôte','s226'),('Christ[- ]Roi|Roi de l’univers|Christ, Roi','s213'),('1er dimanche de l’Avent|première semaine de l’Avent|1re semaine de l’Avent','s236'),('(3e dimanche|troisième semaine|3e semaine) de l’Avent','s177'),('Avent','s174'),('Vigile de la Nativité de saint Jean|Vigile de saint Jean','s174'),('Vigile de l’Assomption','s162'),('Vigile de(s)? saints? (Apôtres )?Pierre','s178')]
def sem(n):
    m=re.search(r'(\d+)(e|re|er)?( et dernier)? (dimanche|semaine) après (la|l’Octave de la) Pentecôte',n)
    if m: return SEM.get(int(m[1]) if m[4]=='dimanche' else int(m[1]),'s186')
M62={};reste={}
EP={2:'s179',3:'s183',4:'s190',5:'s186',6:'s186'}
ORDI={'première':1,'deuxième':2,'troisième':3,'quatrième':4,'cinquième':5,'sixième':6}
pre='s186'
prec=None
for d,v in CAL.items():
    n=v[0];md=d[5:];y=int(d[:4]);bis=y%4==0
    if bis and md[:2]=='02' and int(md[3:])>=24: md='02-%02d'%(int(md[3:])-1) if md!='02-24' else 'x'
    im=None
    for p,i in RG:
        if re.search(p,n):
            if i=='E':
                m=re.search(r'(\d)e dimanche|(\w+) semaine',n);k=int(m[1]) if m and m[1] else ORDI.get(m[2],2) if m else 2
                im=EP.get(k,'s175')
            else: im=i
            break
    if not im: im=sem(n)
    if not im:
        for x in F.get(md,[]):
            a=set(re.findall(r'[A-ZÉÈ][\w’-]{3,}',x[0]))-{'Saint','Sainte','Saints','Seigneur','Vierge'}
            if a&set(re.findall(r'[A-ZÉÈ][\w’-]{3,}',n)) or (x is F[md][0] and not re.search('Vigile|semaine|dimanche',n)): im=x[2];break
        if 'Nom de Jésus' in n: im=nom[0][2]
    if not im:
        b='03-19' if 'Joseph, Époux' in n else md
        c0=[x for x in F.get(b,[]) if x[2]] or [x for x in F.get((datetime.date.fromisoformat('2027-'+b)+datetime.timedelta(1)).isoformat()[5:],[]) if 'Vigile' in n]
        if c0: im=c0[0][2]
        elif md in ('05-28','10-13','05-18','06-26','04-22') : im='s238'
    if not im: reste.setdefault(n,d);im='s186'
    M62[d]=im
print('sans image',len(reste),list(reste.items())[:40])
# --------- forme ordinaire
MVI={}
for d in CAL:
    L=OF['general'].get(d,[]);im=None
    for y in O.get(d[5:],[]):
        x0=[x for x in L[:1]]
        if x0 and x0[0].get('cal')!='ProperOfTime' or (x0 and x0[0]['rn']=='solennité'):
            if y[3] in('solennité','fête','mémoire') and y[2]: im=y[2];break
    if not im:
        x=L[0] if L else {'id':'','per':[]};i=x['id'];se=' '.join(x.get('per') or [])+' '+i
        T=[('palm_sunday','s205'),('holy_thursday|thursday_of_the_lords_supper','s207'),('good_friday|friday_of_the_passion','s216'),('holy_saturday','s217'),('easter_sunday','s218'),('holy_week|monday_of_holy','s213'),('divine_mercy','s223'),('ascension','s225'),('pentecost','s226'),('trinity','c100-0'),('body_and_blood|corpus','hcene'),('sacred_heart','s216'),('king','s213'),('holy_family','s173'),('epiphany','s169'),('baptism','s175'),('ash_wednesday','s198'),('lent_1_sunday','s176'),('lent_2_sunday','s195'),('lent_5_sunday','s202'),('lent_4_sunday','s198'),('lent_3_sunday','s208'),('palm_sunday','s205'),('advent_december_24','s162'),('easter_time_3','s222'),('easter_time_4','s178'),('_of_january|epiphany','s169'),('advent|ADVENT','s174'),('christmas|CHRISTMAS','s165'),('lent|LENT','s198'),('easter|EASTER','s222')]
        im=next((b for a,b in T if re.search(a,i)),None) or next((b for a,b in T if re.search(a,se)),None) or 'ORD'
        ro=lambda L:L[datetime.date.fromisoformat(d).toordinal()%len(L)]
        if im=='ORD': im='hcene' if x.get('rn')=='dimanche' else ro(['s178','s179','s183','s184','s186','s189','s190','s193','s197','s200','s203','s227'])
        if im=='s222' and x.get('rn')!='dimanche': im=ro(['s218','s219','s221','s222','s223','s224'])
        if im=='s198' and x.get('rn')!='dimanche' and 'ash_wed' not in i: im=ro(['s176','s198','s199','s200','s201','s202','s208','s215'])
    MVI[d]=im
from collections import Counter
print('VI',Counter(MVI.values()).most_common(8));print('62',Counter(M62.values()).most_common(8))
json.dump(dict(m=M62,v=MVI),open('/tmp/m.json','w'))
IM=dict(i=IMG,c=CRED,m=M62,v=MVI)
W={f[:-5] for f in os.listdir('/home/claude/images/wps')};CA='/home/claude/images/callot/'
util=set(IMG)&(set(M62.values())|set(MVI.values())|set(SEUL.values())|{x[2] for D in(F,O,B['MOB'],{'x':nom}) for L in D.values() for x in L if x[2]}|{k for k in IMG if k[0]=='h'}|{'s208','s213','s215','s216','s217','s218','s166','s200','s198','c101-0','c97-3','s162','s239','c97-2','s236','s203','s207','s238','s240','s174'})
IM['i']={k:v for k,v in IMG.items() if k in util}
if __name__=='__main__':
    os.makedirs(DEP+'images',exist_ok=True)
    for f in os.listdir(DEP+'images'): os.remove(DEP+'images/'+f)
    for k in sorted(util):
        s='/home/claude/images/wps/'+k+'.webp' if k in W else CA+k[1:].replace('-','.')+'.webp'
        shutil.copy(s,DEP+'images/'+k+'.webp')
    cu=sorted({v[1] for v in IM['i'].values()});re_={a:b for b,a in enumerate(cu)};IM['c']=[CRED[a] for a in cu]
    from PIL import Image
    IM['i']={k:[v[0],re_[v[1]],*Image.open(DEP+'images/'+k+'.webp').size] for k,v in IM['i'].items()}
    j=lambda n,o:json.dump(o,open(DEP+'data/'+n+'.json','w'),ensure_ascii=False,separators=(',',':'))
    j('saints',S);j('martyrologe',MA);j('images',IM)
    print(len(util),'images',sum(os.path.getsize(DEP+'images/'+f) for f in os.listdir(DEP+'images'))//1024,'Ko',{n:os.path.getsize(DEP+'data/'+n+'.json')//1024 for n in('saints','martyrologe','images')})
