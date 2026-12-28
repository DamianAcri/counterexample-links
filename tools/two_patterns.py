"""Verify the finite leaf example from scratch, without CSVs or a graph library.

A vertex is (arm, depth). The centre is ('O', 0). Arm names survive cuts.
"""
from itertools import combinations, product

SEED = (5, 9, 14)
O = ("O", 0)
PATTERNS = {
    (2, 8, 10): (O, ("A", 2), ("B", 2), ("B", 8), ("C", 2), ("C", 8), ("C", 10)),
    (4, 6, 10): (O, ("A", 4), ("B", 4), ("B", 6), ("C", 4), ("C", 6), ("C", 10)),
}


def vertices(shape):
    return [O] + [(arm, d) for arm, length in zip("ABC", shape)
                  for d in range(1, length + 1)]


def distance(x, y):
    return abs(x[1] - y[1]) if x[0] == y[0] else x[1] + y[1]


def feasible(tree, u):
    observed = tree.difference(u)
    return len(observed) == len(tree) - len(u) and all(
        any(distance(x, z) == distance(y, z) for z in observed)
        for x, y in combinations(u, 2)
    )


def exclude(shape, size):
    """Opposite colours cannot have a common equalizer. Check both colours."""
    tree = set(vertices(shape))
    for parity in (0, 1):
        part = [v for v in tree if v[1] % 2 == parity]
        for u in combinations(part, size):
            if feasible(tree, u):
                raise ValueError(f"Unexpected feasible set in {shape}: {u}")


def verify():
    # These three exclusions suffice by monotonicity under adding a leaf.
    exclude(SEED, 8)
    exclude((28,), 9)  # P29
    exclude((25,), 8)  # P26
    for n, positions in [(27, [0, 2, 6, 8, 18, 20, 24, 26]),
                         (26, [0, 2, 6, 8, 18, 20, 24])]:
        path = vertices((n - 1,))
        if not feasible(set(path), [path[i] for i in positions]):
            raise ValueError(f"Bad path witness for n={n}")

    for core, u in PATTERNS.items():
        if len(u) != 7 or not feasible(set(vertices(core)), u):
            raise ValueError(f"Bad pattern for {core}")
    leaves = {tuple(length - cuts.count(i) for i, length in enumerate(SEED))
              for cuts in product(range(3), repeat=3)}
    for shape in leaves:
        core = (2, 8, 10) if shape[1] >= 8 else (4, 6, 10)
        if not set(vertices(core)) <= set(vertices(shape)):
            raise ValueError(f"Missing core in {shape}")
    # A universal fixed U must survive every sequence and work on the seed.
    # Check every seven-subset of the intersection, even mixed colours.
    common = set.intersection(*(set(vertices(shape)) for shape in leaves))
    seed = set(vertices(SEED))
    for u in combinations(common, 7):
        if feasible(seed, u):
            raise ValueError(f"Candidate for a universal pattern: {u}")
    return len(leaves), len(common)


if __name__ == "__main__":
    ties, shared = verify()
    print("q(tree) = 7 throughout. Path q = 8 at 27-29 and 7 at 26.")
    print(f"Two fixed sets cover all {ties} ties. No seven of the {shared} shared vertices work on the seed.")
