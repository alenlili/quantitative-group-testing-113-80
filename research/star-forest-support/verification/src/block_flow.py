"""Exact chord verification for full paired groups. Standard library only.

Supports explicit masks and compact periodic runs. No claim is made here
about solvability of the child groups. See the paper.
"""
from collections import Counter, deque
from itertools import combinations, product
from pathlib import Path
from math import comb
from json import loads
from functools import lru_cache
import sys


def mincut(rows, cols, target):
    """rows = (mask, demand, scale), cols = (bit, colour, weight, supply)."""
    s = len(rows) + len(cols)
    t = s + 1
    graph = [[] for _ in range(t + 1)]
    def arc(u, v, cap):
        if cap:
            assert cap > 0
            graph[u].append([v, len(graph[v]), cap])
            graph[v].append([u, len(graph[u])-1, 0])
    assert sum(d for _,d,_ in rows) == sum(c for *_,c in cols) == target
    for i,(mask,demand,scale) in enumerate(rows):
        arc(s, i, demand)
        for j,(bit,colour,w,_) in enumerate(cols, len(rows)):
            if mask & bit == colour:
                arc(i, j, scale*w)
    for j,(*_,c) in enumerate(cols, len(rows)):
        arc(j, t, c)
    while target:
        q = deque([s])
        dist = [-1]*(t+1)
        dist[s] = 0
        while q:
            u = q.popleft()
            for v,_,c in graph[u]:
                if c and dist[v] < 0:
                    dist[v] = dist[u]+1
                    q.append(v)
        if dist[t] < 0:
            return tuple(mask for i,(mask,_,_) in enumerate(rows) if dist[i]>=0)
        it = [0]*(t+1)
        def push(u, f):
            if u == t:
                return f
            while it[u] < len(graph[u]):
                e = graph[u][it[u]]
                v,r,c = e
                if c and dist[v] == dist[u]+1:
                    a = push(v, min(f,c))
                    if a:
                        e[2] -= a
                        graph[v][r][2] += a
                        return a
                it[u] += 1
            return 0
        while target and (amt := push(s,target)):
            target -= amt
    return None


def explicit_runs(mask):
    """Greedily find repeats of periods up to four. Correctness needs none."""
    i = 0
    while i < len(mask):
        best = (1,1)
        for p in range(1, min(4,len(mask)-i)+1):
            q = p
            while i+q < len(mask) and mask[i+q] == mask[i+q-p]:
                q += 1
            if q >= 2*p and q > best[0]:
                best = q,p
        length,period = best
        yield length, mask[i:i+period]
        i += length


