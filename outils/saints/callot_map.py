import json,re,unicodedata
o=json.load(open('callot.json'))
T=sorted(['File:'+x[0] for x in o if not re.search(r'Titelblad|Frontispice|Heilige Helena\(18|Saint Anacletus',x[0])])
M={m:i+1 for i,m in enumerate('januari februari maart april mei juni juli augustus september oktober november december'.split())}
sa=lambda s:unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()
IT=[]
for i,t in enumerate(T):
    n=t[5:].split(' Alle heiligen')[0];m=re.search(r'\((\d+)-(\d+) (\w+)\)\s*$',n)
    body=n[:m.start()] if m else n
    body=re.sub(r'Heilige Carpophorus en de Vier|, Heilige (Maxima|Largus|Carpophorus)',lambda z:z[0].replace(',',' +'),body)
    P=[p.strip() for p in re.split(r',\s*(?![^()]*\))',body)]
    IT.append((i,P,(int(m[1]),int(m[2]),M[m[3]]) if m else None))
if __name__=='__main__':
    for i,P,d in IT:
        if len(P)!=4 : print(i,len(P),P,d)
    print('ambigus',[(i,d) for i,P,d in IT if d and d[1]-d[0]!=3])
DT={3:(1,1,2,1),5:(11,12,12,13),6:(1,1,1,2),10:(11,12,12,13),12:(27,28,28,29),14:(9,10,10,11),15:(5,5,6,6),16:(24,25,25,25),18:(1,1,3,2),20:(14,14,14,15),23:(20,21,21,22),24:(8,8,9,9),25:(29,30,30,30),27:(25,25,26,27),28:(23,23,24,25),29:(29,30,31,31),30:(30,31,31,31),32:(20,21,21,22),33:(6,7,7,8),34:(1,1,2,2),36:(12,13,14,14),37:(15,16,16,17),39:(18,19,20,20),40:(23,24,25,25),42:(22,23,23,24),43:(18,19,20,20),47:(18,19,19,20),48:(13,13,13,14),49:(1,2,3,2),55:(28,29,30,30),57:(3,3,4,5),59:(11,10,12,12),60:(14,15,16,16),61:(15,15,16,16),62:(12,13,13,14),63:(8,8,9,10),64:(29,29,31,30),65:(11,11,12,13),68:(27,28,29,29),71:(17,17,18,18),75:(5,5,6,7),76:(8,8,9,10),77:(19,19,19,20),80:(13,14,14,14),81:(1,2,2,3),82:(18,19,20,20),84:(29,30,30,31),85:(23,23,24,25),86:(20,20,21,22),88:(5,5,6,6),90:(25,25,26,27),93:(28,29,29,30),95:(15,16,16,17),98:(5,6,6,7),102:(16,16,17,18),103:(5,5,6,6)}
IM=[]   # (clé image, 'MM-JJ', nom)
for i,P,d in IT:
    P=[p for p in P]
    if i==24: P=['Heilige Castor','Heilige Vier Gekroonden','Kruisiging (Allerhoogste Verlosser)','Heilige Theodorus Tiro']
    pos=[0,1,2,3]
    if i in(3,49,64,18): pos=[0,1,3,2]      # légende du musée dans l'ordre des dates, pas des places
    for k,p in enumerate(P):
        j=pos[k];x=f'{i}.{j}'
        if d:
            a,b,m=d;jj=DT[i][j] if i in DT else a+j;IM.append((x,f'{m:02d}-{jj:02d}',p))
        else: IM.append((x,'',p))
