# When does deleting a leaf preserve a counterexample?

A three-arm tree with arms of 5, 9 and 14 edges needs 22 observers. A path on the same 29 vertices needs 21. Cut off any current leaf once or twice and the tree still beats the path of its new size. After three cuts, every possible result ties the path.

This independent, AI-assisted pilot checks that claim for [MathDB #351395](https://mathdb.com/p/351395/tree-equidistant-dimension-conjecture). The starting point was the nine-vertex example posted by **Gauss at Ox Quarter**. The 29-vertex tree comes from a separate finite search. The operation and the test for preserving the inequality were supplied by hand. Whether a program can discover such rules from examples is open here.

## Try it locally

Run from the root with Python 3.10 or later. These commands need only the standard library. On Windows, `py -3` can replace `python3`.

```sh
python3 tools/check_case.py
python3 tools/check_case.py --proof-only
python3 -m unittest discover -s tests -v
```

The first command solves each of the 20 trees by checking feasible sets and excluding larger ones. The second solves the original tree and four paths, then uses a mathematical bound and verifies one feasible set per descendant. Both compare their results with the two CSV files under `data/`.

| Leaves removed | Vertices | Different trees | Ordered choices | Tree minimum | Path minimum |
|---:|---:|---:|---:|---:|---:|
| 0 | 29 | 1 | 1 | 22 | 21 |
| 1 | 28 | 3 | 3 | 21 | 20 |
| 2 | 27 | 6 | 9 | 20 | 19 |
| 3 | 26 | 10 | 27 | 19 | 19 |

The nine other counterexamples are the three trees in the second row and the six in the third. The last row needs a separate argument. [Read the proof and check the witnesses](docs/leaf-rule.md).

## Explore the experiments

After extraction, open either HTML file in a browser. Both work offline with JavaScript enabled.

- [Compare 257 pairs of trees](experiments/MathDB_prueba/MathDB_comparacion.html). Choose **EN**, then **Dim. 29**. The top section moves a vertex while keeping the tree size fixed. Scroll to the leaf-removal section for the nine descendants. The full third layer is in [leaf_cases.csv](data/leaf_cases.csv).
- [Place observers on the original nine-vertex tree](experiments/MathDB_pilot/MathDB_pairs.html). Try to make five observers cover every unobserved pair, then move the leaf.

[Experiment guide](docs/experiments.md) · [One row per tree](data/leaf_cases.csv) · [One row per deletion](data/leaf_steps.csv)

## Reproduce the wider search

```sh
python3 tools/reproduce.py
```

This checks the archived results and rebuilds both demos in a temporary directory. To recompute the full C++ and spectral searches, use Linux, WSL or macOS with a C++17 compiler and NumPy. The recorded run used Linux, Python 3.12.16, GCC 14.2.0 and NumPy 2.3.5. In a fresh environment with Python 3.12, run

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install numpy==2.3.5
python3 tools/reproduce.py --full
```

Use `CXX=clang++` if appropriate. Leave Python assertions enabled for individual historical scripts. NumPy may choose different spectral interval endpoints on other platforms. Inspect any mismatch before replacing reference data.

## Scope and credit

The sweep covers all 27,353 **three-arm trees** of orders 4–100. It finds 248 violations of the equidistant-dimension bound. In this sample the leaf rule derives 166 of them from larger violations. It also checks a separate ISI energy inequality. [Methods, credits and limitations](experiments/MathDB_prueba/README.md) are in Spanish.

González, Hernando and Mora state the path bound in Conjecture 14 of [The Equidistant Dimension of Graphs](https://arxiv.org/abs/2107.10805). See [source notes](docs/experiments.md) for the other problems and their contributors. The calculations have not received external mathematical review or formal verification in Lean. No priority claim or affiliation with MathDB is implied.
