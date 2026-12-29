import re,sys
from collections import Counter,defaultdict
s=open('lectures.py').read().split("if __name__")[0];exec(s)
C=defaultdict(Counter);ctx={}
for th in R:
    T=[' '.join(x['p']) for x in R[th]]
    for x,t,bad in zip(R[th],T,inconnus(T)):
        for w in bad:
            C[x['o']][w]+=1;m=re.search(r'.{0,28}(?<!\w)'+re.escape(w)+r'(?!\w).{0,22}',t);ctx.setdefault((x['o'],w),m[0] if m else '')
if __name__=='__main__':
    for o in C:
        if sys.argv[1:] and o not in sys.argv[1:]: continue
        print('==',o,len(C[o]));print(' | '.join(w+(f'×{c}' if c>1 else '') for w,c in C[o].most_common()))
