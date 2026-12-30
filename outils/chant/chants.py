import json,re,os,unicodedata,datetime,sys,html
sys.path.insert(0,'/home/claude/chant')
from repertoire import R,MES,KY,SA,AG,GL,CR
D='/home/claude/depot/missel/data/'
C={x['id']:x for x in json.load(open('/home/claude/chant/chants.json'))}
CAL=json.load(open(D+'calendrier.json'));COM=json.load(open(D+'commun.json'));MO={}
def nettoie(g):
    g=g.replace('\r\n','\n').replace('<v>\\greheightstar</v>','*').replace('(z0::c3)','(::) (c3)').replace('<i>The</i>() <i>Choir</i>() <i>repeats :</i>()','<i>On</i>() <i>reprend :</i>()').replace('<sc>','').replace('</sc>','')
    g=re.sub(r'\(\s*[Zz][-+0]?\s*\)','',g);g=re.sub(r'<v>[^<]*</v>|<alt>[^<]*</alt>','',g);g=re.sub(r'\[[^\]]*\]','',g).replace('{!ix}','');g=re.sub(r'([A-Za-z])-\(',r'\1(',g)
    g=g.replace('c{\'æ}litum','cǽlitum');g=re.sub(r"\{<sp>'(ae|æ)</sp>\}|<sp>'(ae|æ)</sp>",'ǽ',g);g=re.sub(r"<sp>'(oe|œ)</sp>",'œ́',g)
    return re.sub(r'[ \t]*\n[ \t]*',' ',re.sub(r'%[^\n]*','',g)).strip()
def gabc(i):
    f=f'/home/claude/chant/jgabc/gabc/{i}.gabc'
    if os.path.exists(f) and not C.get(str(i),{}).get('gabc_verses'):
        t=open(f,encoding='utf8').read();return nettoie(t.split('%%',1)[1])
    g=json.loads(C[str(i)]['gabc'])
    if isinstance(g,list): g=' '.join(x[1] for x in g if x[0]=='gabc')
    return nettoie(g)
def mode(i):
    m=C.get(str(i),{}).get('mode') or '';return m if re.match(r'[1-8]$',m) else ''
def norme(t):
    t=re.sub(r'<[^>]*>','',t).lower();t=unicodedata.normalize('NFD',t);t=''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'[^a-z ]','',t.replace('æ','ae').replace('œ','oe').replace('ǽ','ae').replace('j','i').replace('v','u').replace('-',' ')).replace('  ',' ').strip()
def paroles(g):
    t=re.sub(r'<i>[^<]*</i>|<sp>[^<]*</sp>','',g.split('(::)')[0]);t=re.sub(r'\([^)]*\)','',t);return norme(t)
MOTS=lambda t:norme(t).split()
def partie(d,titre,cle='P'):
    m=MO.setdefault(d[:7],json.load(open(D+d[:7]+'.json')));j=m['J'][d[8:]]
    li=lambda i: COM[i] if i<len(COM) else m['L'][i-len(COM)]
    k=cle if cle in j else cle+str(CAL[d][7][0] if len(CAL[d])>7 and CAL[d][7] else 1)
    for c in j[k]:
        la,fr=[[li(i) for i in x] for x in m['C'][c]]
        if (la and la[0]==titre) or (fr and fr[0]==titre): return la,fr
    return None,None
prop=lambda L:[x for x in L if x[0]!='#' and not re.match(r'<i>[^<]*</i>\.?$',x.strip()) and not re.search('Glória Patri|Gloire au Père|Sicut erat|Comme il était',x)]
IDX={}
for p in('in','co'):
    IDX[p]=[]
    for x in C.values():
        if x['office-part']==p and re.match('Solesmes',x['version'] or '') and any(s[0] in('2','3','1','4','5') for s in x['src']):
            try: IDX[p].append((paroles(gabc(x['id'])),x['id']))
            except Exception as e: pass
print({k:len(v) for k,v in IDX.items()})
def trouve(p,la):
    L=prop(la)
    if not L: return None
    vise=' '.join(MOTS(' '.join(L[:1]))) if p=='in' else ' '.join(MOTS(' '.join(L)))
    vise=re.sub(r' (alleluia ?)+$','',vise);best=None
    for t,i in IDX[p]:
        a=t.replace(' ','');b=vise.replace(' ','')
        a=re.sub(r'(alleluia)+$','',a);n=0
        for u,v in zip(a,b):
            if u!=v: break
            n+=1
        r=n/max(1,min(len(a),len(b)));r2=n/max(1,max(len(a),len(b)))
        if best is None or (r2,r)>best[:2]: best=(r2,r,i)
    if best[0]<.8:   # deuxième avis : proportion de mots communs
        B=set(vise.split());sc=sorted(((len(B&set(t.split()))/max(1,len(B|set(t.split()))),i) for t,i in IDX[p]),reverse=True)[0]
        if sc[0]>best[0]: best=(sc[0],sc[0],sc[1])
    return best
