"""A second, independent computation for paths with one extra leaf."""
from itertools import combinations


def minimum(n, attachment):
    """Vertices 0..n-2 form a path. Vertex n-1 attaches to 'attachment'.

    Enumerate the complement T of a distance-equalizer set in decreasing
    order of size. In a tree distances from opposite colours to any vertex
    have opposite parities. Thus all of T has to lie in one colour class.
    Unlike checks.py this uses a direct distance formula, no BFS.
    """
    if n < 3 or not 0 <= attachment <= n-2:
        raise ValueError("Invalid tree")
    last = n-1
    def dist(a, b):
        if a == b:
            return 0
        if last in (a, b):
            return 1 + abs(min(a, b) - attachment)
        return abs(a-b)

    groups = [[i for i in range(n) if dist(0, i)%2 == p] for p in (0,1)]
    equal = {(a,b): sum(1 << w for w in range(n) if dist(a,w) == dist(b,w))
             for group in groups for a,b in combinations(group, 2)}
    for k in range(max(map(len, groups)), 0, -1):
        for group in groups:
            for T in combinations(group, k):
                S = ((1<<n) - 1) ^ sum(1<<t for t in T)
                if all(equal[pair] & S for pair in combinations(T, 2)):
                    return n-k
    raise RuntimeError("Single vertices should be valid complements")


def sweep(limit=32):
    rows = []
    for n in range(4, limit+1):
        # Reflect the path to eliminate symmetric attachment positions.
        baseline = minimum(n, 0)
        for t in range(1,(n-2)//2+1):
            value = minimum(n,t)
            rows.append(dict(n=n, long_arm=n-2-t, short_arm=t, leaf_arm=1,
                             path_minimum=baseline, tree_minimum=value,
                             difference=value-baseline))
    return rows

if __name__ == "__main__":
    import csv
    import sys
    data = sweep()
    writer = csv.DictWriter(sys.stdout, fieldnames=data[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
