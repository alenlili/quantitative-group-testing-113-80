"""Check the output of the constructor using separate arithmetic and vertex splitting."""
from collections import Counter
from fractions import Fraction
from math import isqrt
from random import Random
from itertools import product

import packing as algo


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def size(f):
    return sum(v*a*b for (a,b,_), v in f.items())


def energy(f):
    return sum(v*a*b*(a*b-1) for (a,b,_), v in f.items())


def radius(h):
    # Largest integer N with N <= 64*(1+sqrt(t))**2, by a rational comparison.
    t = Fraction(3,2)**h
    def allowed(n):
        a = max(Fraction(0), Fraction(n,64)-1-t)
        return a*a <= 4*t
    lo, hi = 0, 256*int(t+1)
    while hi-lo > 1:
        m = (lo+hi)//2
        if allowed(m):
            lo = m
        else:
            hi = m
    return lo


def legal(f, h):
    b = radius(h)
    counts = Counter()
    for (x,y,r), n in f.items():
        check(x >= y >= 1 and n > 0 and 0 <= r <= 2, "bad component")
        check(10*x*y <= (10,15,12)[r]*b, "delayed size")
        counts[r] += n
    check(counts[1] <= 36*b and counts[2] <= 54*b, "delayed count")
    check(f[1,1,0] >= 6*b and size(f) == 3**(49+h), "inductive reserve")


def split(f, plan, forget=False):
    consumed = Counter()
    answers = [Counter() for _ in range(3)]
    for (x,y,r,i,j,s), n in plan.items():
        check(0 <= i <= x and 0 <= j <= y and n > 0 and 0 <= s <= 2, "invalid cut")
        consumed[x,y,r] += n
        for a, b in product(range(2),repeat=2):
            u, v = ((x-i,i)[a], (y-j,j)[b])
            if u and v:
                if u < v:
                    v, u = u, v
                answers[a+b][u,v,0 if forget or u == 1 else s] += n
    check(consumed == f, "missing or reused copies")
    for d, g in enumerate(answers):
        check(3*size(g) == size(f), "inexact child area")
        check(g == algo.child(plan,d,forget), "inconsistent response")
    return answers


def exact_units(h, units):
    """Fill the nonunit mass with stars without changing the requested unit count."""
    b = radius(h)
    whole, tail = divmod(3**(49+h)-units, b)
    f = Counter({(1,1,0):units})
    if tail == 1:
        # Replace B+1 by (B-1)+2, both nonunits.
        check(whole >= 1, "one edge cannot be a nonunit")
        whole -= 1
        f[b-1,1,0] += 1
        tail = 2
    if whole:
        f[b,1,0] += whole
    if tail:
        f[tail,1,0] += 1
    legal(f,h)
    check(f[1,1,0] == units, "unit count drift")
    return f


def odd_capacity():
    """Read the number of reserved rectangles from the actual query plan."""
    rows = []
    for h in (1,2,7,22,51):
        middle = (3**(49+h)-1)//2
        quota = 18*radius(h-1)
        for u,expected in ((middle-1,quota),(middle,quota),(middle+1,0)):
            f = exact_units(h,u)
            plan = algo.shrink(f,h)
            reserved = sum(n for (_,_,_,_,_,age),n in plan.items() if age==1)
            check(reserved==expected, "wrong half-capacity branch")
            for g in split(f,plan):
                legal(g,h-1)
            rows.append(dict(h=h,units=f[1,1,0],reserved=reserved))
    return rows


def check_slots(f, depth):
    seen = Counter()
    occupied = 0
    for length, start, n, t in algo.slots(f, depth):
        x,y,_ = t
        check(0 <= length <= depth and start+n <= 3**length, "prefix overflow")
        span = 3**(depth-length)
        check(start*span == occupied, "prefix interval overlap or gap")
        a = b = 1
        while a < x:
            a *= 2
        while b < y:
            b *= 2
        check(a*b <= 2**(depth-length), "binary suffix too short")
        occupied += span*n
        seen[t] += n
    seen[1,1,0] = f[1,1,0]
    check(seen == f and size(f) == 3**depth, "terminal accounting")


