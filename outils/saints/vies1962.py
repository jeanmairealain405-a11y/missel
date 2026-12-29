import re,os,json
W='/home/claude/do_src/repo/web/www/';H=W+'horas/Francais/';LA=W+'horas/Latin/'
K={}
for v in '1570 1888 1906 1939 1954 1955 1960'.split():
    for l in open(W+f'Tabulae/Kalendaria/{v}.txt',encoding='utf8',errors='replace'):
        m=re.match(r'(\d\d-\d\d)=(.*)',l.strip())
        if not m: continue
        f=m[2].split('=')
        if f[0]=='XXXXX': K.pop(m[1],None);continue
        K[m[1]]=(f[0].split('~'),f[1::2])
_c={}
def sections(rel,base):
    p=base+rel+'.txt'
    if p in _c: return _c[p]
    S={}
    if os.path.exists(p):
        cur=None
        for l in open(p,encoding='utf8',errors='replace').read().lstrip('\ufeff').split('\n'):
            m=re.match(r'\[([\w ]+)\]\s*(.*)$',l.strip())
            if m: cur=m[1]+(('|'+m[2]) if m[2] else '');S.setdefault(cur,[]);continue
            if cur: S[cur].append(l.rstrip())
    _c[p]=S;return S
def subst(t,s):
    for m in re.finditer(r's/((?:[^/\\]|\\.)*)/((?:[^/\\]|\\.)*)/([a-z]*)',s):
        fl=re.S if 's' in m[3] else 0
        try: t=re.sub(m[1],re.sub(r'\$(\d)',r'\\\1',m[2]),t,count=0 if 'g' in m[3] else 1,flags=fl|re.M)
        except re.error as e: print('subst?',m[0],e)
    return t
def lis(rel,sec,base,prof=0):
    """section avec renvois « @ » résolus ; version 1954 quand il y a le choix"""
    S=sections(rel,base);ch=None
    for k in S:
        n,_,c=k.partition('|')
        if n!=sec: continue
        if not c: ch=ch or k
        elif re.search('1954|1955|196|Divino|DA',c) and '1570' not in c: ch=k
    if ch is None:
        # le fichier peut hériter d'un autre (première ligne « @Sancti/… »)
        return None
    out=[];skip=False
    L=S[ch]
    for i,l in enumerate(L):
        l=l.strip()
        m=re.match(r'\((sed )?rubrica (.*)\)$',l)
        if m:   # variante : ne garder que ce qui vaut pour 1954
            if re.search(r'1954|Divino|1955',m[2]) : out=[];continue
            break
        if re.match(r'\(.*\)$',l): continue
        if l.startswith('@') and prof<6:
            m=re.match(r'@([\w/ -]*)(?::([\w]+))?(?::(.*))?$',l)
            if m:
                r=m[1] or rel;r=r.replace(' ','')
                if '/' not in r: r='Sancti/'+r
                t=lis(r,m[2] or sec,base,prof+1)
                if t is None: continue
                out.append(subst(t,m[3]) if m[3] else t);continue
        if not l or l[0] in '&$!#' or l.startswith('_'): continue
        out.append(l)
    return '\n'.join(out).strip()
if __name__=='__main__':
    R={};sans=[]
    for d in sorted(K):
        fs,noms=K[d]
        for i,f in enumerate(fs):
            f=f.strip();S=sections('Sancti/'+f,H);off=(lis('Sancti/'+f,'Officium',H) or '').split('\n')[0]
            src='complet';L=[lis('Sancti/'+f,'Lectio%d'%n,H) for n in(4,5,6)]
            if not all(L): 
                x=lis('Sancti/'+f,'Lectio94',H) or lis('Sancti/'+f,'Lectio93',H);src='court' if x else 'rien';L=[x] if x else []
            w=sum(len(x.split()) for x in L)
            R[d+'/'+str(i)]=dict(f=f,nom=off or (noms[i] if i<len(noms) else ''),src=src,mots=w,L=L)
    json.dump(R,open('vies1962.json','w'),ensure_ascii=False)
    from collections import Counter
    print(len(R),Counter(x['src'] for x in R.values()))
    for k,x in R.items(): print(k,x['f'],x['src'],x['mots'],x['nom'][:60],'|',(x['L'][0][:70].replace('\n','/') if x['L'] else ''))
