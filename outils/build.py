import json,glob,re,collections,os,html,datetime,shutil
from conv import day
from titres import M as TT,norm
S='../site/';fs=sorted(glob.glob('../raw/*.gz'))
H=['Matutinum','Laudes','Prima','Tertia','Sexta','Nona','Vespera','Completorium']
HD={'Benedictio Palmorum':'Bénédiction des rameaux','De distributione ramorum':'Distribution des rameaux','De lectione Evangelica':'Évangile','De processione cum ramis benedictis':'Procession des rameaux','Hymnus ad Christum Regem':'Hymne au Christ Roi','Psalmus 147':'Psaume 147','I. Lectiones, Passio':'Lectures et Passion','Passio':'Passion','Benedictio ignis':'Bénédiction du feu','De benedictione cerei Paschalis':'Bénédiction du cierge pascal','De solemni processione':'Procession','De præconio paschali':'Exultet','De lectionibus':'Lectures','De prima parte Litaniarum':'Litanies, première partie','De benedictione aquæ baptismalis':'Bénédiction de l’eau baptismale','De renovatione promissionum baptismatis':'Rénovation des promesses du baptême','De altera parte Litaniarum':'Litanies, seconde partie','De Missa solemni Vigiliæ paschalis':'Messe de la vigile pascale','Epistola':'Épître','Incense':'Encensement','Præfatio':'Préface','Preparatio Communionis':'Préparation à la Communion','Communio Populi':'Communion des fidèles','Pro Laudibus':'Laudes','Conclusio':'Conclusion','Antienne finale à la Bse Vierge Marie':'Antienne à la Sainte Vierge','Capitule Répons Verset':'Capitule, répons, verset','Capitule Hymne Verset':'Capitule, hymne, verset','Cantique\xa0: Magnificat':'Magnificat','Cantique\xa0: Benedictus':'Benedictus','Cantique\xa0: Nunc dimittis':'Nunc dimittis','De lotione pedum':'Lavement des pieds','Denudatione altaris':'Dépouillement des autels','Pange Lingua':'Pange lingua','Introitus':'Introït','Oratio':'Collecte','Lectio':'Épître','Graduale':'Graduel','Tractus':'Trait','Sequentia':'Séquence','Evangelium':'Évangile','Offertorium':'Offertoire','Secreta':'Secrète','Prefatio':'Préface','Communio':'Communion','Postcommunio':'Postcommunion','Benedictio cinerum':'Bénédiction des cendres','Canon':'Canon','Profession de Foi':'Credo'}
exec(open('labels.py').read()) if os.path.exists('labels.py') else globals().update(LAB=[],TIT={})
def ttl(x):
    if x.startswith('DE SECUNDA PARTE'): return 'Grandes oraisons'
    if x.startswith('DE TERTIA PARTE'): return 'Adoration de la Croix'
    return HD.get(x,x)
def sexe(t):
    fem=re.search(r'\b(Vierges?|Martyre\b|Veuve|Pénitente|Reine|Mère de)',t)
    t=re.sub(r'^Ste ','Sainte ',t);t=re.sub(r'^Stes ','Saintes ',t);t=re.sub(r'^Ss\. ','Saints ',t)
    return re.sub(r'^S\. ','Sainte ' if fem and 'Fête' not in t else 'Saint ',t)
MO=['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre']
NT=set()
def titre(l,d=None): return beau(titre0(l,d))
def titre0(l,d=None):
    if l in TIT: return TIT[l]
    f=TT.get(norm(l)) or TT.get(norm(re.sub(r' [IVX]+\. \w+$','',l))) or TT.get(norm(re.sub(r' qu\S+ superfuit','',re.sub(r' [IVX]+\. \w+$','',l))))
    if f:
        f=re.sub(r'\b([IVX]+)(ème|e)\b',lambda m:str(dict(I=1,II=2,III=3,IV=4,V=5,VI=6,VII=7,VIII=8).get(m[1],m[1]))+'e',f)
        return sexe(f.strip().rstrip('.'))
    m=re.match(r'Die \w+(?: \w+)? (Januarii|Februarii|Decembris)$',l)
    if m and d: return 'De la férie'
    NT.add(l);return l
