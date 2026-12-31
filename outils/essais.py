import json,re
from playwright.sync_api import sync_playwright
U='http://localhost:8123/index.html';ok=[]
def T(n,c): ok.append(c);print('OK ' if c else 'ÉCHEC',n)
AELF={'informations':{'ligne1':'Jour d’essai','couleur':'blanc'},'messes':[{'nom':'Messe du jour','lectures':[{'type':'lecture_1','titre':'« Titre »','contenu':'<p>Texte <script>window.X=1</script><img src=x onerror="window.X=1"> lu</p>','ref':'1 Jn 2','intro_lue':'Lecture'},{'type':'psaume','refrain_psalmique':'<p>Refrain</p>','contenu':'<p>Ps</p>','ref':'Ps 95'},{'type':'evangile','contenu':'<p>Év</p>','ref':'Lc 2'}]}]}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);c=b.new_context(viewport={'width':360,'height':740},is_mobile=True,has_touch=True,locale='fr-FR',timezone_id='Europe/Zurich',accept_downloads=True)
    g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));aelf={'on':True}
    c.route('https://api.aelf.org/**',lambda r:r.fulfill(json=AELF,headers={'access-control-allow-origin':'*'}) if aelf['on'] else r.abort())
    g.goto(U);g.wait_for_selector('.heures')
    IL=json.load(open('../data/lectures.json'))
    H=['jour','chant','repertoire','exercice-neumes','exercice-notes']+['lecon-%d'%i for i in range(1,15)]+['saint','saint-62','saint-vi','messe','offices','lecture','lectures','prieres','carnet']+['lectures-'+t['id'] for t in IL['themes']]+[f"lecture-{t['id']}.{i}" for t in IL['themes'] for i in (0,len(t['l'])//2,len(t['l'])-1)]+['office-'+x for x in 'Matutinum Laudes Prima Tertia Sexta Nona Vespera Completorium'.split()]+['priere-'+x['id'] for x in json.load(open('../data/prieres.json'))]
    large=[];vide=[]
    for h in H:
        g.evaluate(f"location.hash='{h}'");g.wait_for_timeout(120)
        if g.evaluate('document.documentElement.scrollWidth')>360: large.append(h)
        if 'indisponibles' in g.inner_text('main') or len(g.inner_text('main'))<60: vide.append(h)
    T(f'{len(H)} pages s’ouvrent',not vide);T('rien ne dépasse à 360 px '+str(large),not large)
    g.evaluate("location.hash='office-Laudes'");g.wait_for_selector('[data-heure]');g.click('[data-heure]');g.evaluate("location.hash='jour'");g.wait_for_selector('.heures')
    T('Laudes marquées dans Aujourd’hui',g.locator('.heures a.fait').all_inner_texts()==['Laudes'])
    g.click('[data-note=m]');g.click('[data-note=c]');g.evaluate("location.hash='carnet'");g.wait_for_selector('.mois')
    T('confession datée d’aujourd’hui','aujourd’hui' in g.inner_text('.sous'))
    g.reload();g.wait_for_selector('.mois');T('le carnet survit au redémarrage','1 office, 1 messe' in g.inner_text('main'))
    g.evaluate("Object.defineProperty(navigator,'canShare',{value:()=>false})")
    with g.expect_download() as dl: g.click('[data-sauve]')
    dl.value.save_as('/tmp/copie.json');g.evaluate("localStorage.removeItem('missel.carnet')");g.reload();g.wait_for_selector('.mois')
    T('carnet vidé','0 office' in g.inner_text('main'));g.set_input_files('#reprise','/tmp/copie.json');g.wait_for_timeout(300)
    T('copie reprise','1 office, 1 messe' in g.inner_text('main'))
    open('/tmp/faux.json','w').write('{"a":1}');g.set_input_files('#reprise','/tmp/faux.json');g.wait_for_timeout(300);T('mauvais fichier refusé, carnet intact','1 office, 1 messe' in g.inner_text('main'))
    # oraison et objectifs
    g.evaluate("location.hash='jour'");g.wait_for_selector('[data-note=r]');g.click('[data-note=r]');g.evaluate("location.hash='carnet'");g.wait_for_selector('.mois');T('oraison notée dans le carnet','1 oraison' in g.inner_text('main') and g.locator('.mois .ajd svg').count()==3)
    g.click('[data-v=buts]');g.wait_for_selector('.but');T('objectif d’oraison : chaque jour','Chaque jour' in g.inner_text('.but >> nth=0') and '1 jour sur 7' in g.inner_text('.but >> nth=0'))
    g.click('[data-but=r][data-d="-1"]');g.wait_for_timeout(150);T('objectif modifiable','6 fois par semaine' in g.inner_text('.but >> nth=0') and g.locator('[data-but=r][data-d="1"]').is_enabled())
    g.click('[data-fait=r].ajd');g.wait_for_timeout(150);T('jour décoché','0 jour sur 6' in g.inner_text('.but >> nth=0'));g.click('[data-fait=r].ajd');g.wait_for_timeout(150)
    g.reload();g.wait_for_selector('.but');T('objectifs gardés au redémarrage','6 fois par semaine' in g.inner_text('.but >> nth=0') and '1 jour sur 6' in g.inner_text('.but >> nth=0'))
    g.evaluate("Object.defineProperty(navigator,'canShare',{value:()=>false})")
    with g.expect_download() as dl: g.click('[data-sauve]')
    dl.value.save_as('/tmp/copie2.json');g.evaluate("localStorage.clear()");g.reload();g.wait_for_selector('.mois');g.set_input_files('#reprise','/tmp/copie2.json');g.wait_for_timeout(300);T('oraison reprise avec la copie','1 oraison' in g.inner_text('main'));g.click('[data-v=buts]');g.wait_for_selector('.but');T('objectifs repris avec la copie','6 fois par semaine' in g.inner_text('.but >> nth=0'))
    T('objectifs : rien ne dépasse',g.evaluate('document.documentElement.scrollWidth')<=360);g.click('[data-voir].ajd');g.wait_for_selector('.mois');T('offices : ouvre le jour',g.locator('[data-coche]').count()==8)
    g.evaluate("location.hash='messe'");g.wait_for_selector('[data-v=vi]');g.click('[data-v=vi]');g.wait_for_selector('#aelf h2')
    T('Paul VI : 3 lectures',g.locator('#aelf h2').count()==3);T('contenu AELF filtré',g.evaluate('window.X===undefined') and g.locator('#aelf img,#aelf script').count()==0)
    aelf['on']=False;g.reload();g.wait_for_selector('#aelf h2');T('Paul VI relu sans réseau',True)
    g.click('[data-jour="1"]');g.wait_for_timeout(500);T('Paul VI jamais chargé : message clair','réseau' in g.inner_text('#aelf') or g.locator('#aelf h2').count()==3)
    g.click('[data-v="1962"]');g.wait_for_selector('.txt');g.fill('#date','2027-12-25');g.wait_for_selector('[data-messe]')
    T('Noël : 3 messes',g.locator('[data-messe]').count()==3);g.click('[data-messe="1"]');g.wait_for_timeout(300);T('messe de la nuit','Dóminus dixit ad me' in g.inner_text('.txt'))
    g.click('[data-v=entiere]');g.wait_for_selector('#gestes');n1=len(g.inner_text('.txt'));g.click('#gestes');g.wait_for_timeout(300);T('gestes masqués',len(g.inner_text('.txt'))<n1)
    g.fill('#date','2031-01-01');g.wait_for_selector('[data-auj]');T('hors calendrier : message','Pas encore' in g.inner_text('h1'));g.click('[data-auj]');g.wait_for_timeout(300)
    g.evaluate("location.hash='carnet'");g.wait_for_selector('.taille');g.click('[data-taille=".1"]');T('texte agrandi',g.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--t')").strip()=='1.1')
    # lecture quotidienne
    g.evaluate("location.hash='lecture'");g.wait_for_selector('.lect');ATT={'2027-01-04':('Catéchisme de saint Pie X',1),'2027-01-05':('Théologie',1),'2027-01-06':('Pères de l’Église',49),'2027-01-13':('Philosophie chrétienne',1),'2027-01-07':('Textes du magistère',1),'2027-01-08':('Vie spirituelle',None),'2027-01-09':('La Sainte Vierge',1),'2027-01-10':('Liturgie et sacrements',1),'2027-11-28':('L’Avent',0),'2027-12-19':('L’Avent',3),'2027-12-26':('Liturgie et sacrements',None),'2028-12-24':('L’Avent',7)}
    mal=[]
    for j,(nom,i) in ATT.items():
        g.fill('#date',j);g.wait_for_timeout(250);th=next(t for t in IL['themes'] if t['nom']==nom);h1=g.inner_text('h1').replace('\xa0',' ')
        if g.inner_text('.theme')!=nom or (i is not None and h1!=th['l'][i][0].replace('\xa0',' ')) or len(g.inner_text('.lect'))<500: mal.append((j,nom,h1))
    T('lecture du bon thème chaque jour '+str(mal),not mal)
    # Pères de l'Église : une fois par semaine, et aucune autre lecture n'est sautée
    AJ=open('../app.js').read();CODE=''.join(re.findall(r'^const (?:iso|lire) = .*\n',AJ,re.M))+AJ[AJ.index('const ORDRE'):AJ.index('const auteur')]
    r=g.evaluate('''async()=>{'''+CODE+'''const I=await(await fetch('data/lectures.json')).json(),av={...I,themes:I.themes.filter(t=>t.id!=='peres')},S={},P=[],E=[];
      for(let d=new Date(2026,11,1);d<new Date(2029,0,1);d.setDate(d.getDate()+1)){const j=iso(d),[t,i]=lectureDu(j,I);
        if(j<'2027-01-04'){if(lectureDu(j,av)+''!==t+','+i)E.push(j);continue}
        if(t==='peres'){P.push([j,i]);continue} if(t==='avent')continue;
        const T=I.themes.find(x=>x.id===t),r=T.ordre?T.ordre.indexOf(i):i; if(t!=='liturgie'&&S[t]!==undefined&&r!==(S[t]+1)%T.l.length)E.push(j+t); S[t]=r}
      return {E,n:P.length,u:new Set(P.map(x=>x[1])).size,j:new Set(P.map(x=>lire(x[0]).getDay())).size,s:P.every((x,n)=>Math.floor(ecart(x[0],LUNDI0)/7)===n+1)}}''')
    T('Pères de l’Église : une fois par semaine, rien de sauté '+str(r),r=={'E':[],'n':104,'u':104,'j':6,'s':True})
    PE=json.load(open('../data/lecture-peres.json'));T('Pères de l’Église : 107 textes, tous avec source',len(PE)==107 and all(x['o'] in IL['oeuvres'] and 150<sum(len(p.split()) for p in x['p'])<680 for x in PE))
    g.evaluate("location.hash='lectures-peres'");g.wait_for_selector('.titres');T('liste des Pères',g.locator('.titres a').count()==107);g.locator('.titres a').last.click();g.wait_for_selector('.lect');T('lecture d’un Père : tradition et source',"Tradition latine" in g.inner_text('main') and 'Divinum Officium' in g.inner_text('.src'))
    g.evaluate("location.hash='jour'");g.wait_for_selector('.heures');T('lecture du jour dans Aujourd’hui',g.locator('a[href="#lecture"] small').count()==1)
    g.evaluate("location.hash='lecture'");g.wait_for_selector('.lect');g.click('[data-note=l]');g.wait_for_timeout(200);T('lecture notée',g.inner_text('[data-note=l]')=='Lecture faite')
    g.evaluate("location.hash='lectures-theologie'");g.wait_for_selector('.titres');g.click('.titres a');g.wait_for_selector('.lect');T('lecture ouverte depuis la liste',g.inner_text('.retour')=='Théologie')
    g.evaluate("location.hash='lecture-n.importe'");g.wait_for_timeout(300);T('mauvaise adresse de lecture sans erreur',len(g.inner_text('main'))>60)
    # saint du jour : toute l'année 2028 (bissextile) dans les deux calendriers, puis quelques dates connues
    import datetime
    S=json.load(open('../data/saints.json'));I=json.load(open('../data/images.json'));mal=[];casse=[]
    g.evaluate("location.hash='saint-62'");g.wait_for_selector('.choix')
    KN=[('2027-01-21','62','Sainte Agnès'),('2027-12-31','62','Saint Sylvestre Ier'),('2027-02-08','vi','Saint Jérôme Émilien'),('2027-09-25','vi','Saint Nicolas de Flüe'),('2027-02-24','62','Saint Matthias'),('2028-02-25','62','Saint Matthias'),('2028-02-24','62','Pas de saint fêté ce jour'),('2027-01-03','62','Le Saint Nom de Jésus'),('2027-05-17','vi','Bienheureuse Vierge Marie'),('2026-12-30','62','Pas de saint fêté ce jour')]
    for j,f,n in KN:
        g.click(f'[data-reg=saint][data-v="{f}"]');g.fill('#date',j);g.wait_for_timeout(200)
        if g.inner_text('main h1')!=n: mal.append((j,f,g.inner_text('main h1')))
        if not g.evaluate("[...document.querySelectorAll('.pl img')].every(i=>i.complete&&i.naturalWidth>0)"): g.wait_for_timeout(500);casse+=[j] if not g.evaluate("[...document.querySelectorAll('.pl img')].every(i=>i.complete&&i.naturalWidth>0)") else []
    T('saint du bon jour '+str(mal),not mal);T('images affichées '+str(casse),not casse)
    fich=set(x[:-5] for x in __import__('os').listdir('../images'));T('chaque image citée existe',fich==set(I['i']) and set(I['m'].values())|set(I['v'].values())<=fich and all(x[2] in fich for D in (S['f'],S['o'],S['mo'],S['mf']) for L in D.values() for x in L if x[2]) and set(S['s'].values())<=fich)
    T('chaque saint a une vie',all(S['v'].get(v) for D in (S['f'],S['o'],S['mo'],S['mf']) for L in D.values() for x in L for v in x[1]))
    d=datetime.date(2028,1,1);vides=[]
    while d.year==2028:
        k=d.isoformat()
        for f in ('62','vi'):
            if g.get_attribute(f'[data-reg=saint][data-v="{f}"]','aria-pressed')!='true': g.click(f'[data-reg=saint][data-v="{f}"]');g.wait_for_timeout(120)
            r=g.evaluate("([j,f])=>{const i=document.querySelector('#date');i.value=j;i.dispatchEvent(new Event('change',{bubbles:true}));return new Promise(r=>setTimeout(()=>r(document.querySelector('main').innerText.length+(document.documentElement.scrollWidth>360?-1e6:0)),25))}",[k,f])
            if r<250: vides.append((k,f,r))
        d+=datetime.timedelta(1)
    T('un an de saints sans page vide '+str(vides[:5]),not vides)
    g.evaluate("location.hash='jour'");g.wait_for_selector('.heures');T('deux saints dans Aujourd’hui',g.locator('.vign li').count()==2)
    g.evaluate("location.hash='messe'");g.wait_for_selector('.pl');g.evaluate("location.hash='office-Prima'");g.wait_for_selector('.pl.haut');T('images à la messe et aux offices',True)
    # chant grégorien
    DC=json.load(open('../data/chants.json'));cal=json.load(open('../data/calendrier.json'))
    T('un chant pour chaque jour du calendrier',set(DC['j'])==set(cal) and all(i in DC['c'] for i,_ in DC['j'].values()))
    g.evaluate("location.hash='chant'");g.wait_for_selector('.grande svg');g.fill('#date','2027-01-17');g.wait_for_function("document.querySelector('h1').textContent.startsWith('Omnis terra')&&document.querySelector('.grande svg')");T('chant du 17 janvier 2027 : introït du dimanche',True)
    g.fill('#date',datetime.date.today().isoformat());g.wait_for_timeout(500)
    g.evaluate("location.hash='chant-2435'");g.wait_for_function("document.querySelector('h1').textContent.startsWith('Salve')&&document.querySelector('.grande svg')")
    g.evaluate("window.N=[];new MutationObserver(()=>{const t=document.querySelector('#nomnote').textContent;if(t)N.push(t)}).observe(document.querySelector('#nomnote'),{childList:true})");g.click('[data-vit=normal]');g.click('[data-ecoute]');g.wait_for_timeout(3600)
    T('écoute : do mi sol la sol',g.evaluate('N.slice(0,5).join(" ")')=='do mi sol la sol');g.click('[data-ecoute]');T('écoute arrêtée',g.locator('.chantee').count()==0 and g.inner_text('[data-ecoute]')=='Reprendre')
    g.click('[data-note=g]');g.wait_for_timeout(300);g.evaluate("location.hash='carnet'");g.wait_for_selector('.mois');T('chant noté dans le carnet','1 chant.' in g.inner_text('main'))
    g.evaluate("location.hash='chant-3020'");g.wait_for_selector('[data-strophes]');n1=g.evaluate("document.querySelectorAll('.grande use').length");g.click('[data-strophes]');g.wait_for_timeout(700);T('toutes les strophes',g.evaluate("document.querySelectorAll('.grande use').length")>n1*3);g.click('[data-strophes]')
    g.evaluate("location.hash='lecon-5'");g.wait_for_function("document.querySelectorAll('.neumes svg').length===5");g.click('.neumes .portee');g.wait_for_timeout(500);T('exemple de leçon joué',g.locator('.neumes .chantee').count()==1)
    g.evaluate("location.hash='exercice-notes'");g.wait_for_selector('.quiz svg');g.click('[data-rep]');g.wait_for_timeout(200);T('exercice corrigé',g.locator('.bon').count()==1 and g.locator('#suite').is_visible());g.click('[data-suite]');g.wait_for_timeout(400);T('question suivante','sur 1' in g.inner_text('.sous') and g.locator('.bon').count()==0)
    # hors réseau
    g.evaluate("location.hash='jour'");g.wait_for_timeout(500)
    for _ in range(80):
        k=g.evaluate("(async()=>{const n=(await caches.keys()).find(x=>x.startsWith('missel-'));return n?(await (await caches.open(n)).keys()).filter(r=>/data\\/20/.test(r.url)).length:0})()")
        if k>=json.load(open('/tmp/nm.json')): break
        g.wait_for_timeout(500)
    for _ in range(80):
        ki=g.evaluate("(async()=>{const n=(await caches.keys()).find(x=>x.startsWith('missel-'));return (await (await caches.open(n)).keys()).filter(r=>/\\/images\\//.test(r.url)).length})()")
        if ki>=len(fich): break
        g.wait_for_timeout(500)
    T(f'images gardées pour le hors réseau ({ki})',ki>=len(fich))
    print('mois gardés',k);c.set_offline(True);g.goto(U+'#office-Vespera');g.wait_for_selector('.txt',timeout=5000)
    T('hors réseau : vêpres du jour',len(g.inner_text('.txt'))>2000);g.evaluate("location.hash='messe'");g.wait_for_selector('#date');g.fill('#date','2027-08-15');g.wait_for_timeout(600);T('hors réseau : 15 août 2027','Signum magnum' in g.inner_text('main'))
    g.evaluate("location.hash='priere-michel'");g.wait_for_timeout(400);T('hors réseau : prières','séraphins' in g.inner_text('main'))
    g.evaluate("location.hash='lecture-spirituel.5'");g.wait_for_timeout(500);T('hors réseau : lecture',len(g.inner_text('main'))>800)
    g.evaluate("location.hash='saint-vi'");g.wait_for_timeout(500);g.fill('#date','2028-08-14');g.wait_for_timeout(700);T('hors réseau : saint Maximilien Kolbe et son image','Kolbe' in g.inner_text('main') and g.evaluate("document.querySelector('.pl img').naturalWidth>0"))
    g.evaluate("location.hash='chant'");g.wait_for_timeout(500);g.fill('#date','2028-05-13');g.wait_for_timeout(1200);T('hors réseau : chant du jour',g.locator('.grande svg').count()==1)
    T('aucune erreur de script '+str(er[:3]),not er);print(sum(ok),'/',len(ok));b.close()
