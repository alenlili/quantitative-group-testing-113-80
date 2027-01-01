"""Polytope generators for the period tests. Rows mean coeff · w >= last."""
from family import *
from itertools import combinations
from math import lcm

def ineq(i,j):
    if i!='R':
        if j==5:
            return ((3,0,0,1),(0,25,0,7),(0,0,50,13))
        return ((3,0,0,1),(-31,0,0,-15),(0,11,0,3),(0,0,23,5))
    if j==5:
        return ((1,0,0,0,0),(-5,0,0,0,-1),(0,9,0,0,2),(0,-100,0,0,-27),
                (0,0,10,0,3),(0,0,-3,0,-1),(0,0,0,-20,-9),(5,0,0,5,2),(46,0,0,23,10),(30,30,0,0,7))
    return ((1,0,0,0,0),(-2,0,0,0,-1),(0,9,0,0,2),(0,-100,0,0,-29),
            (16,0,50,0,15),(3,0,-3,0,-1),(0,0,0,80,7),(0,0,0,-50,-23),
            (5,0,0,5,2),(0,50,0,50,17))

def vertices(E):
    g=len(E[0])-1
    V=set()
    for rows in combinations(E,g-1):
        A=[list(map(F,r)) for r in rows+((1,)*(g+1),)]
        for j in range(g):
            t=next((h for h in range(j,g) if A[h][j]),None)
            if t is None:
                break
            A[t],A[j]=A[j],A[t]
            A[j]=[x/A[j][j] for x in A[j]]
            for h in range(g):
                if h!=j:
                    A[h]=[x-A[h][j]*y for x,y in zip(A[h],A[j])]
        else:
            w=tuple(a[-1] for a in A)
            if all(sum(x*y for x,y in zip(w,c))>=c[-1] for c in E):
                assert min(w)>=0 and sum(w)==1
                V.add(w)
    return sorted(V)
def memberships(i,k,j,w):
    if j==5 and i=='R' and k<28:
        return []
    return [r for r in ineq(i,j) if sum(x*y for x,y in zip(w,r))<sum(w)*r[-1]]
def charts():
    # modes 0 = P, 1 = H, 2 = P+H; 3 = t=32; 4 = angular; 5 = extra pressure
    for i in 'RX':
        for j in (5,6):
            for w in vertices(ineq(i,j)):
                yield (0,i,28,w,0)
                for k in ([18,28] if i=='R' and j==6 else [28]):
                    yield (1 if j==5 else 2,i,k,w,0)
                    for c in ([3] if i=='R' else [0,1]):
                        state=i if c else 'D'
                        yield (3 if j==5 else 4,state,k,w,(F(2,7)*w[c] if c==1 else F(9,100)) if j==5 else w[c]/5)
    for k in range(18,28,2):
        w=weights('R',k,5)
        for mode in (0,1,3):
            yield (mode,'R',k,w,F(locked('R',k,5),sum(w)) if mode==3 else 0)
    for i,k in (('R',18), ('D',18), ('D',20), ('X',18)):
        j=k//2
        w=weights(i,k,j)
        yield (5,i,k,w,F(locked(i,k,j),sum(w)))

def arguments():
    for t,i,k,V,d in charts():
        w=[F(v,sum(V)) for v in V]
        W=lcm(d.denominator,*(x.denominator for x in w))
        s=[int(x*W) for x in w]
        m=int(d*W)
        H,E,P=signs(i,k)
        c=donor(i,k)
        assert m<=s[c]
        yield (t,len(w),m,len(w)-1-c,*s[::-1],*H,*P)
if __name__=='__main__':
    for args in arguments():
        print(*args)