def lab(l,la): return l if l.startswith('#') else etiq(l)
C2={'black':'blanc','blue':'blanc','red':'rouge','green':'vert','purple':'violet','deeppink':'rose','grey':'noir','gray':'noir'}
KL={'I.':'1re classe','II.':'2e classe','III.':'3e classe','IV.':'4e classe'}
def clean(c): # cellule -> lignes
    return [x.replace('\xa0',' ').replace(' ','\u00a0') if False else x for x in c]
days={};cal={};use=collections.defaultdict(set)
def sect(rows,prop):
    o=[];rows=coupe(rows)
    for a,b in rows:
        if len(a)==1 and re.sub('<[^>]+>','',a[0]).strip()=='Communio' and 'popup' not in a[0] and not a[0].startswith('#'):
            continue
        sa=set(a);b=[lab(x,1) if x in sa else x.replace('$Per Dominum.','Par notre Seigneur Jésus-Christ, votre Fils, qui, étant Dieu, vit et règne avec vous, en l’unité du Saint-Esprit, dans tous les siècles des siècles.') for x in b]
        b=[re.sub(r'\u00a0! ',' ',x) for x in b]
        b=['#'+ttl(x[1:].strip()) if x.startswith('#') else x for x in b]
        hd=next((x for x in b if x.startswith('#')),None)
        if hd is None and a and a[0].startswith('#'): b=['#'+ttl(a[0][1:].strip())]+b
        ab=[x for x in a if not x.startswith('#')];bb=[x for x in b if not x.startswith('#')]
        if prop and hd and (not bb or re.sub('<[^>]+>','',bb[0]).startswith('omit')):
            n=hd[1:]
            if n in('Gloria','Credo','Kyrie'):
                if n=='Kyrie': continue
                o.append(([],['#'+n,'<i>'+('On dit le ' if not bb else 'On ne dit pas le ')+n+'.</i>']));continue
            if not bb: continue
        if not ab and not bb and not hd: continue
        o.append((a,b))
    return o
NOMS={'12-25':['De la nuit','De l’aurore','Du jour'],'11-02':['1re messe','2e messe','3e messe'],'SJ':['Messe chrismale','Messe du soir']}
DEF={'12-25':3,'11-02':1,'SJ':2}
EX=collections.defaultdict(dict)
for f in glob.glob('../extra/*.gz'):
    b=os.path.basename(f);EX[b[:10]][int(b[11])]=day(f)
def jsaint(y): # la page « propre » du moteur omet la communion du Jeudi saint : on la prend dans la messe entière
    p,m=y['P'][1],y['M'][1];add=[r for r in m if r[1] and r[1][0] in('#Communion','#Postcommunion') and len(r[1])>1]
    i=next((i for i,r in enumerate(p) if '#Pange Lingua' in r[0]),None)
    if i: p[i:]=[r for r in m if r[0] and r[0][0] in('#Communio','#Postcommunio','#Pange Lingua','#Denudatione altaris') and len(r[0])>1]
def coupe(rows): # une cellule qui contient plusieurs titres devient plusieurs parties
    o=[]
    for a,b in rows:
        c=lambda x:[i for i,l in enumerate(x) if l.startswith('#')]
        ia,ib=c(a),c(b)
        if max(len(ia),len(ib))<2 or len(ia)!=len(ib):
            if max(len(ia),len(ib))>1: MULTI[(tuple(a[i] for i in ia),tuple(b[i] for i in ib))]+=1
            o.append((a,b));continue
        ia=[0]+ia[(1 if ia[0]==0 else 0):]+[len(a)];ib=[0]+ib[(1 if ib[0]==0 else 0):]+[len(b)]
        if len(ia)!=len(ib): o.append((a,b));continue
        for k in range(len(ia)-1): o.append((a[ia[k]:ia[k+1]],b[ib[k]:ib[k+1]]))
    return o
