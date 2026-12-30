import json,re,os,shutil,sys
sys.path.insert(0,'.')
import vies1962 as V
from resumes import R; from resumes2 import R2
R={**R,**R2}
D=json.load(open('vies1962.json'));I62=json.load(open('img62.json'));C=json.load(open('credits.json'));AU=json.load(open('auteurs.json'))
WPS='/home/claude/images/wps/';W={f[:-5] for f in os.listdir(WPS)}
OF=json.load(open('/home/claude/ofcal.json'))
def typo(t): return re.sub(r' ([;:!?»])','\u00a0\\1',t.replace('« ','«\u00a0'))
# ---------- 1. textes du bréviaire
def texte(f):
    H=V.H;L=[]
    if f=='05-27o': L=[V.lis('Sancti/'+f,'Lectio%d'%n,H) for n in(2,3)]
    elif f=='09-26': L=[V.lis('Sancti/'+f,'Lectio%d'%n,H) for n in(2,3)]
    elif f=='08-24': L=[V.lis('Sancti/'+f,'Lectio4',H),V.lis('Sancti/'+f,'Lectio5',H),'\n'.join(V.sections('Sancti/'+f,H)['Lectio6_'])]
    elif f=='12-21': L=[V.lis('Sancti/'+f,'Lectio4',H)]
    elif f=='07-18o': L=['\n'.join(V.sections('Sancti/'+f,H)['Lectio93|(rubrica 1888 aut rubrica 1906 aut rubrica divino)'])]
    else:
        for x in D.values():
            if x['f']==f: L=x['L'];break
        if not L:
            L=[V.lis('Sancti/'+f,'Lectio%d'%n,H) for n in(4,5,6)]
            if not all(L): L=[V.lis('Sancti/'+f,'Lectio94',H) or V.lis('Sancti/'+f,'Lectio93',H)]
    assert L and all(L),f
    out=[]
    for t in L:
        P=[]
        for l in t.split('\n'):
            l=l.strip()
            if not l or l[0]=='!' or l.startswith(('Sermon de','Du livre','Légende de','Homélie','Des Actes','Commencement')) and len(l)<110: continue
            l=re.sub(r'&teDeum|\{[^}]*\}|\([^)]*rubric[^)]*\)','',l).replace('+','').strip()
            P.append(l)
        out.append(' '.join(P))
    return out
