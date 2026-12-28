"""Audit n = 4..100, compare two solvers and link pairs and inheritance.
Run python audit.py prepare to write the input to midpoint.cpp and
python audit.py to check its answers and the supplied certificates.
"""
from verify import rows,key,check_witness,children,switch,HERE
from csv import writer
from collections import Counter,defaultdict
import sys
# OEIS A065825: least length containing k numbers in no 3-term AP.
JUMPS=(1,2,4,5,9,11,13,14,20,24,26,30,32,36,40,41,51)
def qp(n):return sum(i<=(n+1)//2 for i in JUMPS)
def universe():
    for n in range(4,101):
        for a in range(1,(n-1)//3+1):
            for b in range(a,(n-1-a)//2+1):
                yield a,b,n-1-a-b

def audit():
    keys=list(universe())
    eq={};isi={};direct={};witness={};info=defaultdict(list)
    for k in keys: info[sum(k)+1,k[0]].append(k)
    for f in ('spiders.csv','extend.csv'):
        for r in rows(f):
            n=int(r['n'])
            u=list(map(int,r['U'].split()))
            q=qp(n)
            if r['a']=='0':
                assert int(r['c'])==n-1 and len(u)==int(r['q_path'])==q
                check_witness((0,0,n-1),u)
                continue
            k=key(r)
            assert k not in eq
            witness[k]=u
            if n<=81:
                assert q==n-int(r['path']) and n-len(u)==int(r['eqdim'])
                bad=int(r['gap'])>0
                direct[k]=True
            else:
                bad=int(r['violates'])==1
                direct[k]=r['source']=='direct'
                assert int(r['q_path'])==q
                if not direct[k]:
                    assert r['source']=='inherited'
                    i=int(r['shortened_arm']); sub=list(k);sub[i]-=1
                    assert 0<=i<=2 and (sub[0]==0 or not eq[tuple(sub)])
                    if sub[0]:
                        offset=1+sum(sub[:i+1])
                        assert u==[t+int(t>=offset) for t in witness[tuple(sub)]]
                else:
                    assert all(sub[0] and eq[sub] for sub in children(k))
            assert bad==(len(u)<q)
            check_witness(k,u)
            eq[k]=bad
    assert keys==list(eq)
    mp={}
    for r in rows('midpoint.csv'):
        k=tuple(int(r[x]) for x in 'abc')
        assert k not in mp and int(r['target'])==qp(sum(k)+1)
        mp[k]=not (int(r['possible_even']) or int(r['possible_odd']))
        assert mp[k]==eq[k]
    assert list(mp)==keys
    margins=[]
    for r in rows('energy.csv'):
        k=key(r);assert k not in isi
        lo,hi,pl,ph,den,flag=(int(r[x]) for x in ('tree_lo','tree_hi','path_lo','path_hi','denominator','violates_upper'))
        assert lo<hi and pl<ph and den==6000000 and (lo>ph or hi<pl)
        assert flag==int(lo>ph)
        isi[k]=bool(flag);margins.append(max(lo-ph,pl-hi))
    assert list(isi)==keys
    print('Total, dimension failures, energy failures, both',len(keys),sum(eq.values()),sum(isi.values()),sum(isi[k] and eq[k] for k in keys))
    print('Minimum energy separation at least',min(margins),'/ 6,000,000')
    covered=set()
    with open(HERE/'deletions.csv','w',newline='') as f:
        out=writer(f);out.writerow(['a','b','c','child_a','child_b','child_c','q_path'])
        for k in keys:
            n=sum(k)+1
            if eq[k] and qp(n)==qp(n-1):
                for sub in sorted(set(children(k))):
                    assert sub[0] and eq[sub]
                    covered.add(sub);out.writerow([*k,*sub,qp(n)])
    roots={k for k in keys if eq[k]}-covered
    closure=set(roots)
    for k in reversed(keys):
        if k in closure and qp(sum(k))==qp(sum(k)+1):closure.update(children(k))
    assert closure=={k for k in keys if eq[k]}
    print('Maximal, covered by leaf removal',len(roots),len(covered))
    with open(HERE/'contrasts.csv','w',newline='') as f:
        out=writer(f);out.writerow(['problem','n','a','b','c','diameter','num_shapes','num_pass','target_b','target_c','unit_steps','switch_abce','maximal_eq'])
        for name,fail in [('351395',eq),('342665',isi)]:
            distances=Counter()
            for k in keys:
                if not fail[k]:continue
                a,b,c=k;n=sum(k)+1
                group=info[n,a]
                passes=[x for x in group if not fail[x]]
                row=[name,n,*k,b+c,len(group),len(passes)]
                if passes:
                    h=min(passes,key=lambda x:(abs(x[1]-b),x))
                    d=abs(b-h[1]);distances[d]+=1
                    row.extend([h[1],h[2],d,switch(k,h)])
                else:
                    assert len(group)==1 and k==(2,2,2) and not fail[(1,2,3)]
                    distances[None]+=1;row.extend(['']*4)
                row.append(int(k in roots) if name=='351395' else '')
                out.writerow(row)
            print(name,'Unit transfers',distances)
    with open(HERE/'sizes.csv','w',newline='') as f:
        out=writer(f);out.writerow(['n','shapes','q_path','eq_failures','energy_failures','maximal_eq','eq_searched','eq_inherited','longest_path_suffices'])
        for n in range(4,101):
            group=[k for k in keys if sum(k)+1==n]
            cnt=sum(direct[k] for k in group)
            out.writerow([n,len(group),qp(n),sum(eq[k] for k in group),sum(isi[k] for k in group),sum(k in roots for k in group),cnt,len(group)-cnt,sum(qp(n-k[0])==qp(n) for k in group)])
    print('82..100',Counter((direct[k],eq[k]) for k in keys if sum(k)>=81))
    print('Agreement on all rows')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    if sys.argv[1:]==['prepare']:
        with open(HERE/'targets.txt','w') as f:
            for k in universe():print(*k,qp(sum(k)+1),file=f)
    else:audit()
