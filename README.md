# Counterexample Links

Can you turn one counterexample into several others by removing a single
vertex at a time?

[Try the three interactive demos](https://damianacri.github.io/counterexample-links/) · [Read the proof](docs/leaf-rule.md)

I started with a nine-vertex tree that **Gauss at Ox Quarter** posted on
[MathDB](https://mathdb.com/p/351395/tree-equidistant-dimension-conjecture).
I used C++ to search for larger examples and Python to check the results.
One tree with 29 vertices led to **nine other counterexamples**.

## What makes a tree a counterexample?

Pick some vertices to act as observers. For every pair of vertices you
didn't pick, at least one observer has to be the same distance from both.
The smallest number of observers that works is the *equidistant dimension*.

[Conjecture 14](https://arxiv.org/abs/2107.10805) says a tree should never
need more observers than a straight path with the same number of vertices.
The original tree needs six. A path of nine vertices needs five.

## When does deleting a leaf preserve a counterexample?

The 29-vertex tree has three arms of 5, 9 and 14 edges. It needs **22 observers**
and the path needs **21**. Remove the tip of any arm, then do it again.
The tree still needs one more observer than the shorter path. After the third
cut, every possible tree ties the path.

The search code already knows to try removing a leaf. It also knows the
condition that makes the argument work.
[Could a program find a rule like this on its own?](docs/research.md)
That question is still open in this project.

## Try it

[Open the 29-vertex tree](https://damianacri.github.io/counterexample-links/docs/leaf.html). Cut A then B,
undo both cuts and try B then A. Both orders lead to the same tree. Cut C to
see why it ties. Select any pair to find an observer at equal distance from both.

All three demos also work offline. [Download the project](https://github.com/DamianAcri/counterexample-links/archive/refs/heads/main.zip),
unzip it and open [docs/leaf.html](docs/leaf.html) in a browser.

To check the mathematics from scratch, run `python3 tools/two_patterns.py`. This [small verifier](tools/two_patterns.py) needs no data files. For all checks below, run from the root with Python 3.10 or later. On Windows, `py -3` can replace `python3`.

## Why the first two cuts work

Let **q** be the greatest number of vertices we can leave unobserved. The minimum number of observers is **n − q**.

Restoring a deleted leaf as an observer preserves the distances between all old vertices. Any feasible unobserved set in the smaller tree therefore works in the larger tree. So **deleting a leaf cannot increase q**. The original tree allows seven unobserved vertices. A path allows eight at 29, 28 and 27 vertices.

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

The first command finds the minimum for all 20 trees. The second does the full search only for the original tree and four paths. For each smaller tree it checks one saved placement of observers and uses the argument above to show that fewer won't work. Both compare their results with the CSV files in `data/`. The third checks the generated HTML. All four commands use only the Python standard library.

## Explore the experiments

I checked all **27,353 three-arm trees** with 4 to 100 vertices. Of the 248 counterexamples, 166 follow from larger ones by deleting a leaf. Stopping the search at 81 vertices changes the result to just 11 out of 160. [Why the window matters](docs/experiments.md#how-much-does-the-search-window-matter).

You can also explore the earlier experiments in your browser.

- [Compare 257 pairs of trees](https://damianacri.github.io/counterexample-links/experiments/MathDB_prueba/MathDB_comparacion.html). Choose **EN**, then **Dim. 29**. The top section moves a vertex while keeping the tree size fixed. Scroll to the leaf-removal section for the nine descendants. The full third layer is in [leaf_cases.csv](data/leaf_cases.csv).
- [Place observers on the original nine-vertex tree](https://damianacri.github.io/counterexample-links/experiments/MathDB_pilot/MathDB_pairs.html). Try to make five observers cover every unobserved pair, then move the leaf.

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
