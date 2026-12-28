"""Generate a self-contained bilingual HTML explorer from audited CSVs."""
from verify import HERE, rows,key
import json
eq={};energy={}
for f in ['spiders.csv','extend.csv']:
    for r in rows(f):
        if r['a']=='0':continue
        n=int(r['n'])
        if f=='spiders.csv':
            eq[key(r)]=[int(r['eqdim']),int(r['path']),True]
        else:
            eq[key(r)]=[n-len(r['U'].split()),n-int(r['q_path']),r['source']=='direct']
for r in rows('energy.csv'):
    energy[key(r)]=[int(r[x]) for x in ('tree_lo','tree_hi','path_lo','path_hi')]
def data(k):
    return [*k,*eq[k],*energy[k]]
items=[]
for r in rows('contrasts.csv'):
    k=key(r)
    h=(int(r['a']),int(r['target_b']),int(r['target_c'])) if r['unit_steps'] else (1,2,3)
    items.append([r['problem'],data(k),data(h),int(r['unit_steps'] or '0'),int(r['maximal_eq'] or '0')])
assert len(items)==257
page=(HERE/'view.html').read_text(encoding='utf-8')
page=page.replace('/*DATA*/',json.dumps(items,separators=(',',':')))
(HERE/'MathDB_comparacion.html').write_text(page,encoding='utf-8')
