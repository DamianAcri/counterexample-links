"""Small exact checks for manually transcribed graph examples. Python 3.10+."""
from collections import deque
from fractions import Fraction
from itertools import combinations


def graph(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        if not (0 <= a < n and 0 <= b < n and a != b) or b in adj[a]:
            raise ValueError(f"Bad or repeated edge {a}, {b}")
        adj[a].add(b)
        adj[b].add(a)
    return adj


def edges(g):
    return [(u, v) for u, row in enumerate(g) for v in sorted(row) if u < v]


def connected(g, allowed=None):
    if allowed is None:
        allowed = set(range(len(g)))
    if not allowed:
        return False
    todo = [min(allowed)]
    seen = set(todo)
    while todo:
        new = (g[todo.pop()] & allowed) - seen
        todo.extend(new)
        seen.update(new)
    return seen == allowed


def path(n):
    return graph(n, [(u, u + 1) for u in range(n - 1)])


def spider(*lengths):
    links, v = [], 1
    for length in lengths:
        if length < 1:
            raise ValueError("An arm must contain an edge")
        u = 0
        for _ in range(length):
            links.append((u, v))
            u, v = v, v + 1
    return graph(v, links)


def distances(g):
    if not connected(g):
        raise ValueError("Finite distances require a connected graph here")
    result = []
    for u in range(len(g)):
        d = {u: 0}
        queue = deque([u])
        while queue:
            v = queue.popleft()
            for w in g[v]:
                if w not in d:
                    queue.append(w)
                    d[w] = d[v] + 1
        result.append(d)
    return result


def equidistance(g):
    """Count all sets S by size. Every pair outside S needs an equidistant w in S."""
    d = distances(g)
    n = len(g)
    valid = [0] * (n + 1)
    first = None
    for size in range(n + 1):
        for S in combinations(range(n), size):
            outside = set(range(n)).difference(S)
            if all(any(d[u][w] == d[v][w] for w in S)
                   for u, v in combinations(outside, 2)):
                valid[size] += 1
                if first is None:
                    first = S
    return dict(minimum=len(first), example=list(first), counts=valid,
                diameter=max(max(row.values()) for row in d))


def ir_graph(g):
    """Build the graph of maximum irredundant sets under adjacent vertex swaps."""
    n = len(g)
    closed = [row | {i} for i, row in enumerate(g)]
    best, count = [], 0
    for size in range(1, n + 1):
        level = []
        for D in combinations(range(n), size):
            count += 1
            S = set(D)
            if all(any(closed[w] & S == {v} for w in closed[v]) for v in S):
                level.append(S)
        if level:
            best = level
    links = []
    for i, j in combinations(range(len(best)), 2):
        change = best[i] ^ best[j]
        if len(change) == 2:
            a, b = change
            if a in g[b]:
                links.append((i, j))
    result = graph(len(best), links)
    deg = sorted(map(len, result))
    m = len(result)
    return result, dict(maximum=len(best[0]), sets=[sorted(s) for s in best],
                        nonempty_subsets=count, edges=links,
                        is_path=m >= 2 and deg == [1, 1] + [2] * (m-2) and connected(result),
                        is_cycle=m >= 3 and deg == [2] * m and connected(result))


def middle(g):
    n = len(g)
    links = edges(g)
    incidence = [(u, i) for i, pair in enumerate(links, n) for u in pair]
    meets = [(n+i, n+j) for i, j in combinations(range(len(links)), 2)
             if set(links[i]) & set(links[j])]
    return graph(n+len(links), incidence+meets)


def outer(g):
    """Return a smallest dominating S with nonempty connected complement."""
    V = set(range(len(g)))
    for k in range(len(g)):
        for t in combinations(range(len(g)), k):
            S = set(t)
            if all(g[u] & S for u in V-S) and connected(g, V-S):
                return dict(minimum=k, example=list(t))
    raise ValueError("No such set")


def rayleigh(g, x):
    if not connected(g) or len(g) != len(x) or not any(x):
        raise ValueError("Require a connected graph and nonzero vector of matching order")
    average = Fraction(sum(map(len, g)), len(g))
    variance = sum((len(row) - average)**2 for row in g) / len(g)
    R = Fraction(2*sum(x[i]*x[j] for i, j in edges(g)), sum(t*t for t in x))
    margin = (R-average)**2 - variance
    return dict(average=str(average), variance=str(variance), lower_bound=str(R),
                squared_margin=str(margin), refutes=R > average and margin > 0)


def secure(n, arcs):
    """Exhaustive search for OSODS and ISODS, following Manrique et al. 1.3–1.4."""
    if not 1 <= n <= 22:
        raise ValueError("Small finite graphs only")
    incoming, outgoing = [0]*n, [0]*n
    for a, b in arcs:
        if not (0 <= a < n and 0 <= b < n and a != b) or outgoing[a] & (1 << b):
            raise ValueError("Bad or repeated arc")
        outgoing[a] |= 1 << b
        incoming[b] |= 1 << a
    delta = min(v.bit_count() for v in incoming+outgoing)
    if delta < 1:
        raise ValueError("Minimum semidegree assumption fails")

    def from_zero(adj):
        seen = 1
        while True:
            prev = seen
            for i, row in enumerate(adj):
                if seen & (1 << i):
                    seen |= row
            if seen == prev:
                return seen.bit_count() == n

    full = (1 << n) - 1
    dom = bytearray(1 << n)
    for S in range(1 << n):
        outside = full ^ S
        while outside:
            bit = outside & -outside
            if not incoming[bit.bit_length()-1] & S:
                break
            outside ^= bit
        else:
            dom[S] = 1

    def protected(S, defenders):
        outside = full ^ S
        while outside:
            bit = outside & -outside
            opts = S & defenders[bit.bit_length()-1]
            while opts:
                u = opts & -opts
                if dom[(S ^ u) | bit]:
                    break
                opts ^= u
            else:
                return False
            outside ^= bit
        return True

    report = dict(n=n, arcs=len(arcs), minimum_semidegree=delta,
                  strong=from_zero(incoming) and from_zero(outgoing),
                  bound=(2*n+2)//3, subsets=1 << n)
    for key, defenders in [('oso', incoming), ('iso', outgoing)]:
        best = full
        for S, dominates in enumerate(dom):
            if dominates and S.bit_count() < best.bit_count() and protected(S, defenders):
                best = S
        report[key] = dict(minimum=best.bit_count(), example=[i for i in range(n) if best & (1<<i)])
    return report
