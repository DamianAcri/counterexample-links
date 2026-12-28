"""Reproduce the exact T(5,9,14) statement. Only the standard library is needed.

This is a fixed example. Both the edit and the test for passing it are supplied.
Run --proof-only to avoid an optimality search on any descendant.
"""
from __future__ import annotations

import argparse
import csv
import io
from collections import Counter, deque
from functools import lru_cache
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = (5, 9, 14)
Shape = tuple[int, ...]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def children(shape: Shape):
    """Keep arm choices distinct for counting ordered sequences."""
    for i, size in enumerate(shape):
        if size <= 1:
            raise ValueError("This example stops before any arm disappears.")
        shorter = list(shape)
        shorter[i] -= 1
        yield tuple(sorted(shorter))


def levels():
    layers = [Counter({SEED: 1})]
    for _ in range(3):
        layer = Counter()
        for parent, paths in layers[-1].items():
            for child in children(parent):
                layer[child] += paths
        layers.append(layer)
    return layers


@lru_cache(maxsize=None)
def constraints(shape: Shape):
    """Build the tree, compute BFS distances and all possible witnesses."""
    n = 1 + sum(shape)
    graph = [[] for _ in range(n)]
    last = 0
    for length in shape:
        previous = 0
        for _ in range(length):
            last += 1
            graph[previous].append(last)
            graph[last].append(previous)
            previous = last
    dist = []
    for source in range(n):
        d = [-1] * n
        d[source] = 0
        todo = deque([source])
        while todo:
            v = todo.popleft()
            for u in graph[v]:
                if d[u] == -1:
                    d[u] = d[v] + 1
                    todo.append(u)
        dist.append(d)
    colors = [[x for x in range(n) if dist[0][x] % 2 == i] for i in range(2)]
    witnesses = {(x, y): sum(1 << z for z in range(n) if dist[x][z] == dist[y][z])
                 for x, y in combinations(range(n), 2)}
    for (x, y), mask in witnesses.items():
        if (dist[0][x] - dist[0][y]) % 2:
            require(mask == 0, "unexpected witness for vertices of opposite colours")
    return colors, witnesses


def valid(shape: Shape, u: tuple[int, ...]) -> bool:
    """U is the set of vertices without observers."""
    if len(set(u)) != len(u) or any(v < 0 or v > sum(shape) for v in u):
        return False
    observed = ~sum(1 << v for v in u)
    masks = constraints(shape)[1]
    return all(masks[pair] & observed for pair in combinations(sorted(u), 2))


def count(shape, k):
    return sum(valid(shape, u) for part in constraints(shape)[0]
               for u in combinations(part, k))


def exact(shape, q):
    """Check lower and upper bounds. Admissibility is downward closed."""
    successes = count(shape, q)
    require(successes > 0 and count(shape, q + 1) == 0, f"incorrect q for {shape}")
    return successes


def as_csv(rows):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerows(rows)
    return buffer.getvalue()


def outputs(proof_only=False):
    layers = levels()
    require([len(g) for g in layers] == [1, 3, 6, 10], "shape counts")
    require([sum(g.values()) for g in layers] == [1, 3, 9, 27], "sequence counts")
    # Reference paths are solved independently of the stored results.
    ref = {29: 8, 28: 8, 27: 8, 26: 7}
    for n, q in ref.items():
        exact((n - 1,), q)
    seed_count = exact(SEED, 7)
    table = ROOT / "experiments" / "MathDB_prueba" / "spiders.csv"
    wanted = set().union(*layers)
    with table.open(encoding="utf-8", newline="") as stream:
        records = {}
        for row in csv.DictReader(stream):
            k = tuple(int(row[x]) for x in "abc")
            if k in wanted:
                require(k not in records, f"duplicate row for {k}")
                records[k] = row
    require(set(records) == wanted, "missing row in the historical sweep")
    nodes = [["removed", "a", "b", "c", "sequences", "n", "q_tree", "q_path",
              "eqdim_tree", "eqdim_path", "violates", "unobserved_U"]]
    edges = [["parent_a", "parent_b", "parent_c", "child_a", "child_b",
              "child_c", "path_q_unchanged", "outcome"]]
    print(f"Seed has {seed_count} admissible sets of size 7 and none of size 8.")
    for depth, layer in enumerate(layers):
        n = 29 - depth
        for shape, multiplicity in sorted(layer.items()):
            # q(child) <= q(parent) <= 7. A size-seven U proves equality.
            row = records[shape]
            u = tuple(map(int, row["U"].split()))
            require(1 + sum(shape) == n == int(row["n"]), f"order of {shape}")
            require(len(u) == 7 and valid(shape, u), f"witness for {shape}")
            if not proof_only and depth:
                exact(shape, 7)
            require((int(row["eqdim"]), int(row["path"]), int(row["gap"])) ==
                    (n - 7, n - ref[n], ref[n] - 7), f"historical values for {shape}")
            nodes.append([depth, *shape, multiplicity, n, 7, ref[n], n - 7,
                          n - ref[n], int(7 < ref[n]), " ".join(map(str, u))])
            if depth < 3:
                for sub in sorted(set(children(shape))):
                    stable = ref[n] == ref[n - 1]
                    edges.append([*shape, *sub, int(stable),
                                  "inherited_violation" if stable else "witnessed_tie"])
        op = ">" if 7 < ref[n] else "="
        print(f"Remove {depth}: n={n}, {len(layer)} shapes, {sum(layer.values())} sequences, "
              f"eqdim(tree) {n-7} {op} {n-ref[n]} eqdim(path)")
    return {"leaf_cases.csv": as_csv(nodes), "leaf_steps.csv": as_csv(edges)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof-only", action="store_true", help="use q monotonicity on all descendants")
    parser.add_argument("--write-to", type=Path, help="write new CSVs to an empty directory instead of comparing")
    args = parser.parse_args()
    tables = outputs(args.proof_only)
    if args.write_to:
        directory = args.write_to
        directory.mkdir(parents=True, exist_ok=True)
        require(not any(directory.iterdir()), "choose an empty directory")
        for name, result in tables.items():
            (directory / name).write_bytes(result.encode("utf-8"))
    else:
        for name, result in tables.items():
            require(result == (ROOT / "data" / name).read_text(encoding="utf-8"), f"mismatch in {name}")
        print("Verified both CSVs against the tree sweep and the definition.")


if __name__ == "__main__":
    main()