MULTI=collections.Counter()
for f in fs:
    D=f[-13:-3];d=day(f);days[D]={};mm=None
    if D in EX:
        kk=D[5:] if D[5:] in NOMS else 'SJ';mm=NOMS[kk];[jsaint(z) for z in EX[D].values()];x0=EX[D][DEF[kk]];d['P'],d['M']=x0['P'],x0['M']
    h=d['P'][0];t=titre(h['t'],D)
    cl=next((v for k,v in KL.items() if h['k'].replace('Dies Octavæ','').strip().startswith(k)),h['k'])
    x=[]
    for a,b in h['x']:
        b=re.sub(r'\s*:.*$','',b)
        if a.startswith('Commemoratio') : x.append(['Mémoire',titre(b,D)+(' (aux laudes)' if 'Laudes' in a else '')])
        elif a=='Tempora': x.append(['Temps',titre(b,D)])
    x=[y for i,y in enumerate(x) if y not in x[:i] and not re.match(r'^(Ad|Ex) ',y[1])]
    if t=='De la férie':
        dt=datetime.date.fromisoformat(D);t=f"{['Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi','Dimanche'][dt.weekday()]} du temps de Noël" if dt.month in(1,12) and dt.day<14 or dt.month==12 else t
    P=sect(d['P'][1],1);Ms=sect(d['M'][1],0)
    it=next((a for a,b in P if a and a[0]=='#Introitus'),None);itf=next((b for a,b in P if a and a[0]=='#Introitus'),None)
    def deb(c):
        if not c: return ''
        for l in c[1:]:
            if not re.fullmatch(r'<i>.*</i>',l):
                w=re.sub(r'^[℣v]\. *','',re.sub('<[^>]+>','',l)).split();s=' '.join(w[:5]);return re.sub(r'([,;:.\s]+(et|in|ad|de|et un|un|une|le|la|les|du|des|en|à|est|que|qui)?)+$','',re.split(r'(?<=\w{3})[:;.!]',s)[0])
        return ''
    cal[D]=[t,h['t'],C2.get(h['c'],h['c']),cl,x,deb(it),deb(itf)]
    days[D]['P']=P;days[D]['M']=Ms
    if mm:
        cal[D].append([DEF[kk],mm])
        for i,y in EX[D].items(): days[D][f'P{i}']=sect(y['P'][1],1);days[D][f'M{i}']=sect(y['M'][1],0)
    for k in H:
        days[D][k]=sect(d[k][1],0)
        ht=d[k][0]['t']
        if k in('Vespera','Completorium') and ht!=h['t']: days[D].setdefault('t',{})[k]=titre(ht,D)
    for k,v in days[D].items():
        if k=='t': continue
        for a,b in v:
            for l in a+b: use[l].add(D[:7])
com=[l for l,s in use.items() if len(s)>2];ci={l:i for i,l in enumerate(com)}
for f in glob.glob(S+'data/*'): os.remove(f)
w=lambda n,o:open(S+'data/'+n,'w',encoding='utf8').write(json.dumps(o,ensure_ascii=False,separators=(',',':')))
w('commun.json',com);n=len(com)
mois=sorted({d[:7] for d in days})
for m in mois:
    L=[];li={};CC=[];cid={}
    def lid(l):
        if l in ci: return ci[l]
        if l not in li: li[l]=n+len(L);L.append(l)
        return li[l]
    def cel(p):
        k=json.dumps(p,ensure_ascii=False)
        if k not in cid: cid[k]=len(CC);CC.append([[lid(l) for l in p[0]],[lid(l) for l in p[1]]])
        return cid[k]
    J={}
    for d in days:
        if d[:7]==m: J[d[8:]]={k:(v if k=='t' else [cel(p) for p in v]) for k,v in days[d].items()}
    w(m+'.json',{'L':L,'C':CC,'J':J})
w('calendrier.json',cal)
shutil.copy('prieres.json',S+'data/prieres.json')
tot=sum(os.path.getsize(x) for x in glob.glob(S+'data/*'))
print(len(days),'jours',len(mois),'mois; commun',n,'total Mo',round(tot/1e6,2))
print('titres multiples inégaux',sum(MULTI.values()),MULTI.most_common(6));print('titres sans français',len(NT));print('\n'.join(sorted(NT)))
import hashlib
hs=hashlib.sha1()
for f in sorted(glob.glob(S+'**/*',recursive=True)):
    if os.path.isfile(f) and not f.endswith(('sw.js','sw.src.js')): hs.update(open(f,'rb').read())
base=['./','app.css','app.js','vigne.svg','manifest.webmanifest','data/commun.json','data/calendrier.json','data/prieres.json']+[os.path.relpath(f,S) for f in sorted(glob.glob(S+'fonts/*')+glob.glob(S+'icones/*'))]
open('../site/sw.js','w').write(open(S+'sw.src.js').read().replace('@@V@@',hs.hexdigest()[:10]).replace('@@BASE@@',json.dumps(base)))
