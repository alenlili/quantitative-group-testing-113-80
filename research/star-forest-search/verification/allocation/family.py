"""Integer data for the first-pure split. A letter is one bit, A most significant."""
from math import comb
from functools import cache
from collections import Counter
from fractions import Fraction as F

T = {'R':(0,), 'X':(1,4,5,6), 'D':(2,3), 'Q':(2,2)}
starts = {
    'R': 'A B C D D C C C B B D B D C D B D C D C D B D C D C D C',
    'X': '- A B C CC BBC BCCC BAAA AAAA AAAB AABC',
    'D': '- - A BC BC AB AC AA',
    'Q': '- - BC AA AA BC BC BC',
}
period = {'R':tuple('DBCDDBCDCBDBCDCBDBCDDC'),
          'X':('AABC','ABBC','ABCC','AABC'), 'D':('BC','AB','AC'), 'Q':('AB','AC','BC')}
anchors = {'R':('O','R','X','D'), 'X':('R','X','D'), 'D':('X','D','D'), 'Q':('D','X','X')}
def header(i,k):
    if i=='R':
        if k<28:
            return '96c35eb0853ed3680e5ba4b56db5a690','254331460717650213054663'
        return 'a5c35eb085bed3600e5ba4b56db5a690','254331460707650313054663'
    if i=='Q' and k==18: return '16256350065365300356245335426530','164337405437700236260515'
    return '16256350065365300356245335426530',('254337406437611035150626' if i=='X' and k==18 else '254337406437700135150626')
def signs(i,k):
    H,E=header(i,k)
    p='096a5bc65b4a1d6b' if i=='R' else '0356245305630653'
    return [int(x,16) for x in H],[int(x) for x in E],[int(x,16) for x in p+p[::-1]]
def cut(i,k):
    if k<28:
        return k//2+int(k==18 if i=='R' else i in 'DQ' and k>18)
    if i=='X' and k in (30,32):
        return k//2+1
    return (k*(59 if i=='R' and k<98 else 56 if i=='R' else 55)+50)//100
def donor(i,k):
    return 3 if i=='R' else int(i=='X' and k>18)
def prefix(i,k):
    if i=='R' and k==30: return 'A B C D D C C C D B B B'.split()
    if k==18 and i=='R':
        return 'A B C D D C B B'.split()
    if k==18 and i=='X':
        return '- A B C CC BBB BCCC AAAA AAAA AAAB AABC'.split()
    if k<28 and i=='X':
        return '- A B C CC BBC BACC BAAA AAAA AAAB AABC'.split()
    return starts[i].split()
def label(i,k,l):
    p=prefix(i,k)
    return p[l] if l<len(p) else period[i][(l-len(p))%len(period[i])]
@cache
def blocks(i,k):
    h=cut(i,k)
    g=len(anchors[i])
    B=[[] for _ in range(g+3)]
    for l in range(min(T[i]),k-h):
        p=label(i,k,l)
        assert len(p)==sum(u<=l for u in T[i])
        for c in p:
            B[ord(c)-65].append(k-1-l)
    for x in range(h*len(T[i])):
        B[g+x%3].append(h-1-x//len(T[i]))
    assert Counter(x for b in B for x in b)==Counter(x for u in T[i] for x in range(k-u))
    for b,v in zip(B,anchors[i]):
        base=((-1,) if v=='O' else (1,4) if k==18 and v=='X' else T[v])
        D=Counter(b)
        D.subtract(k-2-u for u in base)
        assert all(z>=0 for z in D.values())
        assert all(x<k-2 for x,z in D.items() if z)
    return B
def total(i,k,j):
    return sum(comb(k-u,j) for u in T[i])
def weights(i,k,j):
    w=[sum(comb(x,j-1) for x in b) for b in blocks(i,k)]
    assert sum(w)==total(i,k,j)
    if j>4:
        w[donor(i,k)]+=sum(w[-3:])
        del w[-3:]
    return tuple(w)
@cache
def credit(x,j):
    if j<=0 or j>x:
        return 0
    a,b=credit(x-1,j-1),credit(x-2,j-1)
    return max((comb(x,j)+4*(a+b)+2)//3,comb(x-1,j-1)+2*a,2*b)
def locked(i,k,j):
    h=cut(i,k)
    return len(T[i])*comb(h,j)+credit(h-1,j-1)
def pressure(i,k):
    return sum((1<<j)*total(i,k,j) for j in range(1,5))
