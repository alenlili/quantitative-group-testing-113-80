"""Independent graph, split and load audit, no imports from the primary checker."""
import ast,json
from pathlib import Path
from math import comb as C
from itertools import chain
from collections import Counter
from functools import cache
from fractions import Fraction as Q
here=Path(__file__).resolve().parent
root=here.parent
work=root/'data'
if not __debug__: raise RuntimeError()

def literal(file,key):
    node=ast.parse(file.read_text('utf-8'))
    return next(ast.literal_eval(t.value) for t in node.body if isinstance(t,ast.Assign)
                and getattr(t.targets[0],'id',None)==key)
def data(name):
    return json.loads((work/(name+'.json')).read_text('utf-8-sig'))
def lines(name):
    return [json.loads(r) for r in (work/(name+'.jsonl')).read_text('utf-8-sig').splitlines()]
def state(K,s):
    return tuple(K-i for i in dict(R=[0],A=[-1],X=[1,3],T=[1,4],D=[2,4],G=[3,3])[s])

def credit_table(top):
    # exact 3^j denominator. Check the original linear capacity constraints.
    tab=Counter()
    for q in range(1,top+1):
        for h in range(6,2*q):
            for j in range(1,min(q,h)+1):
                c=3**j
                p=sum(C(v,j-1)*c for v in range(h) if (h-v)%2)
                r=C(h,j)*c-p
                a=3*tab[q-1,h-1,j-1] if h!=2*q-1 else 0
                b=3*tab[q-1,h-2,j-1]
                z=max(tab[q,h-1,j],(p+r+4*(a+b))//3,abs(p-r+a-b)+a+b)
                w=p+r+z
                assert 2*max(p+a,r+b)<=w and 4*(z-a-b)>=w
                tab[q,h,j]=z
    return tab
@cache
def loan(h,j):
    if j==0 or h<j:return 0
    a,b=loan(h-1,j-1),loan(h-2,j-1)
    m=C(h,j)
    z=max((m+4*(a+b)+2)//3,C(h-1,j-1)+2*a,2*b)
    assert 4*(z-a-b)>=m+z and z>=C(h-1,j-1)+2*a and z>=2*b
    return z

def wire(d,groups,runs,head=0,main=0,donor=None):
    n=2<<d
    assert sum(k for k,w in runs)==1<<d and all(k>0 and w and all(0<=i<1<<len(groups) for i in w) for k,w in runs)
    clauses=[]
    for j in range(1,d+1):
        weights=[sum(C(h,j-1) for h in g) for g in groups]
        if head and 1<<j>head:
            z=loan(max(chain(*groups[main:])),j-1)
            assert weights[donor]>=z
            weights[donor]-=z
            clauses.append([j,donor,z+sum(weights[main:]),2])
            weights=weights[:main]
        for b,w in enumerate(weights):
            if w:clauses.append([j,b,w,int(bool(head) and b>=main)])
    assert sum(r[2] for r in clauses)<1<<59
    out=[d,len(groups),head,len(clauses),len(runs)]
    for c in clauses:out.extend(c)
    for k,w in runs:out.extend([k,len(w),*w])
    return ' '.join(map(str,out))

def stages():
    tab=credit_table(26)
    known={(q,(2*q+e,)) for q in (3,4) for e in (0,1)}
    ten=root/'src/ten.py'
    def tenrow(d,t,i):
        return dict(d=d,T=t,groups=literal(ten,'nested' if i==2 else 'first'),mask=literal(ten,'mask'+str(i)))
    jobs=[]
    for name,items in (('ten',[tenrow(4,[7,6],2),tenrow(5,[10],1)]),
                       ('twelve',data('twelve')),('fourteen',data('fourteen')),
                       ('sixteen',data('sixteen')),('base',data('base11')),('window',lines('window27'))):
        tally=Counter()
        for x in sorted(items,key=lambda y:y['d']):
            d=x['d'];q=d-1
            t=tuple(x['T']); groups=x['groups']; aux=x.get('aux',[])
            assert Counter(chain(*groups,*aux))==Counter(chain(*(range(h) for h in t)))
            assert all(h>=0 for h in chain(*groups,*aux))
            assert all((p,(2*p,)) in known for p in range(3,d))
            if name=='window':
                assert t==state(2*d,x['state']) and len(x['names'])==len(groups)
                seeds=[state(2*q,ch) for ch in x['names']]
                b=x['head'];s=b.bit_length()-1
                assert b==3<<(s-1) and 4<=s<q and 0<=x['donor']<len(groups)
                for a in aux:
                    assert s==4 or ((s,(2*s,)) in known and max(a)>=2*s)
                tally['locked']+=d-s-1
            elif name=='base':
                seeds=list(map(tuple,x['anchors']))
            elif name=='sixteen':
                seeds=[() if max(g)<=5 else (max(g),) if max(g)>=2*q else (2*q-1,2*q-2) for g in groups]
            else:
                seeds=[next((a for p,a in known if q==p and not Counter(a)-Counter(g)
                             and max(Counter(g)-Counter(a),default=0)<=5),()) for g in groups]
            assert len(seeds)==len(groups)
            for a,g in zip(seeds,groups):
                assert g and (not a or (q,a) in known) and not Counter(a)-Counter(g)
                top=max(Counter(g)-Counter(a),default=0)
                if top<=5:continue
                assert a and top<2*q
                for j in range(1,q+1):
                    w=sum(C(h,j) for h in a)
                    assert w*3**j>=tab[q,top,j]
                    tally['credit']+=1
            runs=x['runs'] if 'runs' in x else [(1<<d,x['mask'])]
            jobs.append(wire(d,groups+aux,runs,2*x.get('head',0),len(groups),x.get('donor')))
            known.add((d,t))
            if t==(2*d,):known.add((d,(2*d+1,)))
        print(name,len(items),tally,flush=True)
    assert all((p,state(2*p,ch)) in known for p in range(11,28) for ch in 'RAXTDG')
    assert all((p,state(2*p,ch)) in known for p in range(3,28) for ch in 'RA')
    return jobs

pref=dict(R=list('ABCDCDBDBD'),X='- A B BC BC CC AC AB AB AB AB CC CC'.split(),
          T='- A B C BB BC BB CC AC CC AA AA AA'.split(),
          D='- - B A CC AB AA BC BC BB AB CC CC'.split(),
          G='- - - AB CC AB BC AB CC AC BB AB BC'.split())
def letter(st,l):
    x=pref[st]
    return (x[l] if l<len(x) else (list('BDCBCCDBDC') if st=='R' else ['BA','CB','AC','BA','CB'])[(l-len(x))%(10 if st=='R' else 5)]).strip('-')

def layout(K,s,p):
    name=dict(R='ARXD',X='RXD',T='RXD',D='DTG',G='DDG')[s]
    upper=state(K,s)
    M=[[] for _ in name];A=[[] for _ in name]
    for i in range(K):
        z=letter(s,i)
        assert len(z)==sum(K-1-i<h for h in upper)
        for c in z:(M if i<p else A)[ord(c)-65].append(K-1-i)
    for g,m in zip(name,M):
        anchor=Counter(state(K-2,g))
        assert not anchor-Counter(m)
        assert max(Counter(m)-anchor,default=0)<max(anchor)
        if g=='A':assert len(m)==1
        else:assert max(anchor)>=K-5
    return M,A
def prefix():
    cases=lines('low10'); out=[]
    assert Counter((i['K'],i['state']) for i in cases)==Counter((k,s) for k in range(56,180,2) for s in 'RXTDG')
    for i in cases:
        K,s,p,m,e,J,j0=(i[k] for k in ('K','state','p','cut','extra','d','j0'))
        M,A=layout(K,s,p)
        G=M[:];labels=list(enumerate([False]*len(M)))
        for g,v in enumerate(A):
            if v:
                for a in range(e):
                    part=v[a::e]
                    assert max(part)>=2*m-2
                    G.append(part);labels.append((g,g==(2 if s=='R' else 1)))
        assert J==10 and J+5<=j0<=m-2
        mask=[z[k%len(z)] for n,z in i['runs'] for k in range(n)]
        base=set()
        for pair in range(257,1025):
            band=(pair-1).bit_length()
            mark=band if pair==2**(band-1)+1 else band+1 if pair==2**band else None
            word=0
            for j,(g,isaux) in enumerate(labels):
                y=g in ([0,2] if s=='R' else [1])
                flip=g in ([0,3] if s=='R' else [2])
                bit=band+pair*y
                if mark is not None:bit+=flip+isaux*(j0-mark)
                word+=(bit%2)<<j
            base.add(word^mask[pair-1])
        assert len(base)==1
        out.append(wire(J,G,i['runs']))
    return out

if __name__=='__main__':
    rows=stages()+prefix()
    print('network count',len(rows))
    (Path.cwd()/'cases.txt').write_text('\n'.join(rows)+'\n',encoding='ascii')