def typo(t): return re.sub(r' ([;:!?»])','\u00a0\\1',t.replace('« ','«\u00a0'))
def court(o):
    t=re.split(r'[,:;.]',o)[0].split()
    if len(t)<2: t=o.split()[:4]
    t=[re.sub(r'[*+†]','',x) for x in t[:6]]
    while len(t)>2 and t[-1].lower() in('et','in','de','ad','cum','ex','a','ab','qui','quæ','super','pro'): t.pop()
    return re.sub(r'[,:;.]+$','',' '.join(x for x in t if x))
ch={}  # id -> [titre, genre, mode, niveau, gabc, strophes, traduction]
def net(t): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]*>','',t))).replace(' *','').strip()
def ajoute(i,t,ge,niv,tr):
    i=str(i)
    if i not in ch:
        v=C.get(i,{}).get('gabc_verses');v=nettoie(v) if v else None
        tr=typo(tr);ch[i]=[t,ge,mode(i),niv,gabc(i).split(' 2. Et(f) ma(h)ne')[0] if i=='3031' else gabc(i),v,tr]
    return i
for i,(t,ge,n,tr) in R.items():
    if tr=='#Séquence': 
        la,fr=partie('2027-11-02','#Séquence');tr=' '.join(net(x) for x in prop(fr or [])) or ''
        if not tr: print('trad manquante',t)
    ajoute(i,t,ge,n,tr)
la,gl=partie('2027-01-17','#Gloria','M');la,cr=partie('2027-01-17','#Credo','M')
T={'Kyrie':KY,'Sanctus':SA,'Agnus':AG,'Gloria':' '.join(net(x) for x in prop(gl or [])),'Credo':' '.join(net(x) for x in prop(cr or []))}
print('Gloria',T['Gloria'][:90],len(T['Gloria']),'| Credo',T['Credo'][:60],len(T['Credo']))
KID={'I':(1143,2980,300,2977),'IV':(1061,2978,2518,264),'VIII':(1184,961,1384,2760),'IX':(2976,2771,587,707),'XI':(2982,303,1106,1243),'XVI':(545,None,2990,1336),'XVII':(272,None,871,1137),'XVIII':(2522,None,298,2412)}
K={}
for m,ids in KID.items():
    for p,i in zip(('Kyrie','Gloria','Sanctus','Agnus'),ids):
        if i: K[p[0]+m]=ajoute(i,f"{p}{' Dei' if p=='Agnus' else ' in excelsis' if p=='Gloria' else ''}, {MES[m][0].split(',')[0].replace('Messe','messe')}",'Ordinaire de la messe, '+MES[m][0].split(', ',1)[1],MES[m][1]+(p=='Gloria'),T[p])
K['C1']=ajoute(344,'Credo I','Ordinaire de la messe',2,T['Credo']);K['C3']=ajoute(749,'Credo III','Ordinaire de la messe',1,T['Credo'])
# ---------- le chant de chaque jour
def paques(a):
    g=a%19;c=a//100;h=(c-c//4-(8*c+13)//25+19*g+15)%30;i=h-(h//28)*(1-(29//(h+1))*((21-g)//11));j=(a+a//4+i+2-c+c//4)%7;l=i-j;m=3+(l+40)//44;return datetime.date(a,m,l+28-31*(m//4))
def saison(d):
    a=d.year;p=paques(a);n=datetime.date(a,12,25);av=n-datetime.timedelta(days=(n.weekday()+1)%7 or 7)-datetime.timedelta(21)
    if d>=n or d<datetime.date(a,1,14): return 'noel'
    if d>=av: return 'avent'
    k=(d-p).days
    if k<-63: return 'epi'
    if k<-46: return 'sept'
    if k<-14: return 'careme'
    if k<0: return 'passion'
    if k<49: return 'paques'
    if k<56: return 'pentecote'
    return 'temps'
