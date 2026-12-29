# Grand catéchisme de saint Pie X : lignes du PDF -> leçons questions/réponses
import json,re,glob,subprocess
from collections import Counter,OrderedDict
from lit import lire
T=lire(glob.glob('/tmp/claude-tool-results/*/mcp-remote-devices-Claude_Browser__get_page_text-nlnjjetdapon*')[0])
S,CH=json.load(open('cate_sect.json'))
X={};brut=[]
for p in T:
    li=OrderedDict()
    for s,sz,f,y,x in p['l']:
        if y<40: continue
        k=next((q for q in li if abs(q-y)<=3),y);li.setdefault(k,[]).append((x,s))
    for y in li:
        it=sorted(li[y]);tx=''
        for x,s in it: tx+=('' if not tx or tx.endswith(' ') or s.startswith((' ',',','.')) else ' ')+s
        X[(p['n'],y)]=it[0][0];brut.append(tx)
# ligatures perdues à l'extraction (fi, ff, fl, ffi, ffl) : rétablies d'après un dictionnaire français
mots={w for t in brut+[s['titre'] for s in S]+list(CH.values()) for w in re.findall(r"[\wà-ÿœæ]*¤[\wà-ÿœæ¤]*",t)}
V=Counter()
for f in('/home/claude/appli/site/data/commun.json',):
    for l in json.load(open(f)): V.update(re.findall(r"[a-zà-ÿœæ]+",re.sub('<[^>]+>','',l).lower()))
cand={(w,l):w.replace('¤',l) for w in mots for l in('fi','ff','fl','ffi','ffl')}
r=subprocess.run(['hunspell','-i','utf-8','-d','fr','-l'],input='\n'.join(cand.values()),capture_output=True,text=True,env={'LC_ALL':'C.UTF-8','PATH':'/usr/bin:/bin'}).stdout.split()
bad=set(r);LIG={};amb=[]
for w in mots:
    ok=[l for l in('fi','ff','fl','ffi','ffl') if cand[(w,l)] not in bad]
    if len(ok)>1: ok.sort(key=lambda l:-V[cand[(w,l)].lower()]);amb.append((w,[(cand[(w,l)],V[cand[(w,l)].lower()]) for l in ok]))
    if ok: LIG[w]=cand[(w,ok[0])]
    else: amb.append((w,'AUCUN'))
print('ambigus',amb)
fix=lambda t:re.sub(r"[\wà-ÿœæ]*¤[\wà-ÿœæ¤]*",lambda m:LIG.get(m[0],m[0]),t)
print('x:',Counter(round(X[(p,y)]) for s in S for t,p,y in s['qa']).most_common(20))
out=[]
for s in S:
    if not s['qa']: continue
    qa=[];mode=None;prev=None
    for t,p,y in s['qa']:
        x=X[(p,y)];t=fix(t)
        g=(prev[1]-y) if prev and prev[0]==p else None
        m='q' if 78<=x<=81.5 else 'a'
        if m=='q':
            if mode!='q': qa.append({'q':t,'a':[]})
            else: qa[-1]['q']+=('' if qa[-1]['q'].endswith('-') else ' ')+t
        else:
            if not qa: qa.append({'q':'','a':[]})
            A=qa[-1]['a']
            if not A or mode=='q' or (g is not None and g>=22) or (g is None and re.match(r'\d+[.°]',t)): A.append(t)
            else: A[-1]+=('' if A[-1].endswith('-') else ' ')+t
        mode=m;prev=(p,y)
    out.append(dict(part=s['part'],ch=s['ch'],titre=fix(s['titre']).rstrip('. '),chap=fix(CH.get(f"{s['part']}.{s['ch']}",'')),qa=qa))
susp=[(s['titre'][:30],x['q'][:120],[a[:70] for a in x['a']][:3]) for s in out for x in s['qa'] if not x['a'] or not re.search(r'[?.!]$',x['q'].rstrip(' »')) or '?' in ' '.join(x['a'])]
print(len(out),sum(len(s['qa']) for s in out),'questions;',len(susp),'suspectes')
for x in susp[:60]: print(x)
json.dump(out,open('cate_qa.json','w'),ensure_ascii=False)
