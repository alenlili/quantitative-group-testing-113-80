"""Offline replay. Uses the Python standard library and a C++14 compiler."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import os
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ALLOC = HERE/"allocation"


def checksums():
    names = set()
    for row in (ROOT/"SHA256SUMS").read_text(encoding="ascii").splitlines():
        d, name = row.split("  ")
        assert name not in names and "\\" not in name
        assert (ROOT/name).resolve().is_relative_to(ROOT)
        assert sha256((ROOT/name).read_bytes()).hexdigest() == d, name
        names.add(name)
    present = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
               if p.is_file() and "__pycache__" not in p.parts}
    # The repository also carries the downloadable copy next to the papers.
    present.discard("star-forest-search.zip")
    assert present == names | {"SHA256SUMS"}, present.symmetric_difference(names | {"SHA256SUMS"})
    print("checksums", len(names), "pass")


def local_cuts():
    _,_,p=signs('X',28)
    assert p[0]==p[-1]==0
    assert p[:2].count(3)==1 and p[:10].count(5)==3 and p[:22].count(6)==5
    assert sum(x>=4 for x in p[:30])==16
    assert len(charts.vertices(charts.ineq('X',6)))==4
    assert all({((x>>i)^(x>>j))&1 for x in p}=={0,1}
               for i in range(3) for j in range(i))
    # Rational endpoints in Theorem 16 and Corollary 17.
    for a,b in ((25,81),(33,91)):
        assert 100**100>2**b*a**a*(100-a)**(100-a)
    assert 7**1000<2**486*5**1000
    assert 7*1007**20>8*1000**20
    D=2**18
    assert 16*D**5<2**(D//200) and (D+1)**1000<2*D**1000


def run(name,rows,path,expected):
    compiler=os.environ.get('CXX','g++')
    exe=path/(name+('.exe' if os.name=='nt' else ''))
    flags=['-std=c++14','-O3']
    if os.name=='nt':flags+=['-static']
    subprocess.run([compiler,*flags,str(ALLOC/(name+'.cpp')),'-o',str(exe)],check=True)
    buf=''.join(' '.join(str(a) for a in row)+'\n' for row in rows)
    p=subprocess.run([str(exe)],input=buf,text=True,stdout=subprocess.PIPE)
    lines=p.stdout.strip().splitlines()
    print('\n'.join(x for x in lines if not x.startswith('block ')),flush=True)
    p.check_returncode()
    assert any(x==expected or x.startswith(expected+' ') for x in lines),expected


def verify_allocation(path):
    global axes, basis, charts, heads, signs, weights
    sys.path.insert(0, str(ALLOC))
    import axes, basis, charts, heads, weights
    from family import signs
    local_cuts()
    print('axes',axes.verify(),'bank',basis.direct())
    print('budget size groups cuts suffix_nodes min_prefix')
    for (k,n),g in heads.G.items():heads.prove(k,n,g)
    weights.balance()
    print("small high ranks",weights.small(),"rank 5 rays",weights.edge5(),"Pascal bounds",weights.interior(),flush=True)
    run('seeds',basis.seeds(),path,'seeds 22')
    run('low',weights.low(),path,'low blocks 20')
    jobs=list(charts.arguments())
    assert len(jobs)==175
    run('period',jobs,path,'period charts '+str(len(jobs)))
    print('allocation checks pass', flush=True)


def main():
    if not __debug__:
        raise SystemExit("Run without optimization")
    if sys.argv[1:] not in ([], ["--check-only"]):
        raise SystemExit("Usage: python -I -B -S verify.py [--check-only]")
    checksums()
    if sys.argv[1:]:
        return
    with TemporaryDirectory(prefix="forest-check-") as tmp:
        verify_allocation(Path(tmp))
    sys.path.insert(0, str(HERE))
    import criteria as C
    import test_boundary
    import test_rules
    import test_critical
    import test_empty_tail
    import test_interface
    test_interface.run()
    z = json.loads((HERE/"two-marks-10.json").read_text(encoding="utf-8"))
    m, load = C.verify_table(z["k"], z["a"], z["frontier"])
    assert m == ["0", "1"] and load == z["a"]
    w = C.expand(z["k"], z["a"], z["frontier"])
    assert C.check_words(z["k"], z["a"], w) == 37465
    print("two-marks-10.json", m, "words", sum(load))
    test_rules.run()
    test_empty_tail.run()
    test_critical.run()
    test_boundary.run()
    checksums()
    print("VERIFIED star-forest-search")


if __name__ == "__main__":
    main()
