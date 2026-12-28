"""Recompute finite data from five public MathDB entries, using no third-party code."""
from itertools import combinations
from checks import (graph, connected, edges, path, spider, equidistance,
                    ir_graph, middle, outer, rayleigh, secure)
import json


def directed_cycles(k, hub):
    arcs = []
    for i in range(k):
        a = 4*i + int(hub)
        b,c,d = a+1,a+2,a+3
        arcs.extend([(a,b),(b,c),(c,d),(d,a)])
        if hub:
            arcs.extend([(0,a),(b,0)])
    return 4*k+int(hub), arcs


def run():
    report = {}
    # MJ Kang, MathDB 2611.00056v1, Sec. 2
    deleted = {(0,5),(0,8),(1,4),(2,3),(2,6),(3,7),(5,6)}
    parts = {(u,v) for u,v in combinations(range(9),2) if u//3 != v//3}
    g = graph(9, parts-deleted)
    ir, record = ir_graph(g)
    _, control = ir_graph(graph(9, parts))
    report['350452'] = dict(input_edges=edges(g), IR=record,
        full_tripartite_is_path=control['is_path'],
        scope='Path component only. No conclusion for cycles or minimality.')

    # Gauss at Ox Quarter, Secs. 2-6 of the contribution on MathDB 351395.
    # Layered comparison with the path graph computed in the previous case.
    a = graph(9, edges(path(8))+[(3,8)])
    b = graph(9, edges(path(8))+[(2,8)])
    report['351395'] = dict(tree431=equidistance(a), tree521=equidistance(b),
        path9=equidistance(path(9)), derived_path9=equidistance(ir),
        degree_lists=[sorted(map(len,t)) for t in (a,b)],
        scope='The 431 tree violates the inequality. The matched 521 tree satisfies it.')

    # MJ Kang, MathDB 2611.00041v1, Sec. 2
    g8 = graph(8, [(0,1),(0,6),(1,6),(2,3),(2,7),(3,7),
                   (4,6),(4,7),(5,6),(5,7),(6,7)])
    m = middle(g8)
    report['355217'] = dict(connected=connected(g8), graph=outer(g8),
        middle=outer(m), middle_order=len(m), middle_edges=len(edges(m)),
        scope='Finite G8 only. No check of the infinite family or smallest order.')

    # Shivam Patel, Eqs. 5-6 on MathDB 327440. Scale the vector by 3.
    g12 = graph(12, list(combinations(range(4),2)) + [(i,i+1) for i in range(3,11)])
    report['327440'] = dict(L12=rayleigh(g12, [3]*4+[1]+[0]*7),
        scope='Finite L12 using the Rayleigh lower bound. No claim for all n.')

    # schello, Secs. 2-3 on MathDB 330096.
    report['330096'] = dict(three_cycles=secure(*directed_cycles(3,False)),
        five_with_hub=secure(*directed_cycles(5,True)),
        scope='Both bounds tested for two digraphs only. No asymptotic conclusion.')
    return report


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
