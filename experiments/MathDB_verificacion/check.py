"""Audit the direct graph search and reconstruct the odd-order result separately.
Use Python >= 3.10, with assertions enabled. Only standard library modules are used.
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from functools import cache

HERE = Path(__file__).resolve().parent
# Jump indices up to 123 from Tables 1-3, Dybizbański (2012), EJC 19(2) P15.
JUMPS = (1, 2, 4, 5, 9, 11, 13, 14, 20, 24, 26, 30, 32, 36, 40, 41, 51, 54,
         58, 63, 71, 74, 82, 84, 92, 95, 100, 104, 111, 114, 121, 122)


def published_r(m):
    assert 0 <= m <= 123
    return sum(s <= m for s in JUMPS)


@cache
def maxima(m):
    """Enumerate all largest 3-AP-free sets on [1,m], without consulting JUMPS.

    Visit integers in increasing order. When y joins x<y, exclude 2*y-x
    from all later choices. Retain all ties and use only a cardinality bound.
    """
    best, solutions = 0, []
    def visit(a, remaining):
        nonlocal best, solutions
        if not remaining:
            if len(a) > best:
                best, solutions = len(a), []
            if len(a) == best:
                solutions.append(frozenset(a))
            return
        while len(a) + remaining.bit_count() >= best and remaining:
            bit = remaining & -remaining
            remaining ^= bit
            y = bit.bit_length() - 1
            rest = remaining
            for x in a:
                rest &= ~(1 << (2*y-x))
            visit(a+[y], rest)
    visit([], (1 << (m+1))-2)
    return solutions


def extensions(a, j):
    """n=2m+1. Can one add the branch point or the leaf as unobserved?

    The indices of a run from 1 to m on a single parity class of the spine.
    For the branch point c, its role as a midpoint is harmless (leaf observed).
    It cannot be an endpoint of an AP with the other two points in a.
    For the leaf, its effective index on the opposite class is split+1 when
    paired with a vertex on the left, and split when paired on the right.
    """
    c = j//2+1
    split = (j+1)//2
    branch = c not in a and all(2*x-c not in a for x in a)
    leaf = all(2*x-(split+1 if x <= split else split) not in a for x in a)
    return int(branch), int(leaf)


def valid(n, j, u):
    """Check all unobserved pairs using explicit tree distances, not BFS."""
    def dist(x, y):
        if j != -1 and n-1 in (x,y):
            return 0 if x == y else 1 + abs(min(x,y)-j)
        return abs(x-y)
    s = set(range(n)) - u
    return all(any(dist(x,w)==dist(y,w) for w in s) for x in u for y in u if x<y)


def audit():
    if not __debug__:
        raise RuntimeError("Run without -O so the checks are enabled.")
    with (HERE/'direct.csv').open() as f:
        rows = list(csv.DictReader(f))
    graph = {}
    for row in rows:
        n, j, d = (int(row[key]) for key in ('n','j','eqdim'))
        u = set(map(int, row['unobserved'].split()))
        assert u <= set(range(n)) and len(u)==n-d and valid(n,j,u), (n,j,u)
        assert (n,j) not in graph
        graph[n,j] = d
    expected = {(n,j) for n in range(4,82) for j in [-1, *range(1,(n-2)//2+1)]}
    assert set(graph) == expected
    for m in range(1,42):
        assert len(maxima(m)[0]) == published_r(m)
    delta, violations = Counter(), defaultdict(list)
    for (n,j), d in graph.items():
        path = graph[n,-1]
        assert path == n-published_r((n+1)//2)
        if j < 1:
            continue
        delta[d-path] += 1
        if d > path:
            violations[n].append(j)
    # j=3 is equivalent by reflection to j=1 for n=6 and j=2 for n=7.
    for n in range(6,82):
        assert graph[n,min(3,n-5)] == n-1-published_r((n-2)//2)
    print("78 paths and 1560 trees. Distribution of tree minus path:", sorted(delta.items()))
    print("Violations by n, listing attachment indices j:", dict(violations))
    assert delta == {-1:790,0:744,1:26}
    assert violations[63] == [27,28] and set(violations)=={9,27,63,81}

    count=0
    with (HERE/'odd_extensions.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['n','j','m','r_m','maximum_AP_free_sets','branch_extensions',
                      'leaf_extensions','predicted_tree_eqdim','direct_tree_eqdim'])
        for n in range(5,82,2):
            m=(n-1)//2
            sets=maxima(m)
            r=len(sets[0])
            for j in range(1,m):
                b,l = (sum(x) for x in zip(*(extensions(a,j) for a in sets)))
                # There is always a feasible U of size r, and at most one extra.
                prediction = n-r-int(bool(b or l))
                assert prediction == graph[n,j], (n,j,b,l,prediction,graph[n,j])
                out.writerow([n,j,m,r,len(sets),b,l,prediction,graph[n,j]])
                count+=1
                if n==63 and j in [3,26,27,28,29]:
                    print(f"n=63, j={j}: {len(sets)} maximum sets, branch {b}, leaf {l}, eqdim {prediction}")
    assert count==780
    print("All 780 odd-order trees agree with the separate extension calculation.")
    with (HERE/'sets_31.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['subset_of_1_to_31']+[f'{way}_j{j}' for j in [3,26,27,28,29]
                                            for way in ['branch','leaf']])
        for a in maxima(31):
            out.writerow([' '.join(map(str,sorted(a)))]+
                         [v for j in [3,26,27,28,29] for v in extensions(a,j)])
    # These are consequences of the supplied table, not a second direct search.
    predicted=[]
    with (HERE/'fixed_j3.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['n','k','r_k_table','r_ceil_half_table','tree_formula','path_formula',
                      'tree_minus_path','direct_tree_if_computed','direct_path_if_computed'])
        for n in range(6,246):
            k=(n-2)//2
            a,b=published_r(k),published_r((n+1)//2)
            tree,path=n-1-a,n-b
            out.writerow([n,k,a,b,tree,path,tree-path,graph.get((n,min(3,n-5))),graph.get((n,-1))])
            if tree>path:
                predicted.append((n,tree,path))
    print("j=3 up to n=245, using published r and the formula (n, tree, path):",predicted)
    assert predicted==[(9,6,5),(27,20,19),(81,66,65),(243,212,211)]


if __name__ == '__main__':
    audit()
