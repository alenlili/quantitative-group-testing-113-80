"""Integer checks for the two grouped cuts, independent of the search."""
from itertools import product
from collections import Counter
from math import comb

first = [[9],[8],[7,6],[5],[4],[3,2,1,0]]
mask1 = [0,30,59,11,24,8,48,40,38,38,28,49,60,4,16,19,18,42,34,34,5,34,1,5,10,47,34,1,34,5,34,5]
nested = [[6,1,0],[5,3,2],[5,3],[4,2,1],[4,0]]
mask2 = [0,26,3,22,24,12,16,16,14,13,23,1,6,14,13,7]

def verify(T,groups,mask):
    n = 2*len(mask)
    assert n&(n-1)==0
    assert Counter(t for ts in groups for t in ts)==Counter(r for t in T for r in range(t))
    assert all(0<=x<1<<len(groups) for x in mask)
    labels = [y for x in mask for y in (x,x^((1<<len(groups))-1))]
    checks=0
    for j in range(1,n.bit_length()-1):
        h=2**j
        W=sum(comb(t,j) for t in T)
        coeff=[sum(comb(t,j-1) for t in ts) for ts in groups]
        assert sum(coeff)==W
        # Each digit selects neither color, color 0, color 1, or both.
        menus=set()
        for p in product(range(4),repeat=len(groups)):
            # equivalence of choices giving identical per-label weights
            menu=tuple(sum(c for i,c in enumerate(coeff) if (p[i]>>((x>>i)&1))&1) for x in labels)
            menus.add(menu)
        print(T,n,j,coeff,len(menus),flush=True)
        for weights in menus:
            # Sorted order permits checking only pairs of flat-block endpoints.
            for R in range(1,h+1):
                for t in range(1,n-h+1):
                    q=t*W
                    b=t+R
                    demand=sum(max(0,b*z-q) for z in weights[h:h+t])
                    present=sum(min(q,b*z) for z in weights[h-R:h])
                    assert present >= demand,(j,R,t,weights,present,demand)
                    checks+=1
    return checks

if __name__=='__main__':
    assert __debug__
    for args in [([7,6],nested,mask2),([10],first,mask1)]:
        print("PASS",verify(*args),flush=True)
