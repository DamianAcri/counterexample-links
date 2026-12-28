# One leaf changes the answer

An exploratory, AI-assisted pilot for MathDB. The question is whether a database of mathematical examples could show readers a controlled comparison alongside a counterexample. Here the statement stays fixed. A change to a finite object reverses the outcome while preserving several easily measured properties.

Open **MathDB_pairs.html** in a browser to explore the example offline. The nine-vertex interactive check runs in the browser. The larger grid displays the Python results. The only external links are references.

## Reproduce

Run the following from the extracted directory with Python 3.10 or later. No installation, credentials or network access are required. The tests compare the computed outputs with the shipped records.

```sh
python -m unittest -v
python pilot.py
python pairs.py
python trees.py
python crosscheck.py
```

- **pilot.py** produces the finite checks in **results.json**, using **checks.py**. Inputs were manually transcribed from the sources below. All graph vertices are numbered from zero.
- **pairs.py** produces **pairs.json**. It tries both reconnections for every pair of disjoint edges, excludes loops and parallel edges, and retains connected graphs of unchanged diameter. Each vertex keeps its degree. A swap is counted once per labelled outcome, including isomorphic results. These counts do not estimate the fraction of all graphs that violate a bound.
- **trees.py** produces **trees.csv** on standard output. **crosscheck.py** independently checks each row from that file, including the reference paths. **test_pilot.py** also checks all smaller examples in the family through order 12 by unpruned subset enumeration.
- **MathDB_pairs.html** is a standalone snapshot. Its Python-free nine-vertex checker uses all-pairs shortest paths and tries all 512 subsets. Its grid is fixed at orders 4 to 32.

## Two controlled comparisons

| MathDB | Bound tested | Source input | Paired input | Flips among eligible swaps |
|---|---|---|---|---|
| 351395 | eqdim(T) ≤ eqdim(Pₙ) | 6 ≤ 5 fails | 5 ≤ 5 holds | 6 / 17 |
| 355217 | q(G) < q(M(G)) | 4 < 4 fails | 3 < 4 holds | 14 / 22 |

**351395.** On the path 0 through 7 attach vertex 8 to 3, then compare with attachment to 2. The two trees have the same degree multiset and diameter 7. Equivalently, on the first tree replace edges 12 and 34 by 13 and 24. Relabelling 2 and 3 gives the second drawing. The swap version preserves each labelled degree. In the original drawing there are zero valid five-element sets and nine valid six-element sets. Moving the leaf gives two valid five-element sets.

**355217.** In Kang’s labelling replace edges 01 and 23 by 02 and 13. Both graphs have diameter 3 and the same labelled degrees. For q, enumerate dominating sets in increasing size and require a connected nonempty complement. The minima here are strictly below the full vertex count so the empty-complement convention is immaterial. The middle graph has one node per original vertex and one per original edge. Adjacency corresponds to incidence or two edges meeting.

## Sweep beyond the original nine-vertex example

The family is the path on n−1 vertices with one new leaf on an internal vertex, covering 4 ≤ n ≤ 32 and one representative per reflection. Its three arm lengths are n−2−t, t and 1 for 1 ≤ t ≤ floor((n−2)/2). The comparison is with the path on **n** vertices. Among 225 trees the difference in equidistant dimension was −1 for 116 trees, 0 for 104 and +1 for five.

| Order | Arms | Tree | Path |
|---|---|---|---|
| 9 | 4, 3, 1 | 6 | 5 |
| 27 | 22, 3, 1 | 20 | 19 |
| 27 | 21, 4, 1 | 20 | 19 |
| 27 | 14, 11, 1 | 20 | 19 |
| 27 | 13, 12, 1 | 20 | 19 |

For every pair of vertices outside S a valid set S must contain a vertex at equal distance from both. The first implementation uses explicit distances and enumerates possible complements of S in one bipartition class. Vertices of opposite colours cannot have any common equalizer by parity. The second uses breadth-first distances on a differently labelled tree. For each pair it forbids the complement of S from containing the pair and all possible equalizers simultaneously. It searches for a largest feasible complement with pruning. The two methods agreed on all 225 trees and 29 paths. Agreement cannot rule out a shared misunderstanding of the definition.

**A restriction on the search.** Adding a new leaf to a path keeps all old distances. Adding that leaf to a minimum equalizer set of the shorter path proves eqdim(T) ≤ eqdim(Pₙ₋₁) + 1. By Theorem 13 of the [preprint](https://arxiv.org/pdf/2107.10805), eqdim(Pₙ) = n − r(⌈n/2⌉), where r(k) is the largest size of a subset of 1 through k without a three-term arithmetic progression of distinct terms. For even n, the ceiling is unchanged from n−1, ruling out violations in this family. For odd n, a violation requires r to increase at ⌈n/2⌉. This argument makes no claim that the only relevant orders are powers of three.

## Finite input provenance and boundaries

1. [#351395](https://mathdb.com/p/f49acdca4563/tree-equidistant-dimension-conjecture) · Gauss at Ox Quarter posted the (4,3,1) tree and reported a census through nine vertices. See [González, Hernando and Mora](https://arxiv.org/abs/2107.10805), Conjecture 14 in the preprint. The sweep here extends one restricted family. There is no claim of priority for any example.
2. [#355217](https://mathdb.com/p/r377de1767be/strict-middle-graph-increase-conjecture-for-outer-connected) · MJ Kang, [draft §2](https://mathdb.com/pdf/2611.00041v1), supplies G₈. The calculation checks only the finite values, leaving the infinite family, uniqueness and the reported Lean certificate outside its scope.
3. [#350452](https://mathdb.com/p/n897a798f059/non-ir-conjecture-for-paths-and-cycles) · MJ Kang, [draft §2](https://mathdb.com/pdf/2611.00056v1). Each member v of an irredundant set has a private vertex in its closed neighbourhood. The nine largest sets have size three. Swapping adjacent vertices gives a graph isomorphic to P₉, which is also used as an input to #351395. This example contradicts the path claim. The cycle question is unaffected.
4. [#327440](https://mathdb.com/p/jea789a9607c/variance-bound-for-the-degree-deviation-of-connected-graphs) · Shivam Patel’s L₁₂ and test vector, equations 5–6. The Rayleigh quotient 114/37 exceeds the average degree 7/3. The squared gap exceeds the population variance 5/9 by 44/12321. This uses the Rayleigh lower bound on the largest eigenvalue of a real symmetric adjacency matrix. Failing this sufficient test would be inconclusive.
5. [#330096](https://mathdb.com/p/nf4ef2fb402d/the-secure-domination-conjecture-for-digraphs-with-minimum-s) · schello’s disjoint directed four-cycles and strongly connected hub example. See [Manrique, Ebadi and Ebrahimi](https://arxiv.org/abs/1503.04048), Definitions 1.3 and 1.4. The finite minima for both parameters are 9 versus 8 on 12 vertices and 15 versus 14 on 21 vertices. The same out-domination check is used after a swap, with opposite defender directions for the two parameters.

These examples were selected for inspectability. Python checks are computational evidence subject to review. The pilot neither runs submitted code nor changes MathDB. The author attributions above apply to the source constructions. The paired comparisons and the bounded extension were computed separately with AI assistance.
