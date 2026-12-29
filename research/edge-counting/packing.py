"""Exact, lazy construction for the area theorem. Python 3.10+, no dependencies.

A state counts (long side, short side, delay class) triples. A plan counts
(x, y, delay, i, j, next_delay) tests. Equal copies use consecutive labels.
Materialise only a requested branch. Big integers encode multiplicities.
"""
from collections import Counter
from math import isqrt

BASE = 49
STEPS = 25
RESERVE = 300_000_000
UNIT = (1, 1, 0)


def radius(h):
    """floor(64*(1 + (3/2)**(h/2))**2), including odd h."""
    if h < 0:
        raise ValueError("negative index")
    n, d = 3**h, 2**h
    return (64*(d+n) + isqrt(128**2*n*d)) // d


def mass(f):
    return sum(x*y*n for (x, y, _), n in f.items())


def potential(f):
    return sum(x*y*(x*y-1)*n for (x, y, _), n in f.items())


def pad(graph, k):
    """graph is a mapping from (x,y) to multiplicity."""
    state = Counter()
    for (x, y), n in graph.items():
        if min(x, y) < 1 or n < 0:
            raise ValueError("invalid rectangle")
        if n:
            state[max(x, y), min(x, y), 0] += n
    slack = 3**k - mass(state)
    if slack < 0:
        raise ValueError("too many edges")
    if slack:
        state[UNIT] += slack
    return state


def child(plan, reply, reset=False):
    if reply not in (0, 1, 2):
        raise ValueError("invalid reply")
    out = Counter()
    for (x, y, _, i, j, age), n in plan.items():
        if reply == 0:
            parts = ((x-i, y-j),)
        elif reply == 1:
            parts = ((i, y-j), (x-i, j))
        else:
            parts = ((i, j),)
        for u, v in parts:
            if u*v:
                out[max(u, v), min(u, v), 0 if reset or u*v == 1 else age] += n
    return out


