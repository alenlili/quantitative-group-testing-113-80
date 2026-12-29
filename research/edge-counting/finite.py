"""Finite subproblems. This file does not import the packing construction."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import comb
from audit import check


def normalize(rectangles):
    return tuple(sorted((max(a,b),min(a,b)) for a,b in rectangles if a*b > 1))


def area(state):
    return sum(a*b for a,b in state)


@lru_cache(None)
def options(rect):
    a,b = rect
    vertices = list(product(range(a), range(b)))
    data = set()
    for i,j in product(range(a+1),range(b+1)):
        cells = defaultdict(list)
        for u,v in vertices:
            cells[u<i,v<j].append((u,v))
        raw = [[] for _ in range(3)]
        for (x,y), edges in cells.items():
            left,right = zip(*edges)
            raw[x+y].append((len(set(left)),len(set(right))))
        data.add(tuple((area(f),normalize(f)) for f in raw))
    return sorted(data)


@lru_cache(None)
def exact(core,k):
    """Exhaustive local subset sizes. Only the isolated edges are suppressed."""
    if not core:
        return True
    if k==0 or area(core)>3**k or core[-1][0]>2**k:
        return False
    cap = 3**(k-1)
    # Merge by individual reply. Every partial child has to be searchable.
    states = {((0,()),)*3}
    for rect in reversed(core):
        nxt = set()
        for now in states:
            for contributions in options(rect):
                result = []
                for (mass,s),(extra,t) in zip(now, contributions):
                    union = tuple(sorted(s+t))
                    if mass+extra>cap or not exact(union,k-1):
                        break
                    result.append((mass+extra,union))
                else:
                    nxt.add(tuple(result))
        if not nxt:
            return False
        states = nxt
    return True


def small():
    # Full capacity is the worst case under restriction. Include unused leaves as units.
    summary = {}
    for k in range(1,4):
        s = []
        for p in range(3**k//4+1):
            for q in range((3**k-4*p)//2+1):
                state = ((2,1),)*q+((2,2),)*p
                if not exact(state,k):
                    s.append([p,q])
        summary[k] = s
    return summary


def midpoint():
    """Two certificates and one independent necessary-condition census."""
    a = [(8,1)]+[(5,1)]*3+[(1,1)]*4
    b = [(8,1),(5,1),(3,2),(3,2)]+[(1,1)]*2
    mid = [(8,1),(5,1),(5,1),(3,2)]+[(1,1)]*3
    check(Counter(a+b)==Counter(mid*2) and area(a)==area(b)==27,"not a midpoint")
    check([exact(normalize(f),3) for f in (a,b,mid)]==[True,True,False],"convexity test")
    result = {}
    for i,j in product(range(4),range(3)):
        record = [0]*4
        for u,v,d,e in product(range(1,5),range(1,5),(0,2),(0,2)):
            g = [[(4,1),(3-i,2-j)],[(4,1),(i,2-j),(3-i,j),(u,1),(v,1)],[(i,j)]]
            g[d].append((5-u,1))
            g[e].append((5-v,1))
            if max(map(area,g))>9:
                continue
            record[0] += 1
            lengths = [sorted((max(x,y) for x,y in f for _ in range(min(x,y))),
                              reverse=True) for f in g]
            if max(sum(s[:2]) for s in lengths)>7:
                continue
            record[1] += 1
            if max(sum(s[:3]) for s in lengths)>8:
                continue
            record[2] += 1
            if all(not ((4,1) in f and (2,2) in f) for f in g):
                record[3] += 1
        result[f"{i},{j}"] = record
    check([sum(col) for col in zip(*result.values())]==[31,12,4,0],"midpoint counts")
    return result


def area_obstruction(k):
    n = 2**k-1
    a = (3**k+n-1)//n
    return a-1


def f3_scope():
    """Test b2 on the matching a1-b1, a2-b2. Pooled labels count a missing edge."""
    left, right = (0,0), (0,1)
    edges = ((0,0),(1,1))
    answers = [left[i]+right[j] for i,j in edges]
    x,y = Counter(left),Counter(right)
    k = q = 1
    u,v = 2,1
    mixed = answers.count(1)
    pooled = sum(x[z]*y[1-z] for z in (0,1))
    lhs = v*sum(min(n,u) for n in x.values()) + u*sum(min(n,v) for n in y.values())
    rhs = 3**(k-q) + 2**q*u*v
    check(len(set(answers))==len(edges) and mixed<pooled and lhs>rhs, "F3 scope")
    return dict(answers=answers,mixed_edges=mixed,pooled_product=pooled,
                k=k,q=q,u=u,v=v,lhs=lhs,rhs=rhs)


def prefix(a,b):
    """Six fixed low bits on a single K_{a,b}. Every label pair is a candidate."""
    check(64 <= b <= a <= 128,"shore range")
    states = defaultdict(list)
    for u,v in product(range(64),repeat=2):
        key = tuple(((u>>j)&1)+((v>>j)&1) for j in range(6))
        x,y = len(range(u,a,64)), len(range(v,b,64))
        states[key].append((x,y))
    ok = bad = mass = blocked_under = 0
    for f in states.values():
        if area(f)>27:
            bad += 1
        elif exact(normalize(f),3):
            ok += 1
            mass += area(f)
        else:
            blocked_under += 1
    check(sum(map(area,states.values())) == a*b and len(states)==729, "prefix coverage")
    check(not blocked_under,"small-square theorem")
    obstruction = {q:max(0,a+b-128-3**(9-q)//(2**(7-q))) for q in range(3,8)}
    check(area(states[(1,)*6])>=max(a+b-64,2*(a+b-128)), "mixed obstruction")
    return dict(ok=ok,overload=bad,other_failures=blocked_under,edges_on_good_prefixes=mass,
                all_mixed=area(states[(1,)*6]),surjective_min=a+b-64,
                necessary_excess=obstruction)


def loss(m,t):
    return sum((m-2**i)*comb(t,i) for i in range((m-1).bit_length()))


def transfer_values(m,k):
    q = (m-1).bit_length()
    d = q-1
    check(m>=3 and k>=max(m-1,2*q),"transfer domain")
    t = k-q
    upper = sum((2**q-2**j)*comb(t,j) for j in range(d)) + (m-1-2**d)*comb(t,d)
    return loss(m,k-m+1), upper


def differences(m,k):
    d = (m-1).bit_length()-1
    seq = [a-b for a,b in (transfer_values(m,k+j) for j in range(d+1))]
    coeff = []
    while seq:
        coeff.append(seq[0])
        seq = [b-a for a,b in zip(seq,seq[1:])]
    return coeff


def threshold(m):
    """First shift with positive constant and nonnegative Newton coefficients."""
    def accepted(k):
        c = differences(m,k)
        return c[0]>0 and min(c)>=0
    q = (m-1).bit_length()
    lo = max(m-1,2*q)-1
    hi = lo+1
    while not accepted(hi):
        hi *= 2
    while hi-lo>1:
        mid = (hi+lo)//2
        if accepted(mid):
            hi = mid
        else:
            lo = mid
    values = differences(m,hi)
    for j in [0,1,2,8,31,hi]:
        a,b = transfer_values(m,hi+j)
        check(a-b==sum(x*comb(j,i) for i,x in enumerate(values)), "Newton identity")
    return dict(k=hi,coefficients=values)


def run():
    small_results = small()
    shapes = [(112,80),(113,80),(98,92),(99,92),(113,79),(99,91),(111,81),(101,91)]
    return dict(capacity_failures=small_results,midpoint=midpoint(),universal_upper_9=area_obstruction(9),
                f3_two_disjoint_edges=f3_scope(),
                low_six={f"{a}x{b}":prefix(a,b) for a,b in shapes},
                transfer={m:threshold(m) for m in (3,4,5,6,7,8,9,10,32,64,79,80,81,91,92,128,256)})
