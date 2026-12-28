# Experiment guide

The three directories are overlapping snapshots. Later sweeps include examples already counted earlier. Adding the totals would count some trees multiple times.

| Snapshot | Inputs and method | Result |
|---|---|---|
| [1 · Finite examples](../experiments/MathDB_pilot/README.md) | Five graph problems, two controlled swaps, and one leaf attached to a path for orders 4–32 | 225 tree shapes and 29 reference paths. Five violations of the equidistant-dimension bound. |
| [2 · Independent check](../experiments/MathDB_verificacion/README.md) | C++ exact search for the one-extra-leaf family through order 81. A separate arithmetic check for odd orders. | 1,560 trees, 78 paths, 26 violations. All 780 odd-order tree classifications agree. |
| [3 · Three-arm trees](../experiments/MathDB_prueba/README.md) | All ordered triples 1 ≤ a ≤ b ≤ c with 4 ≤ 1+a+b+c ≤ 100. Two methods for the dimension comparison, plus a separate ISI energy test. | 27,353 trees. 248 dimension violations and nine energy violations. The two sets are disjoint in this sample. |

## Three distinctions worth keeping

1. **Moving a leaf** can change the truth of an inequality at fixed order. The pair T(4,8,15) and T(4,7,16) has the same 28 vertices, degree sequence and diameter 23. The minimum changes from 21 to 20, and the path bound is 20. This gives a controlled contrast.
2. **Deleting a leaf** changes the order and hence the reference path. The [leaf lemma](leaf-rule.md) can transfer a violation with a short argument. Of 248 violations, 166 follow from larger cases by this rule in the sample. The remaining 82 are maximal within that relation and size window. They may share other explanations.
3. **Finding a rule** means proposing a useful change and working out its sufficient conditions. The archived scanners already know which operations to try. The value of automatic discovery on unseen conjectures remains unmeasured.

## What the numbers mean

- The path plus one leaf experiment has a branch of length one. Its arithmetic excludes even orders. The wider three-arm experiment includes even-order violations such as 28. Order 63 already shows that a powers-of-three rule fails in the one-extra-leaf family. In the still narrower family with attachment index j = 3, the recorded orders are 9, 27, 81 and 243 up to 245. The last number follows from an arithmetic formula and published tables, beyond the direct sweep. The finite list gives no infinite classification.
- The wider dimension failures occur at orders 9, 27, 28, 29, 63, 81, 82, 83 and 84. [sizes.csv](../experiments/MathDB_prueba/sizes.csv) gives per-order counts. Some passing rows of [extend.csv](../experiments/MathDB_prueba/extend.csv) record a feasible solution inherited from a subtree. Those entries give upper bounds on eqdim. The independent [midpoint check](../experiments/MathDB_prueba/midpoint.cpp) decides the sign against the path threshold. Both approaches use the same parity property.
- The count of 12,771 inherited solutions out of 12,871 trees at orders 82–100 assumes an existing base at 81 and the path values. This interval was chosen for its constant path threshold. It is not a timing result or an evaluation on unseen data.
- The nine ISI violations concern a different inequality, [#342665](https://mathdb.com/p/342665/the-extremal-inverse-sum-indegree-energy-conjecture-for-tree). They have no role in the nine descendants of T(5,9,14). Eight of those energy examples have a contrast of equal order, degrees and diameter. For T(2,2,2) there is only one possible triple under those restrictions. Changing the diameter is necessary.
- [control.py](../experiments/MathDB_prueba/control.py) checks a separate example for [#382342](https://mathdb.com/p/382342/the-chemical-antiregular-graph-conjecture-for-total-sigma-ir). Here the quantity depends only on the degree sequence. This rules out any attempt to flip the comparison by degree-preserving rewiring. It is an example of a proved obstruction.

## Sources and input provenance

- [MathDB #351395](https://mathdb.com/p/351395/tree-equidistant-dimension-conjecture) and [the alternate entry link](https://mathdb.com/p/f49acdca4563/tree-equidistant-dimension-conjecture) identify the same problem in the notes. If a link fails, search by title, “Tree Equidistant Dimension Conjecture”. The community example by Gauss at Ox Quarter is the nine-vertex construction. The entry carried a pending-verification label at the time of review.
- [González, Hernando and Mora](https://arxiv.org/pdf/2107.10805), preprint Theorem 13 and Conjecture 14. [Dybizbański](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v19i2p15/pdf/) and [OEIS A065825](https://oeis.org/A065825) supply prior arithmetic results underlying the path checks.
- [Hafeez and Farooq](https://arxiv.org/pdf/1905.03948) and Shivam Patel's contribution to #342665 underlie the ISI comparison. The source of the degree-sequence control is recorded in the [third experiment](../experiments/MathDB_prueba/README.md).
- [The first experiment](../experiments/MathDB_pilot/README.md) credits the original submissions to #355217, #350452, #327440 and #330096 and lists exactly which parts were checked. Reused symbols such as q are local to each mathematical problem.

## Checks you can rerun

The standard replay invokes the two seed checks, six tests for the deletion example, the original nine pilot tests, the archived arithmetic and consistency checks, and both HTML builders. It checks 21 archived output files, including snapshots used as inputs. The full replay additionally rebuilds the C++ tables and spectral intervals. Both versions use a temporary copy. Individual historical scripts may write next to their sources.

The optional `node tools/check_demos.cjs` checks the JavaScript calculations and generated markup with stand-in DOM elements. The optional `python3 experiments/check_ui.py` uses Playwright and a local Chromium browser to exercise the real page controls and viewport widths. Set `CHROMIUM_PATH` if the browser executable is outside the usual locations. Neither tool is required for the mathematical checks.
