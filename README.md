# Counterexample Links

Can one counterexample explain why several others work?

The idea for this independent project came from a nine-vertex tree posted by **Gauss at Ox Quarter** on [MathDB #351395](https://mathdb.com/p/351395/tree-equidistant-dimension-conjecture). That example prompted a search for larger trees. One of them leads to **nine other counterexamples** by a short argument.

## When does deleting a leaf preserve a counterexample?

A tree with three arms of 5, 9 and 14 edges needs **22 observers**. A path on the same 29 vertices needs **21**. Remove any leaf once or twice and the tree still needs more observers than the shorter path. After three cuts, every possible result ties the path.

**Open question.** Could a program discover a useful transformation and justify when it works, given only a counterexample and the statement? Here we supplied both the operation and its sufficient condition by hand. [What would count as discovery?](docs/research.md)

## Try it locally

Open [docs/leaf.html](docs/leaf.html) locally in a browser. On GitHub, use **Download raw file** on that page first. The file works offline. Try cutting A then B, undoing both, and cutting B then A. Both orders lead to the same tree. Cut C to see why it ties. Select any pair to inspect its observer.

To check the mathematics from scratch, run `python3 tools/two_patterns.py`. This [small verifier](tools/two_patterns.py) needs no data files. For all checks below, run from the root with Python 3.10 or later. On Windows, `py -3` can replace `python3`.

## Why the first two cuts work

Every pair of unobserved vertices needs an observer at equal distance from both. Let **q** be the greatest number of vertices we can leave unobserved. The minimum number of observers is **n − q**.

Restoring a deleted leaf as an observer preserves the distances between all old vertices. Any feasible unobserved set in the smaller tree therefore works in the larger tree. So **deleting a leaf cannot increase q**. Our tree starts at q = 7 and the path allows 8 until we reach 26 vertices.

| Cuts | Vertices | Distinct trees | Ordered choices | Tree minimum | Path minimum |
|---:|---:|---:|---:|---:|---:|
| 0 | 29 | 1 | 1 | 22 | 21 |
| 1 | 28 | 3 | 3 | 21 | 20 |
| 2 | 27 | 6 | 9 | 20 | 19 |
| 3 | 26 | 10 | 27 | 19 | 19 |

At 26 vertices the path also allows seven. The upper bound alone leaves the result undecided. **Two fixed sets of seven positions suffice to certify all ten ties.** No single set survives every cut order while remaining feasible. [See the proof and both sets](docs/leaf-rule.md#two-fixed-sets-suffice-for-all-ten-ties).

## Verify the tables

```sh
python3 tools/check_case.py
python3 tools/check_case.py --proof-only
python3 tools/build_explorer.py --check
python3 -m unittest discover -s tests -v
```

The first command solves all 20 trees by checking feasible sets and excluding larger ones. The second solves the original tree and four paths, then checks one archived witness per descendant. Both compare the results with the two CSV files under `data/`. The third checks the generated HTML. These commands need only the Python standard library.

## Explore the experiments

The wider sweep covers all **27,353 three-arm trees** of orders 4–100. It finds 248 violations of the equidistant-dimension bound. The leaf rule derives 166 of those from larger violations. Ending the same sweep at 81 gives just 11 of 160. [Why the window matters](docs/experiments.md#how-much-does-the-search-window-matter).

The two earlier demos also work offline with JavaScript enabled.

- [Compare 257 pairs of trees](experiments/MathDB_prueba/MathDB_comparacion.html). Choose **EN**, then **Dim. 29**. The top section moves a vertex while keeping the tree size fixed. Scroll to the leaf-removal section for the nine descendants. The full third layer is in [leaf_cases.csv](data/leaf_cases.csv).
- [Place observers on the original nine-vertex tree](experiments/MathDB_pilot/MathDB_pairs.html). Try to make five observers cover every unobserved pair, then move the leaf.

[Experiment guide](docs/experiments.md) · [One row per tree](data/leaf_cases.csv) · [One row per deletion](data/leaf_steps.csv)

## Reproduce the wider search

```sh
python3 tools/reproduce.py
```

This checks the explorer, verifies the archived results and rebuilds the two historical demos in a temporary directory. To recompute the full C++ and spectral searches, use Linux, WSL or macOS with a C++17 compiler and NumPy. The full replay matched all 21 archived outputs on Ubuntu with Python 3.12.3, GCC 13.3.0 and NumPy 2.3.5. In a fresh environment with Python 3.12, run

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install numpy==2.3.5
python3 tools/reproduce.py --full
```

Use `CXX=clang++` if appropriate. Leave Python assertions enabled for individual historical scripts. NumPy may choose different spectral interval endpoints on other platforms. Inspect any mismatch before replacing reference data.

## Scope and credit

This is an independent, AI-assisted pilot with no affiliation with MathDB. AI assisted with the search, code, mathematical arguments and presentation. The [wider methods and limitations](experiments/MathDB_prueba/README.md) are in Spanish and include a separate ISI energy inequality.

González, Hernando and Mora state the path bound in Conjecture 14 of [The Equidistant Dimension of Graphs](https://arxiv.org/abs/2107.10805). See [source notes](docs/experiments.md) for the other problems and their contributors. The calculations have not received external mathematical review or formal verification in Lean. No priority claim is implied.
