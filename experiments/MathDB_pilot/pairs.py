"""Generate all one-swap neighbours of two labelled witness graphs."""
from itertools import combinations
from checks import graph, edges, connected, distances, outer, middle, equidistance, path


def diameter(g):
    return max(max(r.values()) for r in distances(g))


def swaps(g):
    # Remove two disjoint edges. Try both ways to reconnect the endpoints.
    base = set(edges(g))
    for e1,e2 in combinations(sorted(base),2):
        u,v = e1
        x,y = e2
        if len({u,v,x,y}) != 4:
            continue
        for a,b in [(x,y),(y,x)]:
            if a in g[u] or b in g[v]:
                continue
            add = [(u,a),(v,b)]
            yield [e1,e2], add, graph(len(g), sorted(base-{e1,e2})+add)


def tree_values(g):
    return (equidistance(g)['minimum'], equidistance(path(len(g)))['minimum'])


def middle_values(g):
    return (outer(g)['minimum'], outer(middle(g))['minimum'])


def compare(g, measure, strict):
    def holds(a,b):
        return a<b if strict else a<=b
    d = diameter(g)
    original = measure(g)
    found = []
    for remove, add, new in swaps(g):
        if not connected(new) or diameter(new) != d:
            continue
        if list(map(len,g)) != list(map(len,new)):
            raise ValueError('Degree mismatch')
        values = measure(new)
        found.append(dict(remove=remove, add=add, values=values,
                          changed=holds(*original)!=holds(*values)))
    return dict(edges=edges(g), degrees=list(map(len,g)), diameter=d,
                values=original, strict=strict, labelled=len(found),
                changed=sum(r['changed'] for r in found), comparisons=found)


def run():
    tree = graph(9, edges(path(8))+[(3,8)])
    g8 = graph(8, [(0,1),(0,6),(1,6),(2,3),(2,7),(3,7),
                   (4,6),(4,7),(5,6),(5,7),(6,7)])
    return {'351395': compare(tree,tree_values,False),
            '355217': compare(g8,middle_values,True)}


if __name__ == '__main__':
    import json
    print(json.dumps(run(), indent=2))
