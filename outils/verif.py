# intégrité des données : chaque jour, chaque partie
import json,glob,re,datetime
S='../site/data/';com=json.load(open(S+'commun.json'));cal=json.load(open(S+'calendrier.json'));pb=[];n=0;lat=0;tot=0
ds=sorted(cal);a=datetime.date.fromisoformat(ds[0])
for i,d in enumerate(ds):
    if d!=str(a+datetime.timedelta(i)): pb.append(('trou',d));break
for f in sorted(glob.glob(S+'20*.json')):
    M=json.load(open(f));T=com+M['L'];m=f[-12:-5]
    for j,J in M['J'].items():
        for k,v in J.items():
            if k=='t': continue
            tx=[[[T[x] for x in c] for c in M['C'][y]] for y in v];n+=1
            la=' '.join(l for a,b in tx for l in a);fr=' '.join(l for a,b in tx for l in b)
            if len(tx)<4: pb.append((m+'-'+j,k,'court',len(tx)))
            for t in(la,fr):
                if re.search(r'<(?!/?(i|b|u|small|sup)>)|[\1\2]|&(?!amp;|lt;|gt;)|HREF|\{:|\$[A-Z]|@[A-Z]',t): pb.append((m+'-'+j,k,'balise',re.search(r'<(?!/?(i|b|u|small|sup)>).{0,30}|HREF|\{:.{0,20}|\$[A-Z].{0,20}|@[A-Z].{0,20}|&.{0,8}',t)[0] if re.search(r'<(?!/?(i|b|u|small|sup)>).{0,30}|HREF|\{:.{0,20}|\$[A-Z].{0,20}|@[A-Z].{0,20}|&.{0,8}',t) else '?'))
            if re.fullmatch(r'P\d?',k) and m+'-'+j not in('2027-03-26','2027-03-27','2028-04-14','2028-04-15'):
                for h in('Introït','Collecte','Épître','Évangile','Communion','Postcommunion'):
                    if '#'+h not in fr: pb.append((m+'-'+j,k,'sans '+h))
            for a,b in tx:
                for l in b:
                    if l[0]!='#': tot+=1; lat+= (l in a and bool(re.search('[a-zæœ]{5}',re.sub('<[^>]+>','',l))))
print(n,'textes,',tot,'lignes françaises dont',lat,'restées en latin (%.2f %%)'%(100*lat/tot));print(len(pb),'anomalies');import collections;print(collections.Counter(p[2] for p in pb));print(*pb[:45],sep='\n')
