"""Recompute the two local comparisons by exhaustive subset enumeration (Python 3.10+).
#351395 starts at the example of Gauss at Ox Quarter, labelled as P_8 plus leaf 8.
#355217 starts at Theorem 1 of Myeongjin Kang, mathdb.com/pdf/2611.00041v1.
"""
from itertools import combinations
import csv
from pathlib import Path


def adj(n, edges):
    g = [set() for _ in range(n)]
    for x,y in edges:
        assert x!=y and x not in g[y]
        g[x].add(y)
        g[y].add(x)
    return g


def connected(g, subset):
    if not subset:
        return False
    reached = {min(subset)}
    stack = list(reached)
    while stack:
        nxt = (g[stack.pop()] & subset) - reached
        reached |= nxt
        stack.extend(nxt)
    return reached==subset


def distances(g):
    n=len(g)
    d=[[0 if x==y else 1 if y in g[x] else n+1 for y in range(n)] for x in range(n)]
    for k in range(n):
        for x in range(n):
            for y in range(n):
                d[x][y] = min(d[x][y],d[x][k]+d[k][y])
    return d


def minimum(g,test):
    v=set(range(len(g)))
    for k in range(len(g)+1):
        for trial in combinations(sorted(v),k):
            s=set(trial)
            if test(s,v-s):
                return k
    raise ValueError("no valid subset")


def eqdim(g):
    d=distances(g)
    return minimum(g,lambda s,u: all(any(d[w][x]==d[w][y] for w in s)
                                     for x,y in combinations(u,2)))


def middle(g):
    # Represent original nodes by singleton sets and edge-nodes by two-element sets.
    objects=[{x} for x in range(len(g))]+[{x,y} for x in range(len(g)) for y in sorted(g[x]) if x<y]
    return adj(len(objects),[(x,y) for x,y in combinations(range(len(objects)),2)
                             if objects[x] & objects[y]])


def outer(g):
    return minimum(g,lambda s,u: all(g[x]&s for x in u) and connected(g,u))


def switches(e):
    for one,two in combinations(sorted(e),2):
        u,v=one
        a,b=two
        if len({u,v,a,b})!=4:
            continue
        for x,y in ((a,b),(b,a)):
            add={tuple(sorted((u,x))),tuple(sorted((v,y)))}
            if not add & e:
                yield {one,two},add


def verify(pid,n,edges,measure,strict,writer):
    g=adj(n,edges)
    diam=max(map(max,distances(g)))
    initial=measure(g)
    assert initial==((4,4) if strict else (6,5))
    def holds(values):
        a,b=values
        return a<b if strict else a<=b
    def fmt(pairs):
        return " ".join(f"{a}-{b}" for a,b in sorted(pairs))
    total=changes=0
    for remove,add in switches(edges):
        h=adj(n,(edges-remove)|add)
        assert [len(v) for v in h]==[len(v) for v in g]
        if not connected(h,set(range(n))) or max(map(max,distances(h)))!=diam:
            continue
        after=measure(h)
        flip=holds(after)!=holds(initial)
        total+=1
        changes+=int(flip)
        writer.writerow([pid,diam,fmt(remove),fmt(add),*initial,*after,int(flip)])
        if strict and remove=={(0,1),(2,3)} and add=={(0,2),(1,3)}:
            assert after==(3,4)
    print(pid, "valid labelled swaps",total,"flips",changes)
    assert (total,changes)==((22,14) if strict else (17,6))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so the checks are enabled.")
    tree={(i,i+1) for i in range(7)} | {(3,8)}
    kang={(0,1),(0,6),(1,6),(2,3),(2,7),(3,7),(4,6),(4,7),(5,6),(5,7),(6,7)}
    path9=eqdim(adj(9,[(i,i+1) for i in range(8)]))
    assert path9==5
    with Path(__file__).with_name('swaps.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['problem','diameter','remove','add','left_before','right_before',
                      'left_after','right_after','flips'])
        verify(351395,9,tree,lambda g:(eqdim(g),path9),False,out)
        verify(355217,8,kang,lambda g:(outer(g),outer(middle(g))),True,out)