ROT={
'lun':{'avent':['KXVII','SXVII','AXVII'],'noel':['KIV','SIV','AIV','GIV'],'epi':['KXI','SXI','AXI','GXI'],'sept':['KXI','SXI','AXI'],'careme':['KXVII','SXVII','AXVII'],'passion':['KXVIII','SXVIII','AXVIII'],'paques':['KI','GI','SI','AI'],'pentecote':['KI'],'temps':['KXI','SXI','AXI','GXI','C3','KVIII','SVIII','AVIII','GVIII','KXVI','SXVI','AXVI','KIV','SIV','AIV','C1','KIX','SIX','AIX','GIX']},
'mar':{'avent':[2134,7426,2719],'noel':[7660,3039,2628,2486],'epi':[1843,2089,2923],'sept':[1843,497],'careme':[3021,1843,3038],'passion':[2120],'paques':[3031,1086,958,2230],'pentecote':[2923],'temps':[1843,2923,2089,497,2305,2539,517]},
'jeu':{'*':[3020,2176,3034,1310,2441,3037,3025,1911,1013],'noel':[3020,2176],'passion':[1013,1310]},
'ven':{'avent':[2719,2134],'noel':[2628,3039],'epi':[1911,1128],'sept':[3038],'careme':[2163,3038,3021],'passion':[2120,1128,873],'paques':[2230,1086,3031],'pentecote':[68],'temps':[1911,2163,2120,2089,1128]},
'sam':{'avent':[1851,2238],'noel':[1851,2238],'epi':[1851,2238,2232],'sept':[2153,2602],'careme':[2153,2602],'passion':[2163,2602],'paques':[2290,1976],'pentecote':[1976],'temps':[2435,2232,2064,1860,2715,3027,2922]}}
NOMJ=['Introït de la messe du jour','Communion de la messe de dimanche','Ordinaire de la messe','Hymne ou chant du temps','Chant au Saint-Sacrement','Pénitence et Passion','Chant à la Sainte Vierge','Chant de la saison']
SPEC={}
for a in(2027,2028):
    p=paques(a);SPEC.update({(p-datetime.timedelta(3)).isoformat():(873,5),(p-datetime.timedelta(2)).isoformat():(1128,5),(p-datetime.timedelta(1)).isoformat():(2163,5),f'{a}-11-03':(1198,7),f'{a}-12-27':(2486,7),f'{a}-03-16':(2235,3),f'{a}-03-20' if a==2027 else f'{a}-03-21':(2235,3)})
SPEC['2026-12-27']=(2486,7)
J={};faible=[];n=0;compte={}
for ds,v in CAL.items():
    d=datetime.date.fromisoformat(ds);w=d.weekday();s=saison(d);r=None
    fete=v[3] in('1re classe','2e classe') and not re.search('semaine|Vigile|Cendres|Rogations|octave|Octave|saint$|Saint$|Quatre-Temps|jour dans',v[0])
    if ds in SPEC: r=[str(SPEC[ds][0]),SPEC[ds][1]]
    elif w==6 or fete:
        la,fr=partie(ds,'#Introitus')
        if la and prop(la):
            q=trouve('in',la)
            if q[0]>=.55:
                t=' '.join(prop(la)[0].replace('<b>','').replace('</b>','').split()[:4]);t=re.sub(r'[,:;.*]+$','',net(t));o=net(prop(la)[0]);tt=court(o)
                r=[ajoute(q[2],tt,'Introït',2,' '.join(net(x) for x in prop(fr)[:2])),0]
                if q[0]<.8: faible.append((ds,v[0][:30],q,o[:50],ch[q[2]][4][:60]))
            else: faible.append((ds,'REFUS',v[0][:30],q[0]))
    if not r and w==2:
        x=(d-datetime.timedelta(3)).isoformat()
        if x in CAL:
            la,fr=partie(x,'#Communio')
            if la and prop(la):
                q=trouve('co',la)
                if q[0]>=.55:
                    o=net(prop(la)[0]);tt=court(o);r=[ajoute(q[2],tt,'Communion',2,' '.join(net(y) for y in prop(fr))),1]
                    if q[0]<.8: faible.append((x,'co',v[0][:30],q,o[:50],ch[q[2]][4][:60]))
                else: faible.append((x,'co REFUS',v[0][:30],q[0],net(prop(la)[0])[:40]))
    if not r:
        cle={0:'lun',1:'mar',2:'mar',3:'jeu',4:'ven',5:'sam',6:'mar'}[w];T0=ROT[cle];L=T0.get(s) or T0.get('*');sem=(d-datetime.date(2026,12,28)).days//7
        x=L[(sem+(2 if w==2 else 0))%len(L)];i=K[x] if isinstance(x,str) else str(x);r=[i,{0:2,1:3,2:3,3:4,4:5 if s in('careme','passion','sept','temps') else 7,5:6,6:7}[w]]
    J[ds]=r;compte[r[0]]=compte.get(r[0],0)+1
print(len(ch),'chants',len(faible),'faibles');[print(x) for x in faible[:40]]
manq=[i for i in ch if i not in compte];print('jamais proposés',[(i,ch[i][0]) for i in manq])
G=[('Pour commencer',[i for i in ch if ch[i][3]==1]),]
json.dump(dict(c=ch,j=J,n=NOMJ),open(D+'chants.json','w'),ensure_ascii=False,separators=(',',':'));print(os.path.getsize(D+'chants.json')//1024,'Ko')
bad=[(i,c[0],re.findall(r'<v>.*?</v>|<sp>.*?</sp>|\\\w+|\{[^}]*\}',c[4]+(c[5] or ''))[:3]) for i,c in ch.items() if re.search(r'<v>|<sp>(?![VRA]/)|\\|\{',c[4]+(c[5] or ''))];print(bad[:12]);print([(i,c[0],c[2]) for i,c in ch.items() if not c[2] or not c[6]][:20])
