"""Reproduce this note. Run without options for the independent offline part."""
import argparse
import json
import sys
from pathlib import Path
import unittest
sys.dont_write_bytecode = True

import audit
import catalogue
import external
import finite
import test_math

HERE = Path(__file__).resolve().parent


def compare(filename,result):
    expected = json.loads((HERE/"evidence"/filename).read_text(encoding="utf-8"))
    converted = json.loads(json.dumps(result))
    if expected != converted:
        raise ValueError("different result for "+filename)
    print("PASS "+filename,flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--public",type=Path,help="path to the pinned public repository checkout")
    p.add_argument("--table",type=Path,help="path to pareto_sb.csv in the pinned Zenodo data")
    p.add_argument("--scratch",type=Path,help="existing directory for temporary compiler output")
    args = p.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromModule(test_math)
    if not unittest.TextTestRunner().run(suite).wasSuccessful():
        raise SystemExit(1)
    family = audit.run()
    compare("construction.json",family)
    print(sum(d["checked_plans"] for d in family["instances"].values()),
          "sampled query plans and",len(family["odd_capacity"]),
          "half-capacity cases with all three children checked")
    compare("finite.json",finite.run())
    compare("catalogue.json",catalogue.run())
    if args.table:
        compare("frontiers.json",external.table(args.table.resolve()))
    if args.public:
        work = args.scratch.resolve() if args.scratch else None
        compare("replay.json",external.replay(args.public.resolve(),work))
    else:
        print("Published nine-test replay omitted. Supply --public to run both external solvers.")


if __name__=="__main__":
    main()
