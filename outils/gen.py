import subprocess,os,datetime,gzip,sys
from concurrent.futures import ThreadPoolExecutor
R='/home/claude/do_src/repo/web/cgi-bin';O='/home/claude/appli/raw'
H=['Matutinum','Laudes','Prima','Tertia','Sexta','Nona','Vespera','Completorium']
def run(script,qs):
    d,f=os.path.split(script)
    p=subprocess.run(['perl',f],cwd=d,env={**os.environ,'REQUEST_METHOD':'GET','QUERY_STRING':qs},stdin=subprocess.DEVNULL,capture_output=True)
    return p.stdout,p.stderr
def day(d):
    out=f'{O}/{d}.gz'
    if os.path.exists(out): return 0
    ds=f'{d.month}-{d.day}-{d.year}';v='version=Rubrics%201960%20-%201960&lang2=Francais&langfb=Latin&content=1&date='+ds
    parts=[];err=b''
    for k,qs in [('M','&command=praySanctaMissa&rubrics=1&solemn=0'),('P','&command=praySanctaMissa&Propers=1')]:
        o,e=run(R+'/missa/missa.pl',v+qs);parts.append(b'\n@@@'+k.encode()+b'\n'+o);err+=e
    for h in H:
        o,e=run(R+'/horas/officium.pl',v+f'&command=pray{h}&expand=all');parts.append(b'\n@@@'+h.encode()+b'\n'+o);err+=e
    with gzip.open(out+'.tmp','wb') as f:f.write(b''.join(parts))
    os.rename(out+'.tmp',out)
    if err: open(f'{O}/{d}.err','wb').write(err)
    return 1
a,b=map(datetime.date.fromisoformat,sys.argv[1:3])
ds=[a+datetime.timedelta(i) for i in range((b-a).days+1)]
with ThreadPoolExecutor(4) as x: print(sum(x.map(day,ds)),'jours')
