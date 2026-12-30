"""Verifier for the effective induction. Includes all even 56 <= K <1024.
Flags --small checks the lower part with the F5 flow verifier.
No SAT, stochastic routines, or floating-point operations.
"""
import sys,json
from pathlib import Path
from math import comb
from functools import lru_cache
from collections import Counter
TOOLS=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(Path(__file__).resolve().parent))
from weights import code,DEF
from check_window import bound
sys.setrecursionlimit(6000)
STATES='RXTDG'
STATS=Counter()
WORD=['123456789abcdef123456789abcdef123456789abcdef123456789abcdef',
      '891e276ac43dbf5846b92feda3715c21eabfc798465d3d1c27f43985bae6',
      '385649efdab27c1cd891e3f46275ba95c46f1b87ea2d3a846d7132c9f5eb',
      'c2e9f3a78db16459e576fa3b18c4d258a4716bcef293dfe39876bc421a5d',
      'b721ec854afd963f285acb376d194e7f34dbe21859a6c194ac85f62bde37',
      '8e5cf6a791b3d422c8eb6a4379d51f4675a2cde9b138ff28aeb5c693d471']
@lru_cache(None)
def choose(n):
    a=[1]
    for i in range(n):a.append(a[-1]*(n-i)//(i+1))
    return a
def C(n,k):
    return choose(n)[k] if 0<=k<=n else 0
def yletter(s):return 2 if s=='R' else 1
def isY(s,g):return g in ((0,2) if s=='R' else (1,))
def sign(s,g):return g in ((0,3) if s=='R' else (2,))
def bulk(w,L,r):
    t=1<<r
    return ((t//4-2)*68*(135*w[r-1]-1000*L[r-1])*(3*t//4-3)
           >=(2*t+2)*100000*(sum(w[1:r+1])+sum(L[1:r+1])*(3*t//4-3)))

class State:
    def __init__(self,K,s,p,m,J):
        self.K=K;self.s=s;self.p=p;self.m=m;self.J=J;self.g=4 if s=='R' else 3
        self.main=[[] for _ in range(self.g)];self.aux=[[] for _ in range(self.g)]
        assert 13<=p<K and 5<=J<m<K//2-1
        for l in range(K):
            for ch in code(s,l):(self.main if l<p else self.aux)[ord(ch)-65].append(K-1-l)
        self.w=[sum(C(K-u,j) for u in DEF[s]) for j in range(K//2+1)]
        j0=K//4+1
        if s=='R':
            while 2*sum(self.full(j0)[::2])<self.w[j0]:j0+=1
            assert 2*sum(self.full(j0-1)[::2])<self.w[j0-1]
        assert J+5<=j0<=m-2
        self.j0=j0
    def totals(self,groups,j):
        return [sum(C(k,j-1) for k in u) for u in groups]
    def full(self,j):
        return self.totals([a+b for a,b in zip(self.main,self.aux)],j)
    def core(self,marker):
        K,s,w,m,J,j0=self.K,self.s,self.w,self.m,self.J,self.j0
        k=yletter(s)
        assert marker and not Counter(marker)-Counter(self.aux[k])
        W0=[0]*len(w);loans=[0]
        for j in range(1,len(w)):
            # Only nonempty donor batches incur a loan.
            z=[bound(u[0],j-1) if j>m and u else 0 for u in self.aux]
            lock=len(DEF[s])*C(K-self.p,j)+sum(z)
            loans.append(lock)
            if j>m:
                # R: each of B C D contains a tree of height >= K-4.
                if s=='R':assert lock<=C(K-4,j-1),(K,s,j,'resource')
                else:assert 1000*lock<=135*w[j],(K,s,j,'resource')
            if m-1<=j<=m+2:
                b=self.full(j);a=self.totals(self.aux,j)
                assert sum(a)+sum(z)==lock
                if s=='R':
                    b[1]+=b[3];a[1]+=a[3];z[1]+=z[3]
                assert all(128*(x+y)<=u for u,x,y in zip(b[:3],a[:3],z[:3])),(K,s,j,'lock')
            if j>J:
                assert bulk(w,loans if j>=m else W0,j),(K,s,j,'bulk')
                STATS['bulk']+=1
            if J<=j<=j0+1:
                d=sum(C(h,j-1) for h in marker)
                if j>=j0-1:
                    assert d*32<=w[j] and (d<<j)>=2*w[j],(K,s,j,'clone')
                if j<j0:
                    # Compare with fixed main mass of the same letter, not with Walsh.
                    e=sum(C(h,j-1) for h in self.main[k])
                    assert (min(d,e)<<j)>=(j-1)*w[j],(K,s,j,'spacing')
                    if s=='R' and (j0-j)%2 and 100*d>3*w[j]:
                        a,b,c,f=self.full(j)
                        assert 4*(min(a+d,c-d)+min(b,f))>=w[j],(K,s,j,'split')
                STATS['clone']+=1
            if j>=j0:assert 4*w[j-1]<=5*w[j]<=15*w[j-1],(K,s,j,'ratio')
        STATS['states']+=1

    def small(self,item,oracle):
        # The complete bands meeting only prefix intervals.
        J=self.J
        assert self.j0==item['j0'] and self.K==item['K'] and self.s==item['state']
        assert J==10
        e=item['extra'];assert e in (1,2)
        groups=self.main.copy();tag=[(g,False) for g in range(self.g)]
        for g,u in enumerate(self.aux):
            if not u:continue
            for i in range(e):
                v=u[i::e];assert v and v[0]>=2*self.m-2
                groups.append(v);tag.append((g,g==yletter(self.s)))
        self.core(self.aux[yletter(self.s)])
        def expected(i):
            u=(i-1).bit_length()
            if i==1<<u:h=u+1
            elif i==(1<<(u-1))+1:h=u
            else:h=0
            word=0
            for bit,(g,mark) in enumerate(tag):
                x=(u%2)^int(isY(self.s,g) and i%2)
                if h:x^=int(sign(self.s,g))^int(mark and (h-self.j0)%2)
                word|=x<<bit
            return word
        runs=item['runs']
        seq=[]
        for pairs,word in runs:
            assert type(pairs) is int and pairs>0 and word
            assert all(type(v) is int and 0<=v<1<<len(groups) for v in word)
            seq.extend(word[i%len(word)] for i in range(pairs))
        assert len(seq)==1<<J
        assert len({expected(i)^seq[i-1] for i in range(1+(1<<(J-2)),1+(1<<J))})==1
        if oracle:
            terms=[]
            for j in range(1,J+1):
                for i,v in enumerate(self.totals(groups,j)):
                    if v:terms.append((j,i,v,0,2<<J))
            assert not oracle.verify(J,len(groups),terms,runs),(self.K,self.s)
            STATS.update(oracle.stats)

    def walsh(self):
        s,J=self.s,self.J
        groups=self.main.copy()
        tags=[(g,-1) for g in range(self.g)]
        k=yletter(s)
        marker=[self.aux[k][0]]
        self.core(marker)
        tags.append((k,-2));groups.append(marker)
        for g,u in enumerate(self.aux):
            v=u[int(g==k):]
            if not v:continue
            n=min(15,sum(h>=2*self.m-2 for h in v))
            assert n
            for a in range(n):
                groups.append(v[a::n]);tags.append((g,a))
        # Character h on the h-th landmark, no extra bit on regular pairs.
        ws=[self.totals(groups,j) for j in range(1,J+2)]
        X=sum(1<<i for i,(g,r) in enumerate(tags) if not isY(s,g))
        Y=((1<<len(tags))-1)^X
        for idx,word in enumerate(WORD):
            z=[0]
            for h in range(1,J+2):
                v=0
                for i,(g,r) in enumerate(tags):
                    b=sign(s,g)
                    if r==-2 and (h-self.j0)%2:b=not b
                    if r>=0 and (h&int(word[15*g+r],16)).bit_count()%2:b=not b
                    if b:v|=1<<i
                z.append(v)
            if self.accept(z,X,Y,ws):
                STATS['table'+str(idx)]+=1
                return True
        return False
    def accept(self,z,X,Y,ws):
        for j,w in enumerate(ws,1):
            total=self.w[j];assert sum(w)==total
            def wt(v):return sum(t for i,t in enumerate(w) if (v>>i)&1)
            x=wt(X);y=total-x
            assert 2*x>=total and 3*y>=total
            if j<5:
                # K1 can be globally complemented to force distance >=1/2 on pairs 1,2 at j=1.
                for h in range(1,len(z)):
                    for l in range(h):
                        v=z[h]^z[l]
                        d=wt(v);e=wt(v^Y)
                        if 3*min(d,e,total-d,total-e)<total:return False
            else:
                v=z[j];a=wt(v&X);b=wt(v&Y)
                if 2*max(a,x-a,b,y-b)>total or 4*(min(a,x-a)+min(b,y-b))<total:return False
                for l in range(1,len(z)):
                    if j==l:continue
                    v=z[j]^z[l];d=wt(v);e=wt(v^Y)
                    if (min(d,e,total-d,total-e)<<j)<(j-1)*total:return False
        return True

def verify_small(path,oracle):
    raw=[json.loads(s) for s in path.read_text(encoding='utf8').splitlines() if s]
    R={(item['K'],item['state']):item for item in raw}
    assert len(raw)==len(R)==310
    for K in range(56,180,2):
        for s in STATES:
            item=R[K,s]
            State(K,s,item['p'],item['cut'],item['d']).small(item,oracle)
        if K%20==0:print('through',K,dict(STATS),flush=True)
    print('prefix',dict(STATS),flush=True)

def verify_walsh(first=180,last=1022):
    for K in range(first,last+1,2):
        for s in STATES:
            p=16 if s=='R' else 19
            v=State(K,s,p,(K+2)//3,(K-1).bit_length()+3)
            assert v.walsh(),(K,s,'Walsh')
        if K%100==0:print('through',K,dict(STATS),flush=True)
    print('middle',dict(STATS),flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    if '--small' in sys.argv:
        from fast import Oracle
        with Oracle() as o:verify_small(TOOLS/'data'/'low10.jsonl',o)
    else:verify_walsh()
