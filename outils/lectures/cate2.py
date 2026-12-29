import json,re
from collections import Counter
bl=[tuple(b) for b in json.load(open('cate_lignes.json'))]
# vocabulaire pour rétablir les ligatures perdues (fi, fl, ff, ffi, ffl)
V=Counter()
for f in('/home/claude/appli/site/data/commun.json',):
    for l in json.load(open(f)): V.update(re.findall(r"[a-zà-ÿœæ]+",re.sub('<[^>]+>','',l).lower()))
for x in json.load(open('pros.json')): V.update(re.findall(r"[a-zà-ÿœæ]+",' '.join(x['p']).lower()))
for l in bl: V.update(w for w in re.findall(r"[a-zà-ÿœæ]+(?![¤\w])",l[2].lower()))
SPEC={}
nr=Counter()
def lig(m):
    w=m[0]
    if w in SPEC: return SPEC[w]
    c=[(V[''.join(ch for ch in w.replace('¤',l).lower() if ch.isalpha())],w.replace('¤',l)) for l in('fi','ff','fl','ffi','ffl')]
    c.sort(reverse=True)
    if c[0][0]==0: nr[w]+=1;return w
    return c[0][1]
fix=lambda t:re.sub(r"[\wà-ÿœæ]*¤[\wà-ÿœæ¤]*",lig,t)
toc=[b for b in bl if b[3]>=181];part=0;CH={}
buf=''
for b in toc:
    m=re.match(r'Partie (\d)',b[2])
    if m: part=int(m[1]);continue
    if b[0]>15.5: continue
    m=re.match(r'Ch\. (\d+) (.*)',b[2])
    if m: cur=(part,int(m[1]));CH[cur]=m[2]
    elif part and re.search('[a-z]',b[2]): CH[cur]+=' '+b[2]
CH={k:fix(re.sub(r'[ .]*\d+$','',v).strip()) for k,v in CH.items()}
part=0;ch=0;S=[];cur=None;par=None
for sz,f,t,p,y in bl:
    if p>=181 or p<3: continue
    m=re.match(r'(Première|Deuxième|Troisième|Quatrième|Cinquième) partie',t)
    if sz>27:
        if m: part+=1;ch=0
        cur={'part':part,'ch':ch,'titre':'La doctrine chrétienne et ses parties principales' if not part else '','qa':[]};S.append(cur);continue
    if sz==20.4: ch=int(re.search(r'\d+$',t)[0]);cur={'part':part,'ch':ch,'titre':CH.get((part,ch),'?'),'qa':[]};S.append(cur);continue
    if sz==25.5 or sz==22.5: continue
    if sz==18:
        if t.startswith('§'): cur={'part':part,'ch':ch,'titre':re.sub(r'^§ \d+\. ','',t),'qa':[]};S.append(cur)
        else: cur['titre']+=' '+t
        continue
    cur['qa'].append((t,p,y))
json.dump([S,{f'{a}.{b}':c for (a,b),c in CH.items()}],open('cate_sect.json','w'),ensure_ascii=False)
S=[s for s in S if s['qa']]
print(len(S),{k:v for k,v in CH.items()});
for s in S: s['titre']=fix(s['titre'])
print('non résolus',sum(nr.values()),nr.most_common(40))
import collections
xs=collections.Counter()