# ---------- 2. noms de 1962
NOMS={'01-00':'Le Saint Nom de Jésus','01-01':'Octave de la Nativité','01-06':'L’Épiphanie du Seigneur','01-13':'Le Baptême de Notre Seigneur','02-02':'La Purification de la Sainte Vierge','02-11':'Notre-Dame de Lourdes','02-12':'Les sept saints Fondateurs des Servites de Marie','02-15':'Saints Faustin et Jovite, martyrs','02-22':'La Chaire de saint Pierre','01-25r':'La Conversion de saint Paul','03-10':'Les quarante saints Martyrs de Sébaste','03-19':'Saint Joseph, époux de la Sainte Vierge','03-25':'L’Annonciation de la Sainte Vierge','05-01r':'Saint Joseph artisan','05-03r':'Saints Alexandre, Évence et Théodule, martyrs, et saint Juvénal, évêque','05-11r':'Saints Philippe et Jacques, apôtres','05-12':'Saints Nérée, Achille et Pancrace et sainte Domitille, martyrs','05-31':'La Sainte Vierge Marie, Reine','06-04':'Saint François Caracciolo, confesseur','06-24':'La Nativité de saint Jean-Baptiste','06-29':'Saints Pierre et Paul, apôtres','06-30':'Commémoraison de saint Paul, apôtre','07-01':'Le Très Précieux Sang de Notre Seigneur Jésus-Christ','07-02':'La Visitation de la Sainte Vierge','07-03r':'Saint Irénée, évêque et martyr','07-10':'Les sept saints Frères et les saintes Rufine et Seconde, martyrs','07-16':'Notre-Dame du Mont-Carmel','07-21r':'Saint Laurent de Brindes, confesseur et docteur de l’Église','07-26':'Sainte Anne, mère de la Sainte Vierge','07-28':'Saints Nazaire et Celse, martyrs, saint Victor, pape et martyr, et saint Innocent, pape','08-01r':'Les sept saints Frères Maccabées, martyrs','08-05':'Dédicace de Notre-Dame-des-Neiges','08-06':'La Transfiguration du Seigneur','08-11':'Saint Tiburce et sainte Suzanne, martyrs','08-13':'Saints Hippolyte et Cassien, martyrs','08-15':'L’Assomption de la Sainte Vierge','08-16':'Saint Joachim, père de la Sainte Vierge','08-22':'Le Cœur immaculé de Marie','08-29':'La Décollation de saint Jean-Baptiste','09-08':'La Nativité de la Sainte Vierge','09-12':'Le Saint Nom de Marie','09-14':'L’Exaltation de la Sainte Croix','09-15':'Notre-Dame des Sept Douleurs','09-17':'Les Stigmates de saint François d’Assise','09-24':'Notre-Dame de la Merci','09-26':'Saint Cyprien et sainte Justine, martyrs','09-29':'Saint Michel archange','10-02':'Les saints Anges gardiens','10-07':'Notre-Dame du Rosaire','10-11':'La Maternité de la Sainte Vierge','11-01':'La Toussaint','11-02':'Commémoration des fidèles défunts','11-08r':'Les quatre saints Couronnés, martyrs','11-09':'Dédicace de l’archibasilique du Latran','11-18r':'Dédicace des basiliques de saint Pierre et de saint Paul','11-21':'La Présentation de la Sainte Vierge','12-05':'Saint Sabas, abbé','12-08':'L’Immaculée Conception de la Sainte Vierge','12-13r':'Sainte Lucie, vierge et martyre','12-25':'La Nativité du Seigneur','12-26':'Saint Étienne, premier martyr','12-27':'Saint Jean, apôtre et évangéliste','12-28r':'Les saints Innocents, martyrs','12-29r':'Saint Thomas Becket, évêque et martyr','12-31r':'Saint Sylvestre Ier, pape et confesseur','06-19o':'Saints Gervais et Protais, martyrs','01-28t':'Sainte Agnès, vierge et martyre (seconde fête)','09-01cc':'Les douze saints Frères, martyrs','07-22':'Sainte Marie-Madeleine, pénitente','07-29cc':'Saints Félix, Simplice, Faustin et Béatrice, martyrs','03-24':'Saint Gabriel archange','10-24':'Saint Raphaël archange'}
FEM='Martine|Prisque|Angèle|Marie-Madeleine|Julienne|Pudentienne|Marie Madeleine'
def nom62(x):
    if x['f'] in NOMS: return NOMS[x['f']]
    n=x['nom'].split(';;')[0].strip()
    n=re.sub(r'^Ste ','Sainte ',n);n=re.sub(r'^Stes ','Saintes ',n);n=re.sub(r'^(Les )?Ss[.,] ','Saints ',n)
    n=re.sub(r'^S\. (?=('+FEM+r')\b)','Sainte ',n);n=re.sub(r'^S\. ','Saint ',n)
    n=n.replace(' S. ',' saint ').replace('de L’Église','de l’Église').replace('Francois','François')
    a,_,b=n.partition(',')
    for w in 'Évêques Évêque Martyrs Martyres Martyre Martyr Confesseurs Confesseur Docteur Vierges Vierge Veuve Abbé Pape Prêtre Roi Reine Empereur Duc Pénitente Archange Apôtres Apôtre Évangéliste Premier Ermite Compagnons Compagnes Fils Protomartyr'.split():
        b=re.sub(r'\b'+w+r'\b',w.lower(),b);
        if w in('Martyrs','Confesseur','Apôtre','Compagnons','Archange','Compagnes','Vierges'): a=re.sub(r' '+w+r'\b',(', ' if w in('Martyrs','Confesseur','Apôtre') else ' ')+w.lower(),a)
    n=a+(','+b if b else '')
    return n.replace('ses compagnes , vierges','ses compagnes, vierges').replace('  ',' ').strip()
