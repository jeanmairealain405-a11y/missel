import re,json
s=open('corpus/gregobase_dumps/gregobase_20191024.sql',encoding='utf8').read()
def table(nom):
    out=[];cols=None
    for m in re.finditer(r"INSERT INTO `%s` \((.*?)\) VALUES\n(.*?);\n"%nom,s,re.S):
        cols=[c.strip(' `') for c in m[1].split(',')];t=m[2];i=0;n=len(t)
        while i<n:
            if t[i]!='(': i+=1;continue
            i+=1;row=[];
            while True:
                while t[i] in ' \n': i+=1
                if t[i]=="'":
                    j=i+1;b=[]
                    while True:
                        if t[j]=='\\': b.append({'n':'\n','r':'\r','t':'\t','0':'\0'}.get(t[j+1],t[j+1]));j+=2
                        elif t[j]=="'":
                            if t[j+1:j+2]=="'": b.append("'");j+=2
                            else: j+=1;break
                        else: b.append(t[j]);j+=1
                    row.append(''.join(b));i=j
                else:
                    j=i
                    while t[j] not in ',)': j+=1
                    v=t[i:j].strip();row.append(None if v=='NULL' else v);i=j
                if t[i]==',': i+=1;continue
                if t[i]==')': i+=1;break
            out.append(dict(zip(cols,row)))
    return out
if __name__=='__main__':
    C=table('gregobase_chants');S={x['id']:x for x in table('gregobase_sources')};L={}
    for x in table('gregobase_chant_sources'): L.setdefault(x['chant_id'],[]).append((x['source'],x['page']))
    for c in C: c['src']=L.get(c['id'],[])
    json.dump(C,open('chants.json','w'),ensure_ascii=False)
    print(len(C),list(S.values())[:1],[(k,v.get('title','')[:46]) for k,v in S.items()][:16])
    from collections import Counter;print(Counter(c['office-part'] for c in C))
