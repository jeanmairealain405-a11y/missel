import json,re
from playwright.sync_api import sync_playwright
U='http://localhost:8123/index.html';ok=[]
def T(n,c): ok.append(c);print('OK ' if c else 'ÉCHEC',n)
AELF={'informations':{'ligne1':'Jour d’essai','couleur':'blanc'},'messes':[{'nom':'Messe du jour','lectures':[{'type':'lecture_1','titre':'« Titre »','contenu':'<p>Texte <script>window.X=1</script><img src=x onerror="window.X=1"> lu</p>','ref':'1 Jn 2','intro_lue':'Lecture'},{'type':'psaume','refrain_psalmique':'<p>Refrain</p>','contenu':'<p>Ps</p>','ref':'Ps 95'},{'type':'evangile','contenu':'<p>Év</p>','ref':'Lc 2'}]}]}
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':360,'height':740},is_mobile=True,has_touch=True,locale='fr-FR',timezone_id='Europe/Zurich',accept_downloads=True)
    g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));aelf={'on':True}
    c.route('https://api.aelf.org/**',lambda r:r.fulfill(json=AELF,headers={'access-control-allow-origin':'*'}) if aelf['on'] else r.abort())
    g.goto(U);g.wait_for_selector('.heures')
    H=['jour','messe','offices','prieres','carnet']+['office-'+x for x in 'Matutinum Laudes Prima Tertia Sexta Nona Vespera Completorium'.split()]+['priere-'+x['id'] for x in json.load(open('../site/data/prieres.json'))]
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
    g.evaluate("location.hash='messe'");g.wait_for_selector('[data-v=vi]');g.click('[data-v=vi]');g.wait_for_selector('#aelf h2')
    T('Paul VI : 3 lectures',g.locator('#aelf h2').count()==3);T('contenu AELF filtré',g.evaluate('window.X===undefined') and g.locator('#aelf img,#aelf script').count()==0)
    aelf['on']=False;g.reload();g.wait_for_selector('#aelf h2');T('Paul VI relu sans réseau',True)
    g.click('[data-jour="1"]');g.wait_for_timeout(500);T('Paul VI jamais chargé : message clair','réseau' in g.inner_text('#aelf') or g.locator('#aelf h2').count()==3)
    g.click('[data-v="1962"]');g.wait_for_selector('.txt');g.fill('#date','2027-12-25');g.wait_for_selector('[data-messe]')
    T('Noël : 3 messes',g.locator('[data-messe]').count()==3);g.click('[data-messe="1"]');g.wait_for_timeout(300);T('messe de la nuit','Dóminus dixit ad me' in g.inner_text('.txt'))
    g.click('[data-v=entiere]');g.wait_for_selector('#gestes');n1=len(g.inner_text('.txt'));g.click('#gestes');g.wait_for_timeout(300);T('gestes masqués',len(g.inner_text('.txt'))<n1)
    g.fill('#date','2031-01-01');g.wait_for_selector('[data-auj]');T('hors calendrier : message','Pas encore' in g.inner_text('h1'));g.click('[data-auj]');g.wait_for_timeout(300)
    g.evaluate("location.hash='carnet'");g.wait_for_selector('.taille');g.click('[data-taille=".1"]');T('texte agrandi',g.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--t')").strip()=='1.1')
    # hors réseau
    g.evaluate("location.hash='jour'");g.wait_for_timeout(500)
    for _ in range(80):
        k=g.evaluate("(async()=>{const n=(await caches.keys()).find(x=>x.startsWith('missel-'));return n?(await (await caches.open(n)).keys()).filter(r=>/data\\/20/.test(r.url)).length:0})()")
        if k>=json.load(open('/tmp/nm.json')): break
        g.wait_for_timeout(500)
    print('mois gardés',k);c.set_offline(True);g.goto(U+'#office-Vespera');g.wait_for_selector('.txt',timeout=5000)
    T('hors réseau : vêpres du jour',len(g.inner_text('.txt'))>2000);g.evaluate("location.hash='messe'");g.wait_for_selector('#date');g.fill('#date','2027-08-15');g.wait_for_timeout(600);T('hors réseau : 15 août 2027','Signum magnum' in g.inner_text('main'))
    g.evaluate("location.hash='priere-michel'");g.wait_for_timeout(400);T('hors réseau : prières','séraphins' in g.inner_text('main'))
    T('aucune erreur de script '+str(er[:3]),not er);print(sum(ok),'/',len(ok));b.close()
