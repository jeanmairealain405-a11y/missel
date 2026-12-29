import gzip,re,html
from html.parser import HTMLParser
class C(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True);s.o=[];s.st=[]
    def handle_starttag(s,t,a):
        a=dict((k,v or '') for k,v in a)
        if t=='br': s.o.append('\n');return
        r=''
        if t=='font':
            z=a.get('size','');red=a.get('color','')=='red'
            r={'+1':'h','+2':'b','1':'u','-1':'small'}.get(z) or ('i' if red else '')
            if z=='1' and not red: r='X'
        elif t=='span' and 'color:red' in a.get('style',''): r='i'
        elif t=='sup': r='sup'
        elif t=='div': r='X'
        s.st.append((t,r))
        if r: s.o.append('\1'+r+'\2')
    def handle_startendtag(s,t,a):
        if t=='br': s.o.append('\n')
    def handle_endtag(s,t):
        for k in range(len(s.st)-1,-1,-1):
            if s.st[k][0]==t:
                r=s.st[k][1];del s.st[k]
                if r: s.o.append('\1/'+r+'\2')
                return
    def handle_data(s,d): s.o.append(d.replace('\n',' '))
def cell(h):
    p=C();p.feed(h);p.close();t=''.join(p.o)
    k=0;w=[]
    for a in re.split('(\1/?X\2)',t):
        if a=='\1X\2': k+=1
        elif a=='\1/X\2': k=max(0,k-1)
        elif not k: w.append(a)
    t=''.join(w)
    t=t.replace('\xa0',' ') if False else t
    t=html.escape(t,quote=False)
    # titre d'une ou deux lettres : lettrine, pas un titre
    t=re.sub('\1h\2([^\1]{0,2})\1/h\2',lambda m:'\1b\2'+m[1]+'\1/b\2',t)
    out=[]
    for l in t.split('\n'):
        l=re.sub('\1small\2 *\\{[^}]*\\} *\1/small\2','',l)  # notes techniques du moteur
        l=re.sub(r'[ \t]+',' ',l).strip()
        l=re.sub('\1([a-z]+)\2\\s*\1/\\1\2','',l).strip()
        if not l or l in('_',): continue
        # balises non équilibrées sur la ligne
        op=[]
        for m in re.finditer('\1(/?)([a-z]+)\2',l):
            if m[1]:
                if op and op[-1]==m[2]: op.pop()
                else: l=l.replace(m[0],'',1) if m[2] not in op else l
            else: op.append(m[2])
        l+=''.join('\1/'+x+'\2' for x in reversed(op))
        m=re.match('^\1h\2(.*?)\1/h\2(.*)$',l,re.S)
        if m and re.match(r'All|Requi',re.sub('\1[^\2]*\2','',m[1]).strip()): m=None
        if m:
            out.append('#'+re.sub('\1[^\2]*\2','',m[1]).strip())
            l=m[2].strip()
            if not l: continue
        out.append(re.sub('\1/?h\2','',l).replace('\1','<').replace('\2','>'))
    return out
def head(h):
    a=h.split('<H2')[0]
    a=a.split('\n\n',1)[-1]
    fonts=re.findall(r'<FONT ?(?:COLOR="(\w+)")?>(.*?)</FONT>',a,re.S)
    cl=re.search(r'color:maroon;">([^<]*classis|[^<]*)</SPAN>',a)
    ext=[]
    for m in re.finditer(r'color:maroon;">([^<]*:)</SPAN>\s*<FONT ?(?:COLOR="\w+")?>(.*?)</FONT>',a,re.S): ext.append([m[1].rstrip(': '),re.sub(r'<[^>]+>|\s+',' ',m[2]).strip()])
    ti=re.sub(r'\s+',' ',re.sub('<[^>]+>','',fonts[0][1])).strip() if fonts else ''
    return dict(t=html.unescape(ti),c=(fonts[0][0] if fonts else '') or 'black',k=html.unescape(cl[1]) if cl else '',x=ext,raw=html.unescape(re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',a))).strip())
ROW=re.compile(r"<TR><TD[^>]*>(.*?)</TD>\s*(?:<TD[^>]*>(.*?)</TD>)?\s*</TR>",re.S)
def page(h):
    return head(h),[(cell(a),cell(b or '')) for a,b in ROW.findall(h)]
def day(f):
    t=gzip.open(f).read().decode('utf8','replace');d={}
    p=re.split(r'\n@@@(\w+)\n',t)
    for k,v in zip(p[1::2],p[2::2]): d[k]=page(v)
    return d
if __name__=='__main__':
    import sys
    d=day(sys.argv[1])
    for k in d:
        print('=====',k,d[k][0],len(d[k][1]))
    for r in d[sys.argv[2]][1][:int(sys.argv[3])]:
        for x in range(max(len(r[0]),len(r[1]))): print((r[0][x] if x<len(r[0]) else '')[:95],'||',(r[1][x] if x<len(r[1]) else '')[:95])
        print('--')
