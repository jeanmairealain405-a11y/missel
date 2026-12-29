import json,re,os,glob,unicodedata
W='/home/claude/do_src/repo/web/www/'
def norm(s):
    s=unicodedata.normalize('NFD',s.lower());s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    return re.sub(r'[^a-z0-9]+',' ',s.replace('j','i').replace('æ','ae').replace('œ','oe')).strip()
def off(p):
    try:t=open(p,encoding='utf8').read()
    except: return []
    r=[]
    for m in re.finditer(r'^\[Officium\][^\n]*\n([^\n@!]+)',t,re.M): r.append(m[1].strip())
    if not r:
        m=re.search(r'^\[Rank\][^\n]*\n([^;\n]+);;',t,re.M)
        if m: r.append(m[1].strip())
    return r
M={}
for r in('horas','missa'):
    for sub in('Sancti','Tempora'):
        for p in sorted(glob.glob(f'{W}{r}/Latin/{sub}/*.txt'),key=lambda x:(len(x),x)):
            fr=off(p.replace('/Latin/','/Francais/'))
            if not fr: continue
            for l in off(p): 
                if fr[0]!=l: M.setdefault(norm(l),fr[0])
if __name__=='__main__':
    T=json.load(open('titres.json'));seen=set();no=[]
    for t,c,k,d in T:
        if t in seen: continue
        seen.add(t);f=M.get(norm(t))
        if f: print('OK',d,t,'=>',f)
        else: no.append((d,t,c,k))
    print('-----',len(seen),len(no))
    for x in no: print(x)
