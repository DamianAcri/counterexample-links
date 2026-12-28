"""Third test, MathDB #382342. Standard library only, exact integer bounds."""
from itertools import combinations
from math import isqrt
from collections import Counter

def invariants(edges):
    adj={i:set() for i in range(1,8)}
    for u,v in edges:
        assert 1<=u<v<=7
        adj[u].add(v);adj[v].add(u)
    d=sorted(map(len,adj.values()))
    assert 1<=min(d)<=max(d)<=4
    diam=0
    for v in adj:
        reached={v}
        for depth in range(1,7):
            reached=reached.union(*(adj[u] for u in reached))
            if len(reached)==7:break
        assert len(reached)==7
        diam=max(diam,depth)
    return diam,d

def counts(degrees):
    hits=Counter(y-x for x,y in combinations(degrees,2))
    return tuple(hits[i] for i in (1,2,3))

def bounds(c):
    # Value lies between the returned integers divided by 1000.
    z=[isqrt(i*10**6) for i in (1,2,3)]
    lower=sum(i*j for i,j in zip(c,z))
    return lower,lower+sum(c[1:])

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    edges={(1,2),(1,3),(1,5),(1,6),(2,3),(2,4),(2,7),(3,4)}
    d0,a=invariants(edges)
    d1,b=invariants(edges-{(1,2)}|{(1,7)})
    c=[1,1,2,3,3,4,4] # prescribed by the proposed extension for n=7
    assert d0==d1==3
    assert (counts(a),counts(c),counts(b))==((6,5,6),(8,6,4),(10,6,2))
    assert bounds(counts(a))[0]>bounds(counts(c))[1]
    assert bounds(counts(c))[0]>bounds(counts(b))[1]
    for name,l in [('submitted',a),('proposed reference',c),('modified',b)]:
        print(name,l,counts(l),bounds(counts(l)),'/1000')
