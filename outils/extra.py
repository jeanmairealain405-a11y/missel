import gzip,datetime
from genlib import run,R,O
for d,ns in(('2027-12-25',(1,2,3)),('2028-12-25',(1,2,3)),('2027-11-02',(1,2,3)),('2028-11-02',(1,2,3)),('2027-03-25',(1,2)),('2028-04-13',(1,2))):
    y,m,j=map(int,d.split('-'));v=f'version=Rubrics%201960%20-%201960&lang2=Francais&langfb=Latin&content=1&date={m}-{j}-{y}'
    for n in ns:
        o=b''
        for k,q in(('M','&command=praySanctaMissa&rubrics=1&solemn=0'),('P','&command=praySanctaMissa&Propers=1')):
            a,e=run(R+'/missa/missa.pl',v+q+f'&missanumber={n}');o+=b'\n@@@'+k.encode()+b'\n'+a
        gzip.open(f'{O}/../extra/{d}-{n}.gz','wb').write(o)