class Chords:
    def __init__(self, weights, runs):
        self.d = d = len(weights)
        self.g = g = len(weights[0])
        assert d >= 1 and g >= 1
        assert all(len(w)==g and all(type(c) is int and c>=0 for c in w)
                   for w in weights)
        self.ws = [None]+[tuple(w) for w in weights]
        self.n = n = 2<<d
        self.left = [[] for _ in range(d+1)]
        self.right = [[] for _ in range(d+1)]
        self.points = []
        self.stats = Counter()
        at = 0
        prefix = Counter()
        allbits = (1<<g)-1
        # Segment endpoints a count the prefix immediately BEFORE a row.
        # Endpoints b include the row. At each dyadic break the active set
        # changes, so split there even if the word is the same.
        for pairs,period in runs:
            assert type(pairs) is int and pairs>0 and len(period)>0
            assert all(type(x) is int and 0<=x<=allbits for x in period)
            word = tuple(y for x in period for y in (x,x^allbits))
            amt = 2*pairs
            step = len(word)
            diff = Counter(word)
            self.points.append((at, word, prefix.copy(), diff))
            for i in range(d+1):
                lo = max(at, (1<<i) if i else 0)
                hi = min(at+amt, 2<<i)
                for b in range(lo, min(hi,lo+step)):
                    self.left[i].append(range(b,hi,step))
                    self.right[i].append(range(b+1,hi+1,step))
            prefix.update({x:v*(amt//step) for x,v in diff.items()})
            prefix.update(word[:amt%step])
            at += amt
        assert at == n
        from bisect import bisect_right
        starts = [r[0] for r in self.points]
        @lru_cache(4096)
        def counts(p):
            start,word,base,diff = self.points[bisect_right(starts,p)-1]
            cycles,r = divmod(p-start, len(word))
            result = base.copy()
            if cycles:
                result.update({x:v*cycles for x,v in diff.items()})
            result.update(word[:r])
            return result, word[r-1] if p%2 else 0
        self.counts = counts

    def verify(self, *, limit=1, filters=None):
        """Return at most limit strict cuts (a,b,selected masks,gap).

        Each cut selects all rows of [a], plus the indicated masks within
        (a,b]. gap is the positive integer shortfall after multiplying by b-a.
        filters(i,j) may be used to select the active rank ranges [i,j].
        """
        errors = []
        stats = self.stats
        stats.clear()
        n,d,g = self.n,self.d,self.g
        def run(i,j):
            layers = [(1<<k,self.ws[k]) for k in range(i,j+1)]
            terms = [(h//2,1<<k,w) for h,ws in layers
                     for k,w in enumerate(ws) if w]
            mask = sum(set(bit for _,bit,_ in terms))
            mass = sum(w for _,_,w in terms)
            area = sum(2*h*w for h,_,w in terms)
            @lru_cache(512)
            def chord(a,b):
                left,odd = self.counts(a)
                right,_ = self.counts(b)
                rows = Counter()
                for code,count in right.items():
                    if count>left[code]:
                        rows[code&mask] += count-left[code]
                assert sum(rows.values())==b-a
                return b-a, area-mass*a, rows, a//2, odd if a%2 else None

            @lru_cache(4096)
            def test(P,Q):
                l1,d1,x1,z1,odd1 = chord(*P)
                l2,d2,x2,z2,odd2 = chord(*Q)
                target = l1*d2+l2*d1
                rows = [(u, x1[u]*d2+x2[u]*d1, x1[u]*l2+x2[u]*l1)
                        for u in x1.keys()|x2.keys()]
                cols = []
                for h,bit,w in terms:
                    r = (h-z1)*l2+(h-z2)*l1
                    for c in (0,bit):
                        supply = r
                        if odd1 is not None and odd1&bit == c:
                            supply -= l2
                        if odd2 is not None and odd2&bit == c:
                            supply -= l1
                        assert supply>=0
                        if supply:
                            cols.append((bit,c,w,w*supply))
                stats['direct' if P==Q else 'mixed'] += 1
                bad = mincut(rows,cols,target)
                if bad is None:
                    return True
                if P == Q:
                    chosen = set(bad)
                    demand = sum(v for u,v,_ in rows if u in chosen)
                    cap = sum(min(supply,w*sum(p for u,_,p in rows
                                    if u in chosen and u&bit==c))
                              for bit,c,w,supply in cols)
                    assert demand>cap and (demand-cap)%2==0
                    errors.append((*P,tuple(sorted(chosen)),(demand-cap)//2,mask))
                return False

            def rectangle(A,B):
                if len(errors)>=limit:
                    return
                volume = (len(A)*len(B))
                if (A[0]|B[0])%2==0:
                    stats['even']+=volume
                    return
                aa = (A[0],A[-1]) if len(A)>1 else (A[0],)
                bb = (B[0],B[-1]) if len(B)>1 else (B[0],)
                corners = list(product(aa,bb))
                for P in corners:
                    if not test(P,P) and len(errors)>=limit:
                        return
                if all(test(P,Q) for P,Q in combinations(corners,2)):
                    stats['covered']+=volume
                    stats['boxes']+=1
                    return
                stats['split']+=1
                if len(A)>=len(B):
                    k = len(A)//2
                    rectangle(A[:k],B)
                    rectangle(A[k:],B)
                else:
                    k = len(B)//2
                    rectangle(A,B[:k])
                    rectangle(A,B[k:])
            for A in self.left[i-1]:
                for B in self.right[j]:
                    rectangle(A,B)
                    if len(errors)>=limit:
                        return
        for delta in range(d):
            for i in range(1,d-delta+1):
                if filters is None or filters(i,i+delta):
                    run(i,i+delta)
                    if len(errors)>=limit:
                        return errors
        if not errors and filters is None:
            assert stats['even']+stats['covered']==sum(
                (1<<i if i else 2)*(n-(2<<i)) for i in range(d))
        return errors


def from_spec(d, groups, T=None, mask=None, runs=None):
    if T is not None:
        assert Counter(h for t in T for h in range(t))==Counter(
            h for group in groups for h in group)
    weights = [[sum(comb(h,j-1) for h in group) for group in groups]
               for j in range(1,d+1)]
    if mask is not None:
        assert runs is None
        runs = explicit_runs(mask)
    return Chords(weights,runs)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    from time import perf_counter
    root = Path(__file__).resolve().parents[1]/'data'
    for path in sys.argv[1:] or [root/'twelve.json',root/'fourteen.json']:
        for spec in loads(Path(path).read_text(encoding='utf-8')):
            start = perf_counter()
            checker = from_spec(**spec)
            errors = checker.verify()
            print("FAIL" if errors else "PASS",spec.get("T"),dict(checker.stats),
                  errors, round(perf_counter()-start,3),flush=True)
            if errors:
                sys.exit(1)
