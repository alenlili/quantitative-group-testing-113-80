"""Exact grouped verification with a common 3*2^(s-1) head per colour.
Use --portable for the standard-library implementation of the F1 test.
"""
from bisect import bisect_right
from collections import Counter
from functools import lru_cache
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path
import json,sys
TOOLS=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(TOOLS/'src'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from block_flow import mincut
from check_base11 import credit
DEF={'R':(0,), 'A':(-1,), 'X':(1,3), 'T':(1,4), 'D':(2,4), 'G':(3,3),
     'V':(1,5),'W':(2,5),'Y':(3,4,4)}
def heights(d,name):
    return [2*d-x for x in DEF[name]]

@lru_cache(None)
def bound(k,r):
    assert r>=0
    if r==0 or k<r:return 0
    m=comb(k,r)
    a,b=bound(k-1,r-1),bound(k-2,r-1)
    return max((m+4*a+4*b+2)//3,comb(k-1,r-1)+2*a,2*b)

def specification(obj,known):
    d,state,T,G,names,A,b,lender,runs=(obj[x] for x in
        ('d','state','T','groups','names','aux','head','donor','runs'))
    n=2<<d
    q=d-1
    assert d>=12 and T==heights(d,state) and len(G)==len(names) and len(G)>lender>=0
    assert all((s,'R') in known for s in range(11,d))
    assert all(g and all(type(t) is int and t>=0 for t in g) for g in G+A)
    assert Counter(t for g in G+A for t in g)==Counter(t for h in T for t in range(h))
    for base,g in zip(names,G):
        assert (q,base) in known
        seed=heights(q,base)
        assert not Counter(seed)-Counter(g)
        top=max(Counter(g)-Counter(seed),default=-1)
        assert max(seed)<=2*q+1 and top<2*q
        if top>5:
            # Credit upper bound checked separately in each rank and group.
            assert all(sum(comb(t,j) for t in seed)>=credit(q,j,top) for j in range(1,q+1))
    h=max(t for g in A for t in g)
    s=b.bit_length()-1
    assert b==3<<(s-1) and 4<=s<q
    if s>4:
        for g in A:
            assert max(g)>=2*s
            # Heights > 2s also solvable on the padded head by alternating higher budgets.
            assert s<=11 or (s,'R') in known
    columns=[]
    for j in range(1,d+1):
        t=1<<j
        weights=[sum(comb(k,j-1) for k in u) for u in G+A]
        if j<=s+1:
            for bit,w in enumerate(weights):
                if w:columns.append((j,bit,w,0,n if bit<len(G) else 2*b))
        else:
            z=bound(h,j-1)
            assert weights[lender]>=z
            weights[lender]-=z
            for bit in range(len(G)):
                if weights[bit]:columns.append((j,bit,weights[bit],0,n))
            locked=sum(weights[len(G):])+z
            if locked:columns.append((j,lender,locked,2*b,n))
        assert sum(w for r,_,w,_,_ in columns if r==j)==sum(comb(k,j) for k in T)
    bits=len(G)+len(A)
    assert sum(a for a,_ in runs)==n//2
    assert all(type(a)is int and a>0 and v and all(type(i)is int and 0<=i<1<<bits for i in v)
               for a,v in runs)
    return d,bits,columns,runs

def portable(d,g,columns,runs):
    # Uniform real rows grouped by sign pattern and prefix zone.
    n=2<<d
    zones=sorted({z for j,k,w,l,r in columns for z in (l,r)})
    breaks=sorted(set(zones)|{1<<i for i in range(1,d+1)})
    left=[[] for _ in range(d+1)]
    right=[[] for _ in range(d+1)]
    seg=[]
    at=0
    base=Counter()
    for qty,pat in runs:
        stop=at+2*qty
        word=[z for x in pat for z in (x,x^((1<<g)-1))]
        k=len(word);offset=0
        while at<stop:
            end=min(stop,breaks[bisect_right(breaks,at)])
            zone=zones[bisect_right(zones,at)-1]
            band=max(0,at.bit_length()-1)
            pattern=[(zone,word[(offset+i)%k]) for i in range(k)]
            seg.append((at,pattern,base.copy(),Counter(pattern)))
            for p in range(at,min(at+k,end)):
                left[band].append(range(p,end,k))
                right[band].append(range(p+1,end+1,k))
            length=end-at
            base.update({x:y*(length//k) for x,y in Counter(pattern).items()})
            base.update(pattern[:length%k])
            at=end
            offset+=length
    assert at==n
    starts=[z[0] for z in seg]
    @lru_cache(8192)
    def prefix(a):
        u,pat,B,Q=seg[bisect_right(starts,a)-1]
        times,rem=divmod(a-u,len(pat))
        D=B.copy()
        if times:D.update({x:y*times for x,y in Q.items()})
        D.update(pat[:rem])
        return D
    stats=Counter()
    def span(lo,hi):
        terms=[(1<<j,1<<i,w,l,r) for j,i,w,l,r in columns if lo<=j<=hi]
        mask=sum(set(bit for t,bit,w,l,r in terms))
        @lru_cache(1024)
        def vector(a,b):
            # Remove fixed prefixes, keeping separate demands to each zone.
            L=b-a
            P=prefix(a);Q=prefix(b)
            M=Counter()
            for (z,k),v in (Q-P).items():M[z,k&mask]+=v
            cap=[]
            for t,bit,w,l,r in terms:
                if a<l:z0=z1=(t-l)//2
                else:
                    z1=t//2-sum(cnt for (z,k),cnt in P.items() if k&bit)
                    z0=t-a-z1
                cap.extend([z0,z1])
            demand={z:sum(w*(t-a-L*int(z<l)) for t,bit,w,l,r in terms) for z in zones[:-1]}
            return L,M,cap,demand
        @lru_cache(16000)
        def joint(p,q):
            l,x,c,h=vector(*p)
            m,y,u,v=vector(*q)
            # Flatten all columns by making a bit for every distinct row-column incidence.
            cols=[]
            permitted=[]
            for idx,(t,bit,w,a,b) in enumerate(terms):
                for colour in (0,bit):
                    r=2*idx+int(colour!=0)
                    total=w*(c[r]*m+u[r]*l)
                    if total:
                        permitted.append((bit,colour,a,b))
                        z=1<<(len(permitted)-1)
                        cols.append((z,z,w,total))
            rows=[]
            for z,k in x.keys()|y.keys():
                val=x[z,k]*v[z]+y[z,k]*h[z]
                if val<0:return False
                code=sum(1<<r for r,(bit,colour,a,b) in enumerate(permitted)
                           if a<=z<b and k&bit==colour)
                rows.append((code,val,x[z,k]*m+y[z,k]*l))
            total=sum(r[1] for r in rows)
            assert total==sum(c[-1] for c in cols)
            stats['direct' if p==q else 'mix']+=1
            return mincut(rows,cols,total) is None
        def rect(A,B):
            corners=list({(a,b) for a in (A[0],A[-1]) for b in (B[0],B[-1])})
            if all(joint(p,q) for p,q in combinations_with_replacement(corners,2)):
                stats['covered']+=len(A)*len(B);return
            assert len(A)>1 or len(B)>1,(A[0],B[0])
            if len(A)>len(B):
                j=len(A)//2;rect(A[:j],B);rect(A[j:],B)
            else:
                j=len(B)//2;rect(A,B[:j]);rect(A,B[j:])
        for A in left[lo-1]:
            for B in right[hi]:
                rect(A,B)
    for lo in range(1,d+1):
        for hi in range(lo,d+1):span(lo,hi)
    assert stats['covered']==(n*n-4)//3
    return stats

def verify(path,oracle=None,selected=None,limit=None):
    known={(11,c) for c in 'RAXTDG'}
    stats=Counter()
    graph=[json.loads(row) for row in Path(path).read_text(encoding='utf8').splitlines() if row]
    for item in sorted(graph,key=lambda z:(z['d'],z['state'])):
        d,s=item['d'],item['state']
        if limit and d>limit:continue
        spec=specification(item,known)
        if not selected or (d,s)==selected:
            if oracle:
                assert not oracle.verify(*spec),(d,s)
                data=oracle.stats
            else:data=portable(*spec)
            stats.update(data)
            print('PASS',d,s,item['head'],data['covered']+data.get('even',0),flush=True)
        known.add((d,s))
        if s=='R':known.add((d,'A'))
    print('TOTALS',dict(stats),flush=True)
    return known

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    path=Path(sys.argv[1])
    opts={'limit':int(sys.argv[2])}
    if '--portable' in sys.argv:
        verify(path,**opts)
    else:
        from fast import Oracle
        with Oracle() as oracle:verify(path,oracle,**opts)
