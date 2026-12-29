"""Recompile from source, run serially, reject partial results."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

from .audit import check_pages, root_counts
from .certificate import DATA, ROOT, require


class Runner:
    def __init__(self, work):
        self.work = work
        self.seconds = {}
        self.cpp = os.environ.get("CXX", "g++")
        self.env = dict(os.environ, TMP=str(work), TEMP=str(work), TMPDIR=str(work))

    def run(self, name, cmd, *, cwd=ROOT, env=None, expected=0):
        print(f"  {name}", flush=True)
        start = time.perf_counter()
        result = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                env=env or self.env)
        self.seconds[name] = round(time.perf_counter()-start, 3)
        (self.work / f"{name}.log").write_bytes(result.stdout)
        text = result.stdout.decode("utf8", errors="replace")
        if result.returncode != expected:
            raise ValueError(f"{name} exited {result.returncode}\n{text[-3000:]}")
        return text

    def compile(self, name, source):
        binary = self.work / (name + (".exe" if os.name == "nt" else ""))
        self.run("build-" + name, [self.cpp, "-std=c++14", "-O3", "-Wall", "-Wextra",
                                  "-pedantic", source, "-o", binary])
        return binary

    def csharp(self, name, source):
        windows = os.name == "nt"
        default = (Path(os.environ.get("WINDIR", "")) / "Microsoft.NET" /
                   "Framework64" / "v4.0.30319" / "csc.exe") if windows else "mcs"
        compiler = os.environ.get("CSC", str(default))
        binary = self.work / (name + ".exe")
        self.run("build-" + name, [compiler, "-nologo", "-optimize+", "-checked+",
                                  "-platform:x64", "-out:" + str(binary), source])
        return [binary] if windows else [os.environ.get("MONO", "mono"), binary]

    def primary(self, cases, directed=False):
        name = "directed" if directed else "refute"
        exe = (self.csharp(name, ROOT/"src"/"Directed.cs") if directed else
               [self.compile(name, ROOT/"src"/"refute.cpp")])
        command = exe + [DATA/"coeff.txt"]
        for c in cases:
            command.extend([str(c.n), str(c.b), self.work/f"{name}-{c.b}"])
        log = self.run(name, command)
        require(log.count("unresolved=0") == len(cases), "incomplete root census")
        results = {}
        for c in cases:
            require(log.splitlines().count(f"PASS K({c.n},{c.b}) > 9") == 1, "wrong proof target")
            trace = root_counts(c, self.work/f"{name}-{c.b}", directed)
            print(f"    {c.n} x {c.b}  {trace[0]['census']}", flush=True)
            results[c.b] = trace
        return results

    def compact(self, cases):
        exe = self.compile("sweep", ROOT/"src"/"sweep.cpp")
        pages = {}
        for c in cases:
            text = self.run(f"sweep-{c.b}", [exe, DATA/"coeff.txt", str(c.n), str(c.b),
                                             c.path/"route.txt", "--pages"])
            require(text.splitlines()[-1] == f"PASS K({c.n},{c.b}) > 9", "compact proof incomplete")
            pages[c.b] = check_pages(c, text)
        return pages

    def compare(self, cases, primary, directed):
        """Rebuild the original checkers, without writing to the snapshot."""
        for c in cases:
            old = ROOT/"history"/"snapshot"
            if c.b == 92:
                old = old/"case-99-92"
            tag = f"old-{c.b}"
            cpp = self.compile(tag, old/"verify.cpp")
            log = self.run(tag, [cpp, old/"coeff.txt"])
            require(f"VERIFIED: M(K_{c.n},{c.b}) > 9" in log, "legacy target mismatch")
            first = re.search(r"root cuts (\d+) passed first filter (\d+) needed recursion (\d+) unresolved 0", log)
            second = re.search(r"level 8 cut pairs (\d+) sent to level 7 (\d+)", log)
            require(first and second and list(map(int, first.groups()+second.groups())) ==
                    primary[c.b][0]["census"][:5], "legacy primary mismatch")
            audit = self.csharp(tag+"-directed", old/"Replay.cs")
            output = self.work/(tag+".csv")
            old_log = self.run(tag+"-directed", audit + [old/"coeff.txt", output])
            require(f"PASS: no nine-test strategy for K({c.n},{c.b})" in old_log, "legacy directed")
            csv = (self.work / f"directed-{c.b}.csv").read_text(encoding="utf-8-sig")
            require(csv == output.read_text(encoding="utf-8-sig") and
                    len(directed[c.b][1]) == len(csv.splitlines())-1, "changed directed rows")
            if c.b == 92:
                self.run("old-partition", [sys.executable, "-IB", old/"crosscheck.py", output])
                self.run("old-tree", [sys.executable, "-IB", old/"strategy.py"])
            else:
                self.run("old-block", [sys.executable, "-IB", old/"upper.py"])
            sweep = self.compile(tag+"-sweep", old/f"Sweep{c.n}.cpp")
            prior = self.run(tag+"-sweep", [sweep, old/"coeff.txt", old/f"Route{c.n}.txt", "--pages"])
            current = (self.work / f"sweep-{c.b}.log").read_text()
            require(check_pages(c, prior) == check_pages(c, current), "changed compact pages")

    def lean(self, cases):
        lean = os.environ.get("LEAN", "lean")
        version = self.run("lean-version", [lean, "--version"])
        require("version 4.24.0," in version, "use Lean 4.24.0")
        # Compile an isolated copy. Neither old oleans nor an inherited search path
        # should discharge an import. Keep paths relative for readMasks/include_str.
        proof = self.work / "formal"
        proof.mkdir()
        shutil.copytree(DATA, self.work/"certificates")
        env = dict(self.env, LEAN_PATH=str(proof))
        totals = {}
        for name in ("Basis", "Boundaries", "Routing", "Sieve"):
            source = name + ".lean"
            shutil.copyfile(ROOT/"formal"/source, proof/source)
            log = self.run(name, [lean, "-j1", "-o", name+".olean", "./"+source], cwd=proof, env=env)
            reports = [s for s in log.splitlines() if "axioms" in s]
            require(reports and "warning:" not in log and "error:" not in log, f"inspect {name}")
            for line in reports:
                if "does not depend on any axioms" not in line:
                    axioms = re.search(r"depends on axioms: \[([^]]+)\]", line)
                    require(axioms and set(axioms[1].split(", ")) <=
                            {"propext", "Classical.choice", "Quot.sound"}, line)
            totals[name] = len(reports)
        if cases:
            shutil.copyfile(ROOT/"formal"/"ReadPages.lean", proof/"ReadPages.lean")
            for c in cases:
                log = self.run(f"parse-{c.b}", [lean, "-j1", "--run", "./ReadPages.lean",
                                               self.work/f"sweep-{c.b}.log"], cwd=proof, env=env)
                counts = " ".join(str(c.pages[str(k)][1]) for k in [7, 6, 5])
                require(log.strip() == "parsed " + counts, "different Lean page counts")
        return totals

    def reject_bad_inputs(self, directed):
        def binary(name):
            return self.work/(name + (".exe" if os.name == "nt" else ""))

        truncated = self.work/"truncated.txt"
        truncated.write_bytes((DATA/"coeff.txt").read_bytes()[:500])
        self.run("truncated", [binary("refute"), truncated, "113", "80", self.work/"invalid"],
                 expected=2)
        # Syntactically valid columns, with no diversity to prove the auxiliary bounds.
        lines = (DATA/"coeff.txt").read_text().splitlines()
        lines[2:52] = [lines[2]]*50
        weak = self.work/"weak.txt"
        weak.write_text("\n".join(lines)+"\n", encoding="ascii")
        log = self.run("weak", [binary("refute"), weak, "99", "92", self.work/"weak"],
                       expected=2)
        require("unproved auxiliary exclusion" in log, "unexpected weak-certificate result")
        self.run("wrong-route", [binary("sweep"), DATA/"coeff.txt", "99", "92",
                                DATA/"80/route.txt"], expected=1)
        log = self.run("positive-control", [binary("refute"), DATA/"coeff.txt", "1", "1",
                                          self.work/"tiny"], expected=1)
        require("INCONCLUSIVE" in log and "PASS" not in log, "false exclusion")
        if directed:
            cmd = [self.work/"directed.exe"]
            if os.name != "nt":
                cmd.insert(0, os.environ.get("MONO", "mono"))
            self.run("truncated-directed", cmd+[truncated, "113", "80", self.work/"bad"],
                     expected=2)
