"""À lancer après chaque modification : calcule la version et écrit sw.js, pour que les téléphones se mettent à jour."""
import glob, hashlib, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
f = ['index.html', 'app.css', 'app.js', 'chant.js', 'vigne.svg', 'manifest.webmanifest'] + sorted(sum((glob.glob(d + '/*') for d in ('fonts', 'icones', 'data', 'images', 'chant')), []))
h = lambda x: hashlib.sha1(open(x, 'rb').read()).hexdigest()[:8]
F = {('./' if x == 'index.html' else x): h(x) for x in f}
v = hashlib.sha1((json.dumps(F) + open('outils/sw.src.js').read()).encode()).hexdigest()[:10]
fixes = {k: e for k, e in F.items() if k.startswith('data/20')} # identiques depuis la première version en ligne
s = open('outils/sw.src.js').read()
for a, b in (('@@V@@', v), ('@@FIXES@@', json.dumps(fixes, separators=(',', ':'))), ('@@F@@', json.dumps(F, separators=(',', ':')))): s = s.replace(a, b)
open('sw.js', 'w').write(s); print('version', v, len(f), 'fichiers')