def exercise(graph, h, routes):
    state = algo.pad(graph,50+h)
    first = split(state,algo.start(graph,50+h))
    for g in first:
        legal(g,h)
    count = 1
    peak = max(map(len,first))
    for route in routes:
        stream = iter(route)
        f = first[next(stream)]
        for j in range(h,0,-1):
            kids = split(f,algo.shrink(f,j))
            count += 1
            for g in kids:
                legal(g,j-1)
                peak = max(peak,len(g))
            f = kids[next(stream)]
        f0 = Counter()
        for (x,y,r), n in f.items():
            f0[x,y,0] += n
        f = f0
        for i in range(25):
            kids = split(f,algo.contract(f))
            count += 1
            for g in kids:
                check(4*energy(g) <= energy(f) + 512*(300_000_000+6*384),
                      "potential inequality")
                peak = max(peak,len(g))
                if i == 24:
                    check(3*energy(g) <= 2*3**24, "terminal potential")
                    check_slots(g,24)
            f = kids[next(stream)]
    return dict(h=h, depth=h+50, area=size(state), checked_plans=count,
                largest_number_of_types=peak)


def local_identities():
    check(3**25 * 384 * 3**24 + 4**25*192*(300_000_000+6*384)
          < Fraction(2,3)*4**25*3**24, "numerical constant")
    for h in range(101):
        b = radius(h)
        check(algo.radius(h)==b and 3**(2*(49+h)) >= 10**8*b**5, "radius or capacity")
        if h:
            delta = 3*radius(h-1) - 2*b
            check(delta >= 0 and delta**2 >= 36*b, "loss margin")
    rectangles = 0
    for y in range(1,isqrt(384)+1):
        for x in range(y,384//y+1):
            a = x*y
            if a > 1:
                check(2*3**((x-1).bit_length()+(y-1).bit_length()) <= 3*a*(a-1),
                      "coding cost")
            for t in range(x+1):
                p = [(t,1),(x-t,0),(x,y-1)]
                check(sum(i*j for i,j in p)==sum((x-i)*(y-j) for i,j in p)==a-x+t,
                      "three-copy adjustment")
            p = [(0,0),(x,y)] + list(product((x//2,(x+1)//2),(y//2,(y+1)//2)))
            cuts = Counter((x,y,0,i,j,0) for i,j in p)
            for g in split(Counter({(x,y,0):6}),cuts):
                check(2*energy(g)<=3*a*(a-1), "six-copy contraction")
            rectangles += 1
    return rectangles


def run():
    rng = Random(1315)
    reports = {}
    def routes(h):
        return [[i]*(26+h) for i in range(3)] + [[rng.randrange(3) for _ in range(26+h)]]
    for x,y in [(112,80),(98,92),(113,80),(99,92),(113,79),(99,91),(111,81),(101,91)]:
        h = 0
        while radius(h) < x*y:
            h += 1
        n = 3**(50+h)//(x*y)
        reports[f"{x}x{y}"] = dict(copies=n,padding=3**(50+h)%(x*y),
                                       **exercise({(x,y):n},h,routes(h)))
    b = radius(5)
    # Exact fill with many rare types and a frequent pivot, plus sparse and star extremes.
    mixture = {(x,y):1+(x+y)%3 for y in range(1,isqrt(b)+1) for x in range(y,b//y+1)}
    mixture[b,1] += (3**55-sum(x*y*n for (x,y),n in mixture.items()))//b
    for name, graph in [("diverse",mixture),("sparse",{(13,3):2}),
                        ("stars",{(b,1):3**55//b}),("perfect",{(27,9):3**50})]:
        reports[name] = exercise(graph,5,routes(5))
    return dict(small_shapes=local_identities(),paths_per_input=4,instances=reports,
                odd_capacity=odd_capacity())