def balance(state, quota=0):
    """Exact equal thirds for a large multiple of three. Produce quota units per reply."""
    target, rem = divmod(mass(state), 3)
    if rem or quota < 0:
        raise ValueError("invalid target")
    plan = Counter()
    stock = Counter()
    pivot = max(t for t, n in state.items() if n >= 3)
    X, Y, _ = pivot
    for t, n in sorted(state.items()):
        x, y, age = t
        if t == pivot:
            n -= 3
        # Classes originally below three are never needed, even for the last pair.
        pairs = n//2 if state[t] >= 3 else 0
        if n-2*pairs:
            plan[x,y,age,x,0,0] += n-2*pairs
        if pairs:
            stock[t] = pairs
    left = target
    for mixed in (False, True):
        need = quota
        for t in stock:
            x, y, age = t
            copies = min(stock[t], need)
            if copies:
                j = y-1 if mixed else 1
                plan[x,y,age,1,j,0] += copies
                plan[x,y,age,x-1,y-j,0] += copies
                left -= copies * (j+(x-1)*(y-j))
                stock[t] -= copies
                need -= copies
        if need:
            raise ArithmeticError("unit reserve exhausted")
    # The pivot supplies XY-X+t, 0 <= t <= X. Aim at the lower endpoint.
    rest = left - (X*Y-X)
    if rest < 0:
        raise ArithmeticError("insufficient pure capacity")
    for (x, y, age), n in stock.items():
        full = min(n, rest//(x*y))
        if full:
            plan[x,y,age,x,y,0] += full
            plan[x,y,age,0,0,0] += full
            rest -= full*x*y
            n -= full
        if n and rest >= y:
            i = rest//y
            plan[x,y,age,i,y,0] += 1
            plan[x,y,age,x-i,0,0] += 1
            rest -= i*y
            n -= 1
        if n:
            plan[x,y,age,x,0,0] += 2*n
    if not 0 <= rest <= X:
        raise ArithmeticError("pivot range")
    for i, j in ((rest,1), (X-rest,0), (X,Y-1)):
        plan[pivot+(i,j,0)] += 1
    return plan


def shrink(state, h):
    """One inductive step with h > 0. Input is padded to 3**(BASE+h)."""
    b, small = radius(h), radius(h-1)
    capacity = 3**(BASE+h)
    units = state[UNIT]
    if not 6*b <= units <= capacity:
        raise ValueError("bad unit count")
    plan, stock = Counter(), Counter()
    for (x, y, age), count in sorted(state.items()):
        if age:
            plan[x,y,age,x//2,0,(age+1)%3] += count
        elif x*y > 1:
            stock[x,y] = count
    # Capacity is odd. At floor(capacity/2) we still need the three batches.
    dense = 2*units < capacity
    if dense:
        for r in range(3):
            need = 6*small
            for (x, y), n in stock.items():
                copies = min(need, n)
                if copies:
                    i, j = ((x-1,y-1), (1,y-1), (1,1))[r]
                    plan[x,y,0,i,j,1] += copies
                    stock[x,y] -= copies
                    need -= copies
            if need:
                raise ArithmeticError("insufficient regular pieces")
    forced = [mass(child(plan, d)) for d in range(3)]
    bulk = sum(x*y*n for (x,y), n in stock.items())
    # Goals are in thirds of edges. A common fraction controls both orientations.
    goals = [capacity-units-3*f if dense else bulk for f in forced]
    total = goals[0]+goals[2]
    pure0 = err = 0
    for (x,y), n in stock.items():
        if not n:
            continue
        lo, residue = divmod(x*total, 3*bulk)
        # Round the aggregate number of long-side items, carrying the error.
        extra = min(n, (n*y*residue - err)//(3*bulk*y)) if residue else 0
        err += y*(3*bulk*extra - n*residue)
        for size, count in ((lo, n-extra), (lo+1, extra)):
            if not count:
                continue
            a = size*y
            to0 = min(count, max(0, (goals[0]-pure0)//(3*a))) if a else 0
            if to0:
                plan[x,y,0,x-size,0,0] += to0
                pure0 += 3*a*to0
            if count > to0:
                plan[x,y,0,size,y,0] += count-to0
    left = units
    for d, (i,j) in enumerate(((0,0),(1,0),(1,1))):
        need = capacity//3 - mass(child(plan, d))
        if need < 0:
            raise ArithmeticError("negative residual")
        if need:
            plan[1,1,0,i,j,0] += need
        left -= need
    if left:
        raise ArithmeticError("unused units")
    return plan


def contract(state):
    """Six-copy split, preserving exact area, with a balanced small residue."""
    plan = Counter()
    residue = Counter()
    excess = mass(state) - RESERVE
    for (x,y,age), n in sorted(state.items()):
        batches = min(n//6, excess//(6*x*y))
        if batches:
            excess -= 6*x*y*batches
            plan[x,y,age,0,0,0] += batches
            plan[x,y,age,x,y,0] += batches
            for i in (x//2, (x+1)//2):
                for j in (y//2, (y+1)//2):
                    plan[x,y,age,i,j,0] += batches
        if n-6*batches:
            residue[x,y,age] += n-6*batches
    if not 0 <= excess < 6*384:
        raise ArithmeticError("unexpected residual mass")
    plan.update(balance(residue))
    return plan


def slots(state, depth):
    """Canonical ternary prefix intervals of nonunits, followed by local binary tests.

    Return (prefix length, first prefix as a base-3 integer, count, type).
    Unused leaves, in order, are for the isolated edges.
    """
    groups = sorted(((x-1).bit_length()+(y-1).bit_length(), (x,y,t), n)
                    for (x,y,t), n in state.items() if x*y > 1)
    occupied = 0
    for cost, t, n in reversed(groups):
        size = 3**cost
        if cost > depth or occupied+n*size > 3**depth:
            raise ArithmeticError("Kraft bound")
        yield depth-cost, occupied//size, n, t
        occupied += n*size


def start(graph, k):
    h = k-BASE-1
    b = radius(h)
    if any(n and x*y > b for (x,y), n in graph.items()):
        raise ValueError("outside sufficient regime")
    return balance(pad(graph, k), 6*b)
