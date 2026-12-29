"""Verify the public snapshots without Git, or reconstruct either checkout or both Git histories."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
TIPS = {"main": "597fceac05f844a3d5aff905b8ba9ece825ecb07",
        "original-92": "4702ab8543e1495855b13d61e7056933a8abc775"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def path_parts(name):
    parts = name.split("/")
    check(all(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", x) for x in parts), "bad path")
    return parts


def record(db, kind, data):
    header = f"{kind} {len(data)}\0".encode("ascii")
    oid = hashlib.sha1(header + data).hexdigest()
    check(db.setdefault(oid, (kind, data)) == (kind, data), "conflicting Git objects")
    return oid


def make_tree(db, names):
    files, dirs = {}, {}
    for name, oid in names.items():
        head, sep, tail = name.partition("/")
        if sep:
            dirs.setdefault(head, {})[tail] = oid
        else:
            files[head] = oid
    check(files.keys().isdisjoint(dirs), "file/directory conflict")
    entries = {name: ("100644", oid) for name, oid in files.items()}
    for name, children in dirs.items():
        entries[name + "/"] = ("40000", make_tree(db, children))
    raw = b"".join(f"{mode} {n.rstrip('/')}\0".encode("ascii") + bytes.fromhex(oid)
                   for n, (mode, oid) in sorted(entries.items()))
    return record(db, "tree", raw)


def verify():
    index = json.loads((HERE / "catalog.json").read_text(encoding="utf8"))
    check(index["tips"] == TIPS, "tips changed")
    db, blobs, used = {}, {}, set()
    inventory = {p.relative_to(HERE).as_posix() for folder in ("snapshot", "variants")
                 for p in (HERE / folder).rglob("*") if p.is_file()}
    check(inventory == index["sha256"].keys(), "changed historical file inventory")
    for name, digest in index["sha256"].items():
        path = HERE.joinpath(*path_parts(name))
        check(path.resolve().is_relative_to(HERE) and not path.is_symlink(), "unexpected link")
        content = path.read_bytes()
        check(hashlib.sha256(content).hexdigest() == digest, f"changed bytes in {name}")
        blobs[name] = record(db, "blob", content)
    versions = index["versions"]
    for line, tip in TIPS.items():
        rev = tip
        while rev:
            v = versions[rev]
            check(rev not in used and v["lineage"] == line, "wrong parent chain")
            used.add(rev)
            raw = v["raw_commit"]
            check(record(db, "commit", raw.encode()) == rev, "commit ID mismatch")
            head = raw.split("\n\n", 1)[0].splitlines()
            parents = [s[7:] for s in head if s.startswith("parent ")]
            check(len(parents) <= 1, "unexpected historical merge")
            names = v["files"]
            for path in names:
                path_parts(path)
            tree = make_tree(db, {p: blobs[x] for p, x in names.items()})
            check(head[0] == "tree " + tree and tree == v["tree"], "tree mismatch " + rev)
            for who in ["author", "committer"]:
                dt = datetime.fromisoformat(v[who+"_date"])
                field, = [s for s in head if s.startswith(who+" ")]
                check(field.endswith(f" {int(dt.timestamp())} {dt:%z}"), "date mismatch")
            if line == "main":
                event = v["github_activity"]
                check(event["ref"] == "refs/heads/main" and
                      event["before"] == (parents or ["0"*40])[0], "activity link mismatch")
            rev = parents[0] if parents else None
    check(used == versions.keys() and len(used) == 10, "unlinked version")
    check(set(blobs) == {x for v in versions.values() for x in v["files"].values()},
          "unreferenced payload")
    print(f"Verified {len(versions)} commits, {len(inventory)} stored files, {len(db)} Git objects")
    return db, blobs, versions


def restore_tree(dest, revision, db, blobs, versions):
    rev = TIPS.get(revision, revision)
    check(rev in versions, "use main, original-92 or a full commit ID")
    dest.mkdir(parents=True, exist_ok=False)
    for name, source in versions[rev]["files"].items():
        path = dest.joinpath(*path_parts(name))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(db[blobs[source]][1])
    print(f"Restored {rev} into {dest}")


def restore_git(dest, db):
    dest.mkdir(parents=True, exist_ok=False)

    def git(*args, data=None):
        return subprocess.check_output(["git", "-C", dest, *args], input=data)

    git("init", "-q", "--bare", "--initial-branch=main", "--object-format=sha1")
    for oid, (kind, content) in db.items():
        result = git("hash-object", "-w", "-t", kind, "--stdin", data=content)
        check(result.decode().strip() == oid, "Git object mismatch")
    for name, tip in TIPS.items():
        git("update-ref", "refs/heads/" + name, tip)
    git("fsck", "--full", "--strict")
    print(f"Restored both historical branches into {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--tree", nargs=2, metavar=("REVISION", "NEW_DIR"))
    group.add_argument("--git", type=Path, metavar="NEW_BARE_REPO")
    args = parser.parse_args()
    objects, paths, commits = verify()
    if args.tree:
        restore_tree(Path(args.tree[1]), args.tree[0], objects, paths, commits)
    if args.git:
        restore_git(args.git, objects)
