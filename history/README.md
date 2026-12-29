# Public history and exact recovery

[Current result](../README.md) · [Frozen main tree](snapshot/README.md) · [Imported 92 tree](snapshot/case-99-92/README.md) · [Object index](catalog.json) · [Attribution](../NOTICE.md)

The starting point is [alenlili/quantitative-group-testing-113-80 at 597fcea](https://github.com/alenlili/quantitative-group-testing-113-80/tree/597fceac05f844a3d5aff905b8ba9ece825ecb07) on the default branch `main`. Its 34 regular files are preserved byte for byte in [snapshot](snapshot/), including the earlier import of the second project. The two independent lineages contain six and four commits. Both original tips are parents of the local integration commit.

## Original integration commit

The [complete Git bundle](unified-nine.bundle) preserves the local merge `fe48762874e3edba21712c5c42e748bd68fee1fb` and both parent chains. Its first parent is the previous public main tip and its second parent is the original 92-item tip. The web publication on `main` has its own GitHub commit date. The merge date records local integration only.

From the repository root, recover the exact integration in a separate directory.

```sh
git clone -b unified-nine history/unified-nine.bundle ../unified-nine
git -C ../unified-nine fsck --full --strict
git -C ../unified-nine log -1 --format="%H %P"
```

The bundle SHA-256 is `f8f5b0da7559a6016143f40ff26ba61b8fff77febab0b361c4f5e61f2b16e9f5`. The web edition adds the bundle, this recovery note and a binary file attribute. All code, proofs, certificates and historical payloads match the local merge.

## What the dates mean

The Git columns reproduce the author and committer fields of the original objects in their recorded UTC+08:00 offset. The last time column uses UTC. Every link in a commit column names the original repository and SHA. The file counts are totals at that revision.

### 80-item project and subsequent import

The [repository API](https://api.github.com/repos/alenlili/quantitative-group-testing-113-80) recorded repository creation at 2026-12-26 14:11:18 UTC. The [activity feed](https://api.github.com/repos/alenlili/quantitative-group-testing-113-80/activity?per_page=100) records creation of `main` at the first SHA below. The [public events feed](https://api.github.com/repos/alenlili/quantitative-group-testing-113-80/events?per_page=100) also returned public branch CreateEvent `31451195475` at 14:12:28 UTC on that date. The one-second difference is preserved. The following rows use branch activity timestamps, including the first push of the imported files at `bdea4ab`. The [Releases](https://github.com/alenlili/quantitative-group-testing-113-80/releases) and [tags](https://github.com/alenlili/quantitative-group-testing-113-80/tags) lists were empty at the 2026-12-29 UTC check. A branch update is distinct from a GitHub Release.

| Commit | Files | Author (+08) | Committer (+08) | GitHub activity (UTC) | Event and ID |
|---|---:|---|---|---|---|
| [`d42d356db7`](https://github.com/alenlili/quantitative-group-testing-113-80/commit/d42d356db77725de6cf8ed4d5315c14a65b00c8f) | 8 | 2026-12-26 22:12:24 | 2026-12-26 22:12:24 | 2026-12-26 14:12:27 | branch_creation 56790252374 |
| [`37cda986b5`](https://github.com/alenlili/quantitative-group-testing-113-80/commit/37cda986b594c7b467cb520832af5e37ce362e7a) | 11 | 2026-12-27 10:14:02 | 2026-12-27 10:14:02 | 2026-12-27 02:14:04 | push 56880228307 |
| [`6babcef8a1`](https://github.com/alenlili/quantitative-group-testing-113-80/commit/6babcef8a1b87e1ebc6bbab86868441ab4fd5720) | 13 | 2026-12-27 11:16:47 | 2026-12-27 11:16:47 | 2026-12-27 03:16:49 | push 56887115467 |
| [`46c02a900b`](https://github.com/alenlili/quantitative-group-testing-113-80/commit/46c02a900b6a67000f14bae9c84a2382b324dad7) | 17 | 2026-12-28 09:17:22 | 2026-12-28 09:17:22 | 2026-12-28 01:17:24 | push 57046756659 |
| [`bdea4ab80d`](https://github.com/alenlili/quantitative-group-testing-113-80/commit/bdea4ab80dbbe811b627a4cda7bf7ec27887052d) | 34 | 2026-12-28 21:05:42 | 2026-12-28 21:05:42 | 2026-12-28 13:05:50 | push 57141241200 |
| [`597fceac05`](https://github.com/alenlili/quantitative-group-testing-113-80/commit/597fceac05f844a3d5aff905b8ba9ece825ecb07) | 34 | 2026-12-28 21:06:24 | 2026-12-28 21:06:24 | 2026-12-28 13:06:25 | push 57141334704 |

### Original 92-item project

The public `main` lineage of `alenlili/quantitative-group-testing-99-92` began with [the initial nine-file commit](https://github.com/alenlili/quantitative-group-testing-99-92/tree/16f81f71cb645ddf8f0312621b4333cbad3e340b). The anonymous checkout of the first commit is recorded at **2026-12-26 17:28:34 UTC** (27 December at UTC+08:00). The fifth column uses the clone entries in the original public-checkout HEAD reflogs, converted from Unix seconds on the observing machine. The observations are summarized without local identities or paths. They give upper bounds on when each revision was publicly visible. Exact push times for that repository are unknown. Historical GitHub URLs may return 404, as the repository and public API did during the 2026-12-29 UTC check. There is no inferred deletion date or separate Release date. The signed Git objects establish content and Git dates. They do not independently attest to the observation times.

| Commit | Files | Author (+08) | Committer (+08) | Publicly observed by (UTC) | Evidence |
|---|---:|---|---|---|---|
| [`16f81f71cb`](https://github.com/alenlili/quantitative-group-testing-99-92/commit/16f81f71cb645ddf8f0312621b4333cbad3e340b) | 9 | 2026-12-27 01:28:09 | 2026-12-27 01:28:09 | 2026-12-26 17:28:34 | clone at 1798306114 |
| [`8276afaf5a`](https://github.com/alenlili/quantitative-group-testing-99-92/commit/8276afaf5a26cd78fa0c67c09abd5145cb312372) | 11 | 2026-12-27 10:20:50 | 2026-12-27 10:20:50 | 2026-12-27 02:21:18 | clone at 1798338078 |
| [`16c4faecc0`](https://github.com/alenlili/quantitative-group-testing-99-92/commit/16c4faecc002329f4d14ec80419846cf4d4a3ca4) | 13 | 2026-12-27 11:25:29 | 2026-12-27 11:25:29 | 2026-12-27 03:26:04 | clone at 1798341964 |
| [`4702ab8543`](https://github.com/alenlili/quantitative-group-testing-99-92/commit/4702ab8543e1495855b13d61e7056933a8abc775) | 17 | 2026-12-28 09:14:20 | 2026-12-28 09:14:20 | 2026-12-28 01:14:52 | clone at 1798420492 |

The original 92 tip `4702ab8543e1495855b13d61e7056933a8abc775` is pinned by the [baseline README](snapshot/README.md). Fourteen of its seventeen files are identical to the imported copies. Three documents had link edits during import. Their [originals](variants/original-92/) and the [two earlier main READMEs](variants/main/) supply every additional blob required by all ten revisions. The index stores the original commit bytes as UTF-8 strings including signatures, the file-to-payload mapping for each tree, SHA-256 per payload, and the selected public activity fields. It contains no local clone metadata. Historical relative links have their original meaning after restoration.

## Verify or restore

Run from the current repository root. The Python check reconstructs Git object headers, sorted tree entries, regular-file modes, parents, commit IDs, dates and both pinned tips. It also checks the full payload inventory and SHA-256. This verifies object identity against the pins. It does not authenticate the GPG signatures or poll GitHub. Network access is unnecessary.

```sh
python history/restore.py
python history/restore.py --tree main ../old-main
python history/restore.py --tree original-92 ../old-92
python history/restore.py --tree 16f81f71cb645ddf8f0312621b4333cbad3e340b ../first-92
python history/restore.py --tree d42d356db77725de6cf8ed4d5315c14a65b00c8f ../first-80
python history/restore.py --git ../public-history.git
git -C ../public-history.git fsck --full --strict
git -C ../public-history.git log --all --graph --format="%h %aI %cI %s"
```

Choose any unused destination. A tree export accepts either alias or any full commit ID from the index. The last restoration uses Git with SHA-1 repository support and creates a new bare repository with `main` and a local alias `original-92`. Both source branches were named `main`. The restored objects keep their recorded timestamps and signatures. The output omits remotes and credentials. A source ZIP with this directory intact is sufficient.

The snapshots retain old instructions, their original working directories, prior results, documentation in both languages, external attributions, and any historical links that have since stopped resolving. For the current interfaces and proof scope see the [reproduction guide](../REPRODUCE.md).
