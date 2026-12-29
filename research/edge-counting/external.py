"""Optional read-only replay of public results. No network, no imported project code."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from audit import check
from finite import exact, normalize, area

REVISION = "7f808141faf42eac40d00cdf3838ac7dbcc862ab"
HASHES = {
    "src/refute.cpp":"cc29fb89791052b0cb6e0c9a2a7c8652482bd2b0986957a509561eb31bea3641",
    "src/Directed.cs":"872675934cb83be615af9b981adcc8d7cb55995a211539e26b3176487bdb324c",
    "certificates/coeff.txt":"e9e76f03991f0a5850c4b76846ee24af41902c106ad449f5536782030c402428",
    "certificates/80/tree.txt":"3edbc898491b8cde49857d3adf4dfa9691eac31c53db7b7fe8d4012a7ee2c1be",
    "certificates/92/tree.txt":"7cec91f95849eadf3d28d23c62855d4d6f86a2e6c3761f54626e46a55a0043bb",
    "certificates/block.txt":"861bae4dd98f80d2b39115b5549f12f6604b40a0a6eb61e0bd678dd8e2954f5e",
}
ROOTS = ((113,80),(99,92))


def verified(path,digest):
    data = path.read_bytes()
    check(sha256(data).hexdigest()==digest,"wrong input "+path.name)
    return data


def matrix(a,b,tree,k):
    """Propagate labelled edges. Classify residual graphs without using search hints."""
    tests = {}
    for line in tree.decode("ascii").splitlines():
        h, left, right = line.split()
        h = "" if h=="-" else h
        i,j = int(left,16),int(right,16)
        check(h not in tests and 0<=i<2**a and 0<=j<2**b,"tree row")
        tests[h] = i,j
    layer = {"":list(product(range(a),range(b)))}
    seen = set()
    six = Counter()
    for t in range(k):
        later = defaultdict(list)
        for h,pairs in layer.items():
            if k==9 and t==6:
                groups = Counter()
                incident = defaultdict(list)
                for x,y in pairs:
                    incident[x].append(y)
                for neighbors in incident.values():
                    groups[tuple(sorted(neighbors))] += 1
                sizes = [(n,len(nb)) for nb,n in groups.items()]
                check(sum(len(y) for y in groups)==len({v for y in groups for v in y}),"component overlap")
                check(area(sizes)==len(pairs)<=27 and exact(normalize(sizes),3),"independent suffix")
                six["active"] += 1
                six["saturated"] += len(pairs)==27
                six["small"] += max(max(r) for r in sizes)<=2
            if h in tests:
                u,v = tests[h]
                seen.add(h)
            else:
                check(k==5 and len(pairs)==1,"missing active query")
                u,v = 0,0
            for x,y in pairs:
                digit = ((u>>x)&1) + ((v>>y)&1)
                later[h+str(digit)].append((x,y))
        layer = later
    check(seen==set(tests) and len(layer)==a*b and all(len(s)==1 for s in layer.values()),"bad witness")
    out = {s[0]:word for word,s in layer.items()}
    report = dict(words=len(out),queries=len(seen),after_six=dict(six))
    if k==9:
        rows = {}
        for q in range(3,8):
            t = 2**(7-q)
            hist = [Counter(sum(((tests["1"*j][s]>>v)&1)<<j for j in range(q))
                            for v in range(width)) for s,width in enumerate((a,b))]
            excess = sum(max(0,n-t) for f in hist for n in f.values())
            lower = a+b-128-3**(9-q)//t
            mass = sum(hist[0][r]*hist[1][2**q-1-r] for r in hist[0])
            check(excess>=lower and mass==sum(w.startswith("1"*q) for w in out.values()),
                  "inconsistent mixed path")
            rows[q] = dict(excess=excess,minimum=lower,edges=mass)
        report["mixed_path"] = rows
    return out,report


def table(path):
    data = verified(path,"e334d1ec0a0ae6605f8dd517d51518f353d146f538579e9d8fb4d056a83b3d13")
    rows = defaultdict(dict)
    for r in csv.DictReader(data.decode().splitlines()):
        k,m,n = int(r["k"]),int(r["m"]),int(r["n1"])
        if k<=8 and r["bound"]=="max" and n>=m:
            check(m not in rows[k],"duplicate frontier entry")
            rows[k][m] = n
    checks = {}
    for k in range(1,9):
        data = rows[k]
        check(set(data)==set(range(1,1+max(data))),"incomplete row")
        gaps = [data[m-1]-data[m] for m in data if m>1]
        check(all(g>=1 for g in gaps),"transfer violation")
        checks[k]=dict(entries=len(data),transfer_pairs=len(gaps),minimum_gap=min(gaps,default=None))
    return checks


def traces(prefix,a,b,directed):
    universe = set(product(range(a+1),range(b+1)))
    if not directed:
        universe = {max((i,j),(a-i,b-j)) for i,j in universe}
    buckets = defaultdict(Counter)
    for row in csv.reader(prefix.with_suffix(".states").read_text(encoding="utf-8-sig").splitlines()):
        i,j,*s = map(int,row)
        check((i,j) in universe and len(s)==4 and sorted(s)==s,"bad mixed state")
        buckets[i,j][tuple(s)] += 1
    rows = {}
    for row in csv.DictReader(prefix.with_suffix(".csv").read_text(encoding="utf-8-sig").splitlines()):
        r = int(row["takeA"]),int(row["takeB"])
        reason = row["reason"]
        check(r in universe and r not in rows,"first cut")
        count = int(row["stage7_obligations"])
        check(count==sum(buckets[r].values()),"missing descendant")
        if reason in ("answer0","answer2","answer1-part"):
            reason = "single"
        check(reason in {"single","stage7","stage8-weight"} and (reason=="stage7")==bool(count),"trace stage")
        rows[r] = (reason,frozenset(buckets[r]))
    check(set(rows)==universe,"missing first cuts")
    return rows


def replay(base,work):
    source = {}
    for key,digest in HASHES.items():
        source[key] = verified(base/key,digest)
    report = {"public_revision":REVISION}
    block,report["digit_block"] = matrix(11,11,source["certificates/block.txt"],5)
    for a,b in ROOTS:
        item = report[str(b)] = {}
        _,item["nine"] = matrix(a-1,b,source[f"certificates/{b}/tree.txt"],9)
        words = {block[i//11,j//11]+block[i%11,j%11] for i,j in product(range(a),range(b))}
        check(len(words)==a*b and (a-1)*b>3**8,"ten-test witness or endpoint lower bound")
        item["adjacent_ten"] = len(words)
    with TemporaryDirectory(dir=work) as tmp:
        scratch = Path(tmp).resolve()
        env = dict(os.environ,TMP=tmp,TEMP=tmp,TMPDIR=tmp)
        def command(argv):
            r = subprocess.run(argv,cwd=scratch,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            log = r.stdout.decode(errors="replace")
            if r.returncode:
                raise RuntimeError(log[-1600:])
            return log
        for key in ("src/refute.cpp","src/Directed.cs","certificates/coeff.txt"):
            (scratch/Path(key).name).write_bytes(source[key])
        recorded = {}
        for directed in (False,True):
            name = "directed" if directed else "primary"
            print("Replaying "+name,flush=True)
            if directed:
                win = os.name=="nt"
                csc = Path(os.environ.get("WINDIR",""))/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
                command([os.environ.get("CSC",str(csc) if win else "mcs"),"-nologo","-optimize+",
                         "-checked+","-platform:x64","-out:directed.exe","Directed.cs"])
                exe = [scratch/"directed.exe"] if win else ["mono","directed.exe"]
            else:
                exe = [scratch/"primary.exe"]
                command([os.environ.get("CXX","g++"),"-O3","-std=c++14","refute.cpp","-o",exe[0]])
            args = [*exe,"coeff.txt"]
            for a,b in ROOTS:
                args += [str(a),str(b),f"{name}-{b}"]
            log = command(args)
            check(log.count("unresolved=0")==2,"not a completed exclusion")
            for a,b in ROOTS:
                check(f"PASS K({a},{b}) > 9" in log.splitlines(),"wrong target")
                rows = traces(scratch/f"{name}-{b}",a,b,directed)
                report[str(b)][name] = dict(cuts=len(rows),counts=dict(Counter(r[0] for r in rows.values())),
                                             mixed_states=len({s for _,ss in rows.values() for s in ss}))
                if not directed:
                    recorded[b] = rows
                else:
                    for (i,j),r in rows.items():
                        check(r==recorded[b][max((i,j),(a-i,b-j))],"disagreement at root")
    return report
