import re
NB='\u00a0'
def net(t):
    t=t.replace("'", '’').replace('\u00ad','').replace('\u00a0',' ').replace('\u202f',' ').replace('\u2009',' ')
    t=re.sub(r'\s*\[\d+\]','',t)
    t=re.sub(r'\s+',' ',t).strip()
    t=re.sub(r' +([,.)\]])',r'\1',t);t=re.sub(r'([(\[]) +',r'\1',t)
    t=re.sub(r'’’\s*Omnis','Omnis',t)
    t=re.sub(r'\s*([;:!?»])',NB+r'\1',t);t=re.sub(r'«\s*','«'+NB,t)
    t=re.sub(r'(\d)'+NB+r':(\d)',r'\1:\2',t)
    t=t.replace('!'+NB+'!','!!').replace('?'+NB+'!','?!').replace('. . .','…').replace('...','…')
    t=re.sub(r'(?<=[a-zà-ÿ»,;]) — ?|—(?=\S)',lambda m:' — ' if m[0].startswith(' ') else '— ',t)
    t=re.sub(r'\b(\d{1,2})o(?=[ ,'+NB+'])',r'\1°',t);t=re.sub(r'(?<=[a-zà-ÿ])\.(?=[a-zà-ÿ]{3})',' ',t)
    t=re.sub(r'\b([ivx]+)e(?= siècles?\b)',lambda m:m[1].upper()+'e',t)
    return re.sub(r'  +',' ',t).strip()
n=lambda t:len(t.split())
def phrases(t):
    """coupe un très long paragraphe en fin de phrase"""
    P=re.split(r'(?<=[.!?…])\s+(?=[«A-ZÉÈÀÊÔÇ])|(?<=»\.)\s+|(?<=[.!?]'+NB+r'»)\s+(?=[A-ZÉÈÀÊÔÇ])',t);return [p for p in P if p]
def coupe(t,cible=300,maxi=420):
    if n(t)<=maxi: return [t]
    P=phrases(t);k=max(2,round(n(t)/cible));return [' '.join(x) for x in groupe(P,k=k)]
def groupe(U,cible=480,k=None):
    """partage une suite d'unités en k groupes consécutifs de longueurs proches"""
    L=[n(u) if isinstance(u,str) else sum(n(x) for x in u) for u in U];T=sum(L);k=k or max(1,round(T/cible));k=min(k,len(U));m=T/k
    INF=1e18;N=len(U);S=[0]
    for l in L: S.append(S[-1]+l)
    D=[[INF]*(N+1) for _ in range(k+1)];B=[[0]*(N+1) for _ in range(k+1)];D[0][0]=0
    for a in range(1,k+1):
        for i in range(a,N+1):
            for j in range(a-1,i):
                c=D[a-1][j]+(S[i]-S[j]-m)**2
                if c<D[a][i]: D[a][i]=c;B[a][i]=j
    R=[];i=N
    for a in range(k,0,-1): j=B[a][i];R.insert(0,U[j:i]);i=j
    return R
PROPRES="Dieu Jésus-Christ Jésus Christ Marie Saint-Esprit Esprit-Saint Seigneur Notre-Seigneur Église Écriture Trinité Platon Socrate Rome Constantin Théodose Incarnation Cicéron Nigidius Radagaise Goths Romains Plotin Porphyre Origène Apulée Adam Avent Gentils Testament Évangile Vierge Providence Cités Régulus Caton Pères Eucharistie Messe Sainte-Vierge Ésaü Jacob".split()
PM={p.lower():p for p in PROPRES}
def titre(t):
    t=net(t).rstrip('. ').replace('GRACE','GRÂCE').replace(' AMES',' ÂMES').replace('’AME','’ÂME').replace(' AME ',' ÂME ').replace(' AME',' ÂME').replace('ASSIÉGENT','ASSIÈGENT')
    t=re.sub(r'(?<![’\w])A(?= )','À',t) if t.upper()==t else t
    t=t.lower().replace('œ','œ')
    t=re.sub(r"[\wà-ÿœ-]+",lambda m:PM.get(m[0],m[0]),t)
    t=re.sub(r'\bÀ\b','à',t);t=re.sub(r'saint augustin','saint Augustin',t)
    return t[0].upper()+t[1:]
