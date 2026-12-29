"""Build the full <=3-round catalogue bottom up, independently of finite.exact.

States include single edges at intermediate levels. In each context a triple
of child IDs represents one joint cut, with the pure answers interchangeable.
"""
from functools import lru_cache
from itertools import product
from collections import Counter
from audit import check

UNIT = (1,1)


def edges(g):
    return sum(a*b for a,b in g)


def pack(*rects):
    return tuple(sorted((max(a,b),min(a,b)) for a,b in rects if a*b))


def full(cores,k):
    return {r*(UNIT,)+s for s in cores for r in range(3**k-edges(s)+1)}


def layer(prev,k):
    child = sorted(prev)
    index = {f:i for i,f in enumerate(child)}

    @lru_cache(None)
    def add(piece):
        return tuple(index.get(tuple(sorted(old+piece)),-1) for old in child)

    types = []
    for x in range(2,2**k+1):
        for y in range(1,x+1):
            if x*y>3**k:
                break
            cuts = set()
            for i,j in product(range(x+1),range(y+1)):
                p = pack((i,j))
                m = pack((x-i,j),(i,y-j))
                q = pack((x-i,y-j))
                if p in index and q in index and m in index:
                    cuts.add((p,m,q))
            if cuts:
                types.append((x*y,(x,y),[(add(p),add(m),add(q)) for p,m,q in cuts]))
    types.sort(reverse=True)
    cores = set()

    def append(start,room,core,choices):
        cores.add(tuple(sorted(core)))
        for pos in range(start,len(types)):
            cost,r,cuts = types[pos]
            if cost>room:
                continue
            children = set()
            for p,m,q in cuts:
                for i,j,l in choices:
                    a = p[i]
                    if a<0:
                        continue
                    b = m[j]
                    if b<0:
                        continue
                    c = q[l]
                    if c>=0:
                        children.add((a,b,c) if a<=c else (c,b,a))
            if children:
                append(pos,room-cost,core+(r,),children)

    empty = index[()]
    append(0,3**k,(),{(empty,empty,empty)})
    return cores


def run():
    out = {}
    current = {(),(UNIT,)}
    for k in range(1,4):
        core = layer(current,k)
        current = full(core,k)
        count = 0
        for state in core:
            for x,y in set(state):
                if y==1:
                    continue
                rest = list(state)
                rest.remove((x,y))
                after = tuple(sorted(rest+[(x+1,y-1)]))
                check(after in core,"contextual transfer failed")
                count += 1
        check(len(core)==(0,2,22,5616)[k] and len(current)==(0,6,89,29109)[k],
              "unexpected exact state count")
        def covers(f):
            return sum(a*b for a,b in f)>3**k or f in current
        for p in range(3**k//4+1):
            for q in range((3**k-4*p)//2+1):
                f = ((2,1),)*q+((2,2),)*p
                check(covers(f)==(k!=2 or p!=2),"bounded square classification")
        # Sharp universal cutoff D_k for k<=3. All components up to this size are stars.
        cutoff = (0,2,2,3)[k]
        for i in range(3**k//3+1 if cutoff==3 else 1):
            for j in range((3**k-3*i)//2+1):
                check(((2,1),)*j+((3,1),)*i in core,"small star cutoff")
        out[k] = dict(cores=len(core),with_units=len(current),transfers=count,
                      by_length=dict(sorted(Counter(map(len,core)).items())),
                      universal_cutoff=cutoff)
    a = ((5,1),)*3+((8,1),)
    b = ((3,2),)*2+((5,1),(8,1))
    mid = ((3,2),(5,1),(5,1),(8,1))
    check(a in core and b in core and mid not in core,"three-test hole")
    return out