# ---------- 3. ce que raconte la vie : 'd:' bréviaire, 'r:' résumé écrit pour l'appli
S62={'01-00':'nomjesus','01-21':'agnes','10-07cc':'serge','01-01':'circoncision','01-05cc':'telesphore','01-06':'epiphanie','01-11cc':'hygin','01-13':'bapteme','01-25r':'paul','02-02':'purification','02-14':'valentin','02-22':'chaire','02-24':'matthias','03-04cc':'lucien','03-19':'joseph','03-24':'gabriel','03-25':'annonciation','04-25':'marc','05-11r':'philippejacques','05-31':'reine','05-31o':'petronille','06-24':'jeanbaptiste','06-29':'pierrepaul','06-30':'paul','07-01':'sang','07-02':'visitation','07-12o':'nabor','07-20o':'marguerite','07-22':'madeleine','07-23cc':'liboire','07-24r':'christine','07-25cc':'christophe','07-26':'annejoachim','07-29cc':'felixsimplice','08-01r':'maccabees','08-06':'transfiguration','08-09cc':'romain','08-10':'laurent','08-14cc':'eusebe','08-15':'assomption','08-16':'annejoachim','08-22':'coeurmarie','08-28cc':'hermes','08-29':'decollation','09-01cc':'douzefreres','09-08':'nativitemarie','09-12':'nommarie','09-15':'douleurs','09-29':'michel','10-02':'gardiens','10-11':'maternite','10-21cc':'ursule','10-24':'raphael','10-28':'simonjude','11-01':'toussaint','11-02':'defunts','11-18r':'basiliques','11-21':'presentation','11-29r':'saturnin','12-04o':'barbe','12-05':'sabas','12-08':'immaculee','12-10o':'melchiade','12-25':'noel','12-26':'etienne','12-27':'jeanevangeliste','12-28r':'innocents'}
F62={'07-03r':'06-28','12-13r':'12-13','12-29r':'12-29','12-31r':'12-31'}
SAUTE=re.compile(r'infra Octavam|^Vigile|^Vigilia|Die Octava')
# ---------- 4. images
FAUX={'08-02','08-09','11-11cc'}|{f for f,i in I62.items() if i in('44.2','71.0','71.2')}
RI={'nomjesus':'c:3.1','ansgar':'A','cristeros':None}
CRED=[]   # crédits
IMG={}    # clé -> chemin
def cred(t):
    if t not in CRED: CRED.append(t)
    return CRED.index(t)
CAL=cred('Gravure de Jacques Callot, 1636 (Rijksmuseum)')
SCH=cred('Gravure de Julius Schnorr von Carolsfeld, 1860')
used=set()
def wiki(k):
    a=k.replace(':','_')
    if a not in W: return None
    f,l=C[k];f=f.replace('_',' ').rsplit('.',1)[0]
    used.add(a)
    li={'Public domain':'domaine public','CC0':'CC0','Copyrighted free use':'usage libre','Attribution':'usage libre avec mention'}.get(l,l)
    au=AU.get(k)
    return [a,cred('Image : Wikimedia Commons, « '+f[:70]+' »'+(', '+au if au else '')+', '+li)]
def callot(i): used.add('c'+i.replace('.','-'));return ['c'+i.replace('.','-'),CAL]
def schnorr(i): used.add(i);return [i,SCH]
IR={'annonciation':'s162','visitation':'s163','noel':'s166','purification':'s168','epiphanie':'s169','innocents':'s172','jeanbaptiste':'s174','bapteme':'s175','transfiguration':'s195','madeleine':'s221','etienne':'s228','paul':'s230','michel':'s239','maternite':'s166','douleurs':'s216','mereeglise':'s226','toussaint':'s238','gabriel':'s162','reine':'s240'}
def image(f=None,r=None):
    if r:
        k='A:'+{'jogues':'jogues'}.get(r,r)
        if k.replace(':','_') in W: return wiki(k)
        if r in IR: return schnorr(IR[r])
        return None
    if f in I62 and f not in FAUX: return callot(I62[f])
    return wiki('B:'+f)
# ---------- 5. assemblage
VIES={}
def vie(c):
    if c in VIES: return c
    if c[0]=='d':
        t=texte(c[2:]);VIES[c]=t
    else: VIES[c]=typo(R[c[2:]]).split('\n')
    return c
F={}   # 1962
KEY=lambda k:(k[:5],)
for k,x in D.items():
    if SAUTE.search(x['nom']) and x['f'] not in('01-13',): continue
    f=x['f']
    c='r:'+S62[f] if f in S62 else 'd:'+F62.get(f,f)
    im=image(f=f) or (image(f=F62[f]) if f in F62 else None) or (image(r=c[2:]) if c[0]=='r' else None)
    F.setdefault(k[:5],[]).append([nom62(x),[vie(c)],im])
