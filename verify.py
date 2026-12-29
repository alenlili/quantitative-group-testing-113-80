"""Offline verifier for two fixed-shore boundaries. Run from any directory."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True

from src.audit import agree
from src.certificate import ROOT, read_cases, require, validate
from src.origin import verify_source, verify_table
from src.runner import Runner
from src.witness import verify_witness


def verify(args, work):
    runner = Runner(work)
    chosen = [c for c in read_cases() if args.case in ("both", str(c.b))]
    validate(chosen)
    run_directed = args.directed or args.compare or args.all
    report = {}
    if args.all or args.compare or args.history:
        print(runner.run("history", [sys.executable, "-IB", ROOT/"history"/"restore.py"]).strip())
    if args.all or args.tests:
        runner.run("unit", [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
    if args.archive:
        verify_source(args.archive)
    if args.table:
        verify_table(args.table)
    for c in chosen:
        result = verify_witness(c)
        report[str(c.b)] = {"witness": result}
        print(f"  K({c.a},{c.b}) {result['leaves']} distinct words at depth 9. "
              f"K({c.n},{c.b}) {result['adjacent_leaves']} at depth 10.", flush=True)
    if not args.quick:
        main = runner.primary(chosen)
        pages = runner.compact(chosen)
        for c in chosen:
            report[str(c.b)].update(primary=main[c.b][0], compact=pages[c.b])
        if run_directed:
            directed = runner.primary(chosen, directed=True)
            for c in chosen:
                agree(c, main[c.b], directed[c.b])
                report[str(c.b)]["directed"] = directed[c.b][0]
                print(f"  b={c.b} all directed rows and mixed grandchildren agree")
        if args.tests or args.all:
            runner.reject_bad_inputs(run_directed)
        if args.compare:
            runner.compare(chosen, main, directed)
        if len(chosen) == 2:
            def states(c):
                return {s for block in main[c.b][2].values() for s in block}
            common = states(chosen[0]) & states(chosen[1])
            print(f"  Distinct depth-7 root states shared by both examples: {len(common)}")
    if args.lean or args.all:
        counts = runner.lean([] if args.quick else chosen)
        print(f"  Lean axiom reports {counts}. Full replay premise remains external.")
    reference = ROOT/"evidence"/"checks.json"
    if reference.is_file():
        expected = json.loads(reference.read_text(encoding="utf8"))
        for batch, sections in report.items():
            for name, output in sections.items():
                require(output == expected[batch][name], f"trace drift for b={batch} {name}")
    for name, data in [("checks", report), ("seconds", runner.seconds)]:
        (work/f"{name}.json").write_text(json.dumps(data, indent=2, sort_keys=True)+"\n",
                                         encoding="utf8", newline="\n")
    if args.quick:
        print("PASS witnesses and requested diagnostics only. No negative replay.")
    else:
        for c in chosen:
            print(f"PASS n(9,{c.b}) = {c.a}   M(K_{c.n},{c.b}) = 10   [computer-assisted]")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=["both", "80", "92"], default="both")
    parser.add_argument("--quick", action="store_true", help="skip all native refuters")
    parser.add_argument("--directed", action="store_true", help="cross-check with checked C#")
    parser.add_argument("--lean", action="store_true", help="build both formal cases with Lean 4.24.0")
    parser.add_argument("--history", action="store_true", help="verify both historical chains")
    parser.add_argument("--tests", action="store_true", help="add unit and applicable negative tests")
    parser.add_argument("--all", action="store_true", help="add directed, Lean, history and tests")
    parser.add_argument("--compare", action="store_true", help="add directed and rebuild the historical native programs")
    parser.add_argument("--archive", type=Path, help="optional finite-evidence-1.0.0.zip")
    parser.add_argument("--table", type=Path, help="optional fixed-shore-evidence-1.0.0.zip")
    parser.add_argument("--keep", type=Path, help="new directory for binaries, logs, traces and timings")
    args = parser.parse_args()
    if args.quick and (args.directed or args.compare or args.all):
        parser.error("--quick cannot include native checks")
    if args.keep:
        work = args.keep.resolve()
        work.mkdir(parents=True, exist_ok=False)
        verify(args, work)
    else:
        with TemporaryDirectory(prefix="qgt-") as d:
            verify(args, Path(d).resolve())


if __name__ == "__main__":
    main()
