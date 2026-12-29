"""À lancer après chaque modification : calcule la version et écrit sw.js, pour que les téléphones se mettent à jour."""
import glob, hashlib, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
f = ['index.html', 'app.css', 'app.js', 'vigne.svg', 'manifest.webmanifest'] + sorted(glob.glob('fonts/*') + glob.glob('icones/*') + glob.glob('data/*'))
h = hashlib.sha1()
for x in f: h.update(x.encode()); h.update(open(x, 'rb').read())
base = ['./'] + [x for x in f if x != 'index.html' and not x.startswith('data/20')]
open('sw.js', 'w').write(open('outils/sw.src.js').read().replace('@@V@@', h.hexdigest()[:10]).replace('@@BASE@@', json.dumps(base)))
print('version', h.hexdigest()[:10], len(f), 'fichiers')