O={}
M='''basil_the_great=06-14,05-09;most_holy_name_of_jesus=nomjesus;raymond_of_pen=01-23;hilary=01-14;anthony_of_egypt=01-17;fabian=01-20;sebastian=01-20;agnes=agnes;vincent_of_sar=01-22;francis_de_sales=01-29;conversion=paul;timothy=01-24,02-06;angela=06-01;thomas_aquinas=03-07;john_bosco=01-31;presentation_of_the_lord=purification;blaise=02-03;ansgar=ansgar;agatha=02-05;paul_miki=miki;jerome_emiliani=07-20;josephine=bakhita;scholastica=02-10;our_lady_of_lourdes=02-11;cyril_constantine=07-07;seven_holy=02-12;peter_damian=02-23r;chair=chaire;polycarp=01-26;gregory_of_narek=narek;casimir=03-04;perpetua=03-06;john_of_god=03-08;frances_of_rome=03-09;patrick=03-17;cyril_of_jer=03-18;joseph_spouse=joseph;turibius=turibe;annunciation=annonciation;isidore=04-04;vincent_ferrer=04-05;john_baptist_de=05-15;martin_i_=11-12;anselm=04-21;george=04-23;adalbert=adalbert;fidelis=04-24;mark_=marc;peter_chanel=chanel;louis_grignion=montfort;catherine_of_siena=04-30;pius_v_=05-05;joseph_the_worker=05-01r;athanasius=05-02;philip_and=philippejacques;john_of_avila=avila;nereus=05-12;pancras=05-12;our_lady_of_fatima=fatima;matthias=matthias;john_i_=05-27o;bernardine=05-20;christopher_mag=cristeros;rita=rita;mary_mother_of_the_church=mereeglise;bede=05-27;gregory_vii=05-25;mary_magdalene_de=05-29;philip_neri=05-26;augustine_of_cant=05-28;paul_vi_=paul6;visitation=visitation;justin=04-14;marcellinus=06-02;charles_lwanga=lwanga;boniface=06-05;norbert=06-06;ephrem=06-18;barnabas=06-11;immaculate_heart=coeurmarie;anthony_of_padua=06-13;romuald=02-07;aloysius=06-21;paulinus=06-22;john_fisher=fisher;nativity_of_john=jeanbaptiste;cyril_of_alex=02-09;irenaeus=06-28;peter_and_paul=pierrepaul;first_martyrs=premiers;thomas_apostle=12-21;elizabeth_of_port=07-08;anthony_zacc=07-05;maria_goretti=goretti;augustine_zhao=zhao;benedict=03-21;henry=07-15;camillus=07-18;bonaventure=07-14;our_lady_of_mount=07-16;apollinaris=07-23;lawrence_of_brin=07-21r;mary_magdalene=madeleine;bridget=10-08;sharbel=charbel;james_ap=07-25;joachim=annejoachim;martha=07-29;peter_chrys=12-04;ignatius_of_loyola=07-31;alphonsus=08-02;eusebius=12-16;peter_julian=eymard;john_mary=08-09;dedication_of_the_basilica_of=08-05;transfig=transfiguration;sixtus=08-06cc;cajetan=08-07;dominic=08-04;teresa_benedicta=stein;lawrence_of_rome=laurent;clare=08-12;jane=08-21;pontian=11-19o,08-13;maximilian=kolbe;assumption=assomption;stephen_i_=09-02;john_eudes=08-19;bernard_=08-20;pius_x_=09-03;queenship=reine;rose=08-30;bartholomew=08-24;louis_ix=08-25;joseph_of_cal=08-27;monica=05-04;augustine_of_hippo=08-28;passion=decollation;gregory_i_=03-12;teresa_of_calc=teresa;nativity_of_the_bl=nativitemarie;peter_claver=claver;most_holy_name_of_mary=nommarie;john_chrys=01-27;exaltation=09-14;our_lady_of_sorrows=douleurs;cornelius=09-16;hildegard=hildegarde;robert=05-13;januarius=09-19;andrew_kim=kim;matthew=09-21;pius_francesco=pio;nicholas_of_flue=flue;cosmas=09-27;vincent_de_paul=07-19;wenceslaus=09-28;lawrence_ruiz=ruiz;michael=michel,gabriel,raphael;jerome_of=09-30;therese=10-03;holy_guardian=gardiens;francis_of_assisi=10-04;faustina=faustine;bruno=10-06;our_lady_of_the_rosary=10-07;denis=10-09t;john_leonardi=10-09;john_henry=newman;john_xxiii=jean23;callistus=10-14;teresa_of_jesus=10-15;hedwig=10-16;margaret_mary=10-17;ignatius_of_ant=02-01;luke=10-18;john_de_breb=brebeuf;paul_of_the_cross=04-28;john_paul=jp2;john_of_cap=03-28;anthony_mary_c=10-23r;simon=simonjude;all_saints=toussaint;commemoration=defunts;martin_de_porres=porres;charles_bor=11-04;dedication_of_the_lat=11-09;leo_i=04-11;martin_of_tours=11-11;josaphat=11-14;albert=11-15;margaret_of_scot=06-10;gertrude=11-16;elizabeth_of_hun=11-19;dedication_of_the_basilicas=basiliques;presentation_of_the_bl=presentation;cecilia=11-22;clement=11-23;columban=colomban;andrew_dung=dunglac;catherine_of_alex=11-25;andrew_ap=11-30;francis_xavier=12-03;john_damascene=03-27;nicholas_of_myra=12-06;ambrose=12-07;immaculate_conc=immaculee;juan_diego=diego;our_lady_of_loreto=lorette;damasus=12-11;our_lady_of_guad=guadalupe;lucy=12-13;john_of_the_cross=11-24;peter_canisius=04-27;john_of_kanty=10-20;stephen_the=etienne;john_apostle=jeanevangeliste;holy_innocents=innocents;thomas_becket=12-29;sylvester=12-31'''
M=[a.split('=') for a in M.replace('\n','').split(';')];M.sort(key=lambda t:-len(t[0]))
vus=set();MOB={}
IMF={}  # image par fête de 1962 pour réemploi (r:)
for d,L in F.items():
    for n,c,im in L:
        if im and c[0] not in IMF: IMF[c[0]]=im
