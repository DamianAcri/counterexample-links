"""Recompute the tree sweep with BFS and search over forbidden subsets.

Does not import trees.py, assume parity, or use a closed formula for distance.
"""
import csv
from itertools import combinations
from pathlib import Path
from checks import distances, path, spider


def alternate(g):
    # T = V minus S. Every pair {u,v} creates a forbidden subset of T,
    # comprising u, v and every possible equalizer of that pair.
    n = len(g)
    d = distances(g)
    forbidden = [set() for _ in range(n)]
    for u,v in combinations(range(n),2):
        bad = {u,v} | {w for w in range(n) if d[u][w] == d[v][w]}
        forbidden[max(bad)].add(sum(1<<w for w in bad))
    # Enumerate candidate T in ascending vertex order. A newly contained
    # forbidden subset must end at the last vertex added.
    checks = [tuple(sorted(row, key=int.bit_count)) for row in forbidden]
    best = 0
    def visit(i, T, size):
        nonlocal best
        if size+n-i <= best:
            return
        best = max(best, size)
        while size+n-i > best:
            trial = T | (1<<i)
            for mask in checks[i]:
                if (trial & mask) == mask:
                    break
            else:
                visit(i+1, trial, size+1)
            i += 1
    visit(0,0,0)
    return n-best


def verify(filename):
    seen = set()
    paths = {}
    with open(filename, encoding='utf8') as f:
        for record in csv.DictReader(f):
            n,a,b,c,p,t,delta = [int(record[k]) for k in
                ('n','long_arm','short_arm','leaf_arm','path_minimum','tree_minimum','difference')]
            if n not in paths:
                paths[n] = alternate(path(n))
            if ((n,b) in seen or c!=1 or a+b+2 != n or a < b or
                    p!=paths[n] or alternate(spider(a,b,c))!=t or t-p!=delta):
                raise ValueError(f"Mismatch in {record}")
            seen.add((n,b))
    expected = {(n,b) for n in range(4,33) for b in range(1,(n-2)//2+1)}
    if seen != expected:
        raise ValueError("Incomplete or unexpected coverage")
    return f"Agreed on {len(seen)} trees and {len(paths)} reference paths."

if __name__ == '__main__':
    print(verify(Path(__file__).with_name('trees.csv')))
