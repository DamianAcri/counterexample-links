"""Rigorous intervals for inverse-sum-indegree energy on paths and three-arm trees.
NumPy locates eigenvalues. Only exact integer sign counts certify the intervals.
Run with OPENBLAS_NUM_THREADS=1 python3 energy.py from this directory.
"""
from csv import DictReader,writer
from collections import Counter
import math
import numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
SCALE=60
D=10**5   # grid per scaled unit. In original units the denominator is 6,000,000.

def layout(arms):
    # Arms listed from each leaf inward. A path is one arm rooted at an end.
    out=[]
    k=len(arms)
    for a in arms:
        deg=[1]+[2]*(a-1)+[k]
        x=[SCALE*i*j//(i+j) for i,j in zip(deg,deg[1:])]
        assert all(w*(i+j)==SCALE*i*j for w,i,j in zip(x,deg,deg[1:]))
        out.append(x)
    return out

def greater(chains,t):
    # Number of eigenvalues of D*SCALE*S strictly above the integer t.
    # Eliminate every arm toward the center in tI - D*SCALE*S.
    # Pivot signs are signs of consecutive leading determinant ratios.
    negatives=0
    a,b=t,1   # current central Schur complement as a fraction
    for inner,central in chains:
        p,q=1,t
        for w2 in inner:
            p,q=q,t*q-w2*p
            if not q: return None
            if (p<0)!=(q<0): negatives+=1
        a,b=a*q-b*central*p,b*q
    if not a: return None
    return negatives+int((a<0)!=(b<0))

def enclosure(arms):
    ws=layout(arms)
    n=1+sum(arms)
    A=np.zeros((n,n))
    end=0
    for arm in ws:
        previous=0
        for w in reversed(arm):
            end+=1; A[previous,end]=A[end,previous]=w
            previous=end
    chains=[(tuple((D*w)**2 for w in arm[:-1]), (arm[-1]*D)**2) for arm in ws]
    # The spectrum is symmetric by bipartiteness. The exact number of positive
    # eigenvalues equals the matching number, from the tree determinant expansion.
    positive=sum(a//2 for a in arms)+int(any(a%2 for a in arms))
    estimates=np.linalg.eigvalsh(A)[::-1][:positive]
    for width in [2,8,32,128]:
        bands=[]
        for value in estimates:
            guess=round(float(value)*D)
            lo,hi=max(1,guess-width),guess+width
            if bands and bands[-1][0]<=hi:
                bands[-1][0]=min(lo,bands[-1][0])
                bands[-1][2]+=1
            else:
                bands.append([lo,hi,1])
        above=0; lower=upper=0
        for lo,hi,num in bands:
            if greater(chains,hi)!=above or greater(chains,lo)!=above+num:
                break
            above+=num;lower+=2*num*lo;upper+=2*num*hi
        if above==positive:
            return lower,upper
    raise ArithmeticError(arms)

if __name__=="__main__":
    if not __debug__: raise RuntimeError("Enable assertions")
    paths={n:enclosure([n-1]) for n in range(4,101)}
    types=Counter(); gap=None
    from itertools import chain
    with open(HERE/'spiders.csv') as f,open(HERE/'extend.csv') as ext,open(HERE/'energy.csv','w',newline='') as g:
        out=writer(g);out.writerow(['n','a','b','c','tree_lo','tree_hi','path_lo','path_hi','denominator','violates_upper'])
        for r in chain(DictReader(f),DictReader(ext)):
            if r['a']=='0':continue
            n,a,b,c=(int(r[x]) for x in ('n','a','b','c'))
            lo,hi=enclosure([a,b,c])
            l,h=paths[n]
            assert lo>h or hi<l, (a,b,c,lo,hi,l,h)
            margin=max(lo-h,l-hi)
            gap=margin if gap is None else min(gap,margin)
            types[(int(r.get('gap',r.get('violates')))>0,lo>h)]+=1
            out.writerow([n,a,b,c,lo,hi,l,h,D*SCALE,int(lo>h)])
    print(types,'Smallest certified separation at least',gap,'/',D*SCALE)