RANG={'solennité':'solennité','fête':'fête','mémoire':'mémoire','mémoire facultative':'mémoire facultative'}
def ordin(x,suisse=False):
    p=[b for a,b in M if x['id'].startswith(a)]
    if not p: print('SANS VIE',x['id']);return None
    vus.add(p[0]);cs=[]
    for a in p[0].split(','): cs.append(vie(('d:' if a[0].isdigit() else 'r:')+a))
    im=None
    for c in cs:
        im=im or (image(r=c[2:]) if c[0]=='r' and 'A_'+c[2:] in W else None) or IMF.get(c) or (image(f=c[2:]) if c[0]=='d' else image(r=c[2:]))
    n=x['name'];n=re.sub(r'\s*\([^)]*†[^)]*\)|\s*\(†[^)]*\)','',n).strip();n=n[0].upper()+n[1:]
    return [n,cs,im,x.get('rn') or '']+([1] if suisse else [])
from collections import Counter
def places(cal):
    S={}
    for d,L in OF[cal].items():
        for x in L:
            if x.get('cal')=='ProperOfTime' : continue
            S.setdefault(x['id'],[x,Counter(),[]]);S[x['id']][1][d[5:]]+=1;S[x['id']][2].append(d)
    return S
G=places('general');CH=places('suisse')
G['nicholas_of_flue_hermit']=CH['nicholas_of_flue_hermit']
for i,(x,cn,ds) in G.items():
    if i.startswith('saturday_mem'): continue
    y=ordin(x,i.startswith('nicholas_of_flue'))
    if not y: continue
    if i.startswith(('mary_mother_of_the_church','immaculate_heart')):
        for d in ds: MOB.setdefault(d,[]).append(y)
        continue
    O.setdefault(cn.most_common(1)[0][0],[]).append(y)
if __name__=='__main__':
    O.setdefault('01-01',[]).append(['Sainte Marie, Mère de Dieu',[vie('r:meredieu')],IMF.get('r:maternite') or schnorr('s166'),'solennité'])
    O.setdefault('12-25',[]).append(['Nativité du Seigneur',[vie('r:noel')],schnorr('s166'),'solennité'])
    print('vies',len(VIES),'1962:',len(F),'jours; ordinaire:',len(O),'jours; mobiles',{k:[a[0][:30] for a in v] for k,v in list(MOB.items())[:3]})
    print('résumés inutilisés',[k for k in R if 'r:'+k not in VIES])
    print('sans image 62',[(d,n[:28]) for d,L in F.items() for n,c,i in L if not i])
    print('sans image ord',[(d,y[0][:28]) for d,L in O.items() for y in L if not y[2]])
    json.dump(dict(F=F,O=O,MOB=MOB,VIES=VIES,CRED=CRED,used=sorted(used)),open('saints_brut.json','w'),ensure_ascii=False)
    print(len(json.dumps(VIES,ensure_ascii=False).encode()),len(used),len(CRED))
    for d in F: print(d,' ; '.join(n for n,_,_ in F[d]))
