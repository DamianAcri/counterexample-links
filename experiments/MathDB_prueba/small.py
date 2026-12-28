"""Small independent check using only the Python standard library.
Count actual feasible sets using all possible equidistant witnesses.
A path of n vertices is (n-1,). The other tuples are arm lengths.
"""
from csv import writer
from itertools import combinations
from pathlib import Path
from math import comb

def count(arms, target):
    pts=[(-1,0)]+[(j,k) for j,a in enumerate(arms) for k in range(1,a+1)]
    def distance(x,y):
        j,b=pts[x]; k,c=pts[y]
        return abs(b-c) if j==k else b+c
    v=range(len(pts))
    w={(i,j):sum(1<<k for k in v if distance(i,k)==distance(j,k))
       for i,j in combinations(v,2)}
    colors=[[i for i in v if pts[i][1]%2==c] for c in [0,1]]
    assert all(w[min(i,j),max(i,j)]==0 for i in colors[0] for j in colors[1])
    good=trials=0
    for part in colors:
        for u in combinations(part,target):
            trials+=1
            other=~sum(1<<i for i in u)
            if all(w[p] & other for p in combinations(u,2)):
                good+=1
    assert trials==sum(comb(len(part),target) for part in colors)
    return trials,good

if __name__=="__main__":
    if not __debug__: raise RuntimeError("Enable assertions")
    with open(Path(__file__).with_name('small.csv'),'w',newline='') as f:
        out=writer(f);out.writerow(['n','arms','q','eqdim','choices_q','valid_q','choices_next','valid_next'])
        for arms,q in [((8,),4),((1,3,4),3),((1,2,5),4),
                       ((25,),7),((2,9,14),7),
                       ((26,),8),((3,9,14),7),
                       ((27,),8),((4,8,15),7),((4,7,16),8),
                       ((28,),8),((5,9,14),7),((5,8,15),8)]:
            n=sum(arms)+1
            tried,valid=count(arms,q)
            more,better=count(arms,q+1)
            assert valid and not better
            row=[n,' '.join(map(str,arms)),q,n-q,tried,valid,more,better]
            out.writerow(row)
            print(row)
