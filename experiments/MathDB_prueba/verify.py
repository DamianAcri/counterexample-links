"""Rebuild the comparison table, check witnesses and test a pruning rule.
Relies only on the standard library. Run after spiders.cpp and energy.py,
or directly on the included CSV files. No claim of independent optimality
from feasibility alone. See small.py and README.md.
"""
from pathlib import Path
from csv import DictReader,writer
from collections import Counter,defaultdict
from itertools import combinations
HERE=Path(__file__).resolve().parent

def rows(name):
    with open(HERE/name) as f:
        yield from DictReader(f)

def key(r):
    a,b,c=(int(r[x]) for x in 'abc')
    assert 1<=a<=b<=c and 1+a+b+c==int(r['n'])
    return (a,b,c)

def check_witness(k,u):
    xyz=[(-1,0)]+[(j,h) for j,d in enumerate(k) for h in range(1,d+1)]
    assert len(set(u))==len(u) and all(0<=i<len(xyz) for i in u)
    seen=set(range(len(xyz)))-set(u)
    # The midpoint on the unique path always suffices when it is observed.
    # Otherwise test all off-path witnesses using exact distances.
    def dist(x,y):
        j,b=xyz[x]; l,c=xyz[y]
        return abs(b-c) if l==j else b+c
    for i,t in combinations(u,2):
        j,b=xyz[i];l,c=xyz[t]
        assert (b+c)%2==0
        if l==j: mid=(i+t)//2
        elif b==c: mid=0
        elif b>c: mid=i-b+(b-c)//2
        else: mid=t-c+(c-b)//2
        if mid not in seen:
            assert any(dist(i,w)==dist(t,w) for w in seen)

def children(k):
    for i in range(3):
        v=list(k); v[i]-=1
        yield tuple(sorted(v)) # shortest arm zero denotes a path

def switch(k,h):
    # Exchange two terminal segments. Verify on labelled graphs by rebuilding
    # both adjacency lists and walking outwards along all arms.
    n=sum(k)+1
    d=abs(h[1]-k[1])
    i,j=(1,2) if h[1]<k[1] else (2,1) # donor, recipient
    arms=[]; g=[set() for _ in range(n)]
    end=0
    for size in k:
        v=[0]+list(range(end+1,end+size+1)); end+=size
        arms.append(v)
        for x,y in zip(v,v[1:]): g[x].add(y);g[y].add(x)
    degrees=list(map(len,g))
    a,b=arms[i][-d-2:-d]   # prefix end and start of donated segment
    c,e=arms[j][-2:]
    assert len({a,b,c,e})==4
    for x,y in [(a,b),(c,e)]:g[x].remove(y);g[y].remove(x)
    for x,y in [(a,e),(c,b)]:
        assert y not in g[x]
        g[x].add(y);g[y].add(x)
    assert degrees==list(map(len,g))
    reached={0}; lens=[]
    for y in g[0]:
        x=0; length=0
        while True:
            assert y not in reached
            reached.add(y); length+=1
            if len(g[y])==1: break
            x,y=y,next(iter(g[y]-{x}))
        lens.append(length)
    assert len(reached)==n and tuple(sorted(lens))==h and sum(h[1:])==sum(k[1:])
    return ' '.join(map(str,(a,b,c,e)))

def main():
    if not __debug__: raise RuntimeError("Enable assertions")
    wanted=[(a,b,n-1-a-b) for n in range(4,82) for a in range(1,n)
            for b in range(a,n) if b<=n-1-a-b]
    gap={}; egap={}; path={3:2}; bysize=Counter(); pool=defaultdict(list)
    for r in rows('spiders.csv'):
        k=key(r); n=int(r['n']); u=list(map(int,r['U'].split()))
        q=n-int(r['path'])
        assert q==path.setdefault(n,q)
        assert k not in gap and n-len(u)==int(r['eqdim'])
        check_witness(k,u)
        gap[k]=int(r['gap'])
        assert gap[k]==q-len(u)
        pool[n,k[0]].append(k)
        if gap[k]>0: bysize[n]+=1
    assert list(gap)==wanted
    for r in rows('energy.csv'):
        k=key(r)
        l,h,x,y,d,flag=(int(r[v]) for v in ['tree_lo','tree_hi','path_lo','path_hi','denominator','violates_upper'])
        if sum(k)+1>81:continue
        assert k not in egap and d==6000000 and l<h and x<y
        assert (l>y or h<x) and flag==int(l>y)
        egap[k]=flag
    assert list(egap)==wanted
    print('Shapes',len(wanted),'dimension gaps', Counter(gap.values()))
    print('Dimension failures by n',bysize)
    print('ISI failures by n',Counter(sum(k)+1 for k in wanted if egap[k]))
    assert not any(egap[k] and gap[k]>0 for k in wanted)
    # Bottom-up replay. The full answer is consulted only on non-inferred rows.
    inferred={}; stats=Counter(); redundant=set()
    with open(HERE/'pruning.csv','w',newline='') as f:
        out=writer(f);out.writerow(['n','a','b','c','q_path','method','passing_subtree','violates'])
        for k in wanted:
            n=sum(k)+1; why='direct'; via=''
            if path[n]==path[n-1]:
                for sub in children(k):
                    if sub[0]==0 or not inferred[sub]:
                        inferred[k]=False
                        why='inferred'
                        via='path' if sub[0]==0 else ' '.join(map(str,sub))
                        break
                if gap[k]>0:
                    assert all(sub[0] and gap[sub]>0 for sub in children(k))
                    redundant.update(children(k))
            if why=='direct':
                inferred[k]=gap[k]>0
                stats['plateau' if path[n]==path[n-1] else 'jump']+=1
            stats[why]+=1
            out.writerow([n,*k,path[n],why,via,int(inferred[k])])
    assert all(inferred[k]==(gap[k]>0) for k in wanted)
    print('Replay',stats,'redundant violations via leaf deletion',len(redundant))
    with open(HERE/'pairs.csv','w',newline='') as f:
        out=writer(f);out.writerow(['problem','n','a','b','c','diameter','num_shapes','num_pass','target_b','target_c','unit_steps','switch_abce'])
        for name,val in [('351395',gap),('342665',egap)]:
            distances=Counter()
            for k in wanted:
                if val[k]<=0:continue
                a,b,c=k; n=1+a+b+c
                group=pool[n,a]
                passes=[x for x in group if val[x]<=0]
                result=[name,n,a,b,c,b+c,len(group),len(passes)]
                if passes:
                    h=min(passes,key=lambda x:(abs(x[1]-b),x))
                    steps=abs(b-h[1]); distances[steps]+=1
                    result.extend([h[1],h[2],steps,switch(k,h)])
                else:
                    distances[None]+=1; result.extend(['']*4)
                    assert k==(2,2,2) and len(group)==1 and not val[(1,2,3)]
                out.writerow(result)
            print(name,'Unit transfers',distances)
    print('All checks passed')
if __name__=='__main__':main()
