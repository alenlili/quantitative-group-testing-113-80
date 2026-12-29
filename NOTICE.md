# Sources, attribution and license scope

[Research note](PAPER.md) · [Verification](REPRODUCE.md) · [Original public revisions](history/README.md)

## Adapted witness data

Fedor Karpelevitch, [Reproduction materials for certified exact bounds in two-defective quantitative group testing](https://doi.org/10.5281/zenodo.23006289), version 1.0.0, 29 September 2026. The archive's `LICENSE-MAP.json` assigns both source trees below to [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/legalcode). The [license text](certificates/CC-BY-4.0.txt) is copied from `LICENSES/CC-BY-4.0.license` in that archive. The data come without warranties. Attribution applies to the historical and current copies and to the portions derived from these trees.

| Source path inside `finite-evidence-1.0.0/` | SHA-256 of the source tree | Use here |
|---|---|---|
| `witnesses/sa192_k10_b.tree` | `86aa1d375643a8487db0796494297ac6dbdee55b7d274e104a2dcba10da2baea` | [112 × 80](certificates/80/tree.txt) |
| `finite/witnesses/sb-56-55-k8.tree` | `d186835cb088889f2f8219a5e96372885b19b07a7ad7565bc000ab88e435e558` | Pure replies of [98 × 92](certificates/92/tree.txt) |

For 112 × 80 the adaptation takes node 3 and its descendants, assigns labels to the two shores, embeds the remaining components in the listed slots, gives isolated edges unused answer words and writes two hexadecimal masks per history. [sa192.py](src/sa192.py) follows the public [label assignment](history/snapshot/neighbor.py).

For 98 × 92 the first query takes 56 and 55 items. The two pure subtrees are separately labelled copies of the 56 × 55 construction. The reply-zero copy is restricted to 42 × 37. Terminal star forests are expanded into explicit tests and histories with no real edge are omitted. The mixed subtree was searched separately in the 92-item project. The supplied masks are exactly the bytes previously published as [neighbor112.txt](history/snapshot/neighbor112.txt) and [strategy.txt](history/snapshot/case-99-92/strategy.txt).

The optional [source check](src/origin.py) reconstructs the complete 112 × 80 table and both pure subtrees of 98 × 92 from the original deposit. The independent replay of all labelled pairs covers every branch including the separately constructed mixed branch.

## Literature and project materials

The graph model and prior boundaries are discussed in [Certified exact bounds for adaptive quantitative group testing with two defectives](https://arxiv.org/abs/2609.38489). The later [fixed-shore evidence](https://doi.org/10.5281/zenodo.23996093), dated 6 November 2026, supplies the comparison with `data/pareto_sb.csv`. Neither ZIP is redistributed here.

The integer directions, 11 × 11 block, routing hints and implementations derive from the [two public projects](history/README.md). Their original attribution and prior-work notes remain in [the 80 documentation](history/snapshot/FORMAL.md) and [the 92 documentation](history/variants/original-92/FORMAL.md). Both pinned Git trees were checked for license files. Neither contained a repository-wide license grant. No new blanket license is asserted here. The CC BY 4.0 notice above concerns the specified witness materials.
