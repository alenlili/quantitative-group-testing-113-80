"""Exact support induction with repeated grouped cuts. Standard library only."""
from pathlib import Path
from json import loads
from functools import lru_cache
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from check_intervals import verify

def main(files,last):
    known={(3,(t,)) for t in (6,7)} | {(4,(t,)) for t in (8,9)} | {(5,(t,)) for t in (10,11)}
    for path in files:
        for spec in loads(Path(path).read_text(encoding="utf-8")):
            d=spec['d']
            T=tuple(sorted(spec['T'],reverse=True))
            @lru_cache(None)
            def solves(seq):
                if not seq or max(seq)<=5:
                    return True
                for r,pack in known:
                    if r!=d-1 or max(seq) not in pack:
                        continue
                    rest=list(seq)
                    for height in pack:
                        if height not in rest:
                            break
                        rest.remove(height)
                    else:
                        if solves(tuple(rest)):
                            return True
                return False
            for part in spec['groups']:
                assert solves(tuple(part)),(T,d,part)
            kinds=verify(**spec)
            known.add((d,T))
            if T==(2*d,):
                # Alternating first question at the following odd budget.
                known.add((d,(2*d+1,)))
            print("PASS",T,2**(d+1),kinds,flush=True)
    assert (last//2,(last,)) in known

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Python assertions are required.")
    if len(sys.argv)>1:
        main(sys.argv[2:],int(sys.argv[1]))
    else:
        main([here.parent/'data'/f for f in ('twelve.json','fourteen.json')],14)
