"""Verify a grouped star-tree induction by exact interval flows (stdlib only).

Run with normal assertions, e.g. python -I -S -B check_intervals.py.
The default instance uses the small support theorems and the checked
ten/eleven result. No solver or discovery code is used.
"""
from collections import Counter, deque
from json import loads
from math import comb
from pathlib import Path
import sys


class Network:
    def __init__(self,n):
        self.adj=[[] for _ in range(n)]

    def edge(self,u,v,c):
        assert c>=0
        if c:
            a=[v,c,None]
            b=[u,0,a]
            a[2]=b
            self.adj[u].append(a)
            self.adj[v].append(b)

    def fills(self,s,t,amount):
        adj=self.adj
        while amount:
            lev=[-1]*len(adj)
            lev[s]=0
            todo=deque([s])
            while todo:
                u=todo.popleft()
                for v,c,_ in adj[u]:
                    if c and lev[v]<0:
                        lev[v]=lev[u]+1
                        todo.append(v)
            if lev[t]<0:
                return False
            ptr=[0]*len(adj)
            def send(u,q):
                if u==t:
                    return q
                while ptr[u]<len(adj[u]):
                    e=adj[u][ptr[u]]
                    v,c,r=e
                    if c and lev[v]==lev[u]+1:
                        f=send(v,min(c,q))
                        if f:
                            e[1]-=f
                            r[1]+=f
                            return f
                    ptr[u]+=1
                return 0
            while amount:
                f=send(s,amount)
                if not f:
                    break
                amount-=f
        return True


def verify(d,T,groups,mask):
    n=2**(d+1)
    g=len(groups)
    assert g>0 and all(groups) and T and all(type(t) is int and t>=0 for t in T)
    assert all(type(t) is int and t>=0 for group in groups for t in group)
    assert Counter(s for k in T for s in range(k))==Counter(s for group in groups for s in group)
    assert len(mask)==n//2 and all(type(x) is int and 0<=x<1<<g for x in mask)
    rows=[c for x in mask for c in (x,x^((1<<g)-1))]
    weights={1<<j:[sum(comb(t,j-1) for t in grp) for grp in groups] for j in range(1,d+1)}
    for j in range(1,d+1):
        assert sum(weights[1<<j])==sum(comb(t,j) for t in T)
    kinds=Counter()
    for a in range(n-1):
        for b in range(a+2,n+1):
            active=[h for h,w in weights.items() if a<h<b and any(w)]
            if not active:
                kinds['flat']+=1
                continue
            if a%2==b%2==0:
                kinds['paired']+=1
                continue
            kinds['flow']+=1
            length=b-a
            # Every entry in this interval needs the same amount after scaling.
            demand=sum((h-a)*sum(weights[h]) for h in active)
            # Collapse rows of the same orientation. Identical fractional rows
            # can be recovered by dividing the flow evenly over their copies.
            types=list(Counter(rows[a:b]).items())
            cols=[]
            for h in active:
                for k,w in enumerate(weights[h]):
                    if not w:
                        continue
                    # Contributions of the two colors in the initial prefix.
                    one=sum((z>>k)&1 for z in rows[:a])
                    for bit,used in enumerate((a-one,one)):
                        cap=h//2-used
                        assert cap>=0
                        if cap:
                            cols.append((k,bit,w*length,cap))
            s=len(types)+len(cols)
            t=s+1
            flow=Network(t+1)
            for i,(_,count) in enumerate(types):
                flow.edge(s,i,count*demand)
            for u,(k,bit,w,cap) in enumerate(cols,len(types)):
                flow.edge(u,t,w*cap)
                for i,(code,count) in enumerate(types):
                    if (code>>k)&1==bit:
                        flow.edge(i,u,w*count)
            assert sum(w*c for _,_,w,c in cols)==length*demand
            assert flow.fills(s,t,length*demand),(T,d,a,b)
    assert sum(kinds.values())==n*(n-1)//2
    return dict(kinds)


def check(path):
    # Karpelevitch v2 Theorems 1.1 and 1.3, plus the ten-test certificate.
    proven={(3,(t,)) for t in range(6,8)} | {(4,(t,)) for t in range(8,10)} | {(5,(t,)) for t in range(10,12)}
    for row in loads(Path(path).read_text(encoding='utf-8')):
        d,T=row['d'],row['T']
        for group in row['groups']:
            if (d-1,tuple(sorted(group, reverse=True))) in proven:
                continue
            # All trees of height at most five work on arbitrary supports.
            rest=tuple(sorted((k for k in group if k>5), reverse=True))
            assert not rest or (d-1,rest) in proven,(d,T,rest)
        kinds=verify(**row)
        print('PASS',T,2**(d+1),kinds,flush=True)
        proven.add((d,tuple(sorted(T,reverse=True))))
    assert (6,(12,)) in proven


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Please enable Python assertions.")
    check(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'data'/'twelve.json')
