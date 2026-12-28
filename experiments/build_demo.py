import csv,json
from pathlib import Path
src=Path('MathDB_pilot')
data = list(csv.DictReader((src/'trees.csv').open()))
rows = []
for n in range(4,33):
    cells=[]
    for row in data:
        if int(row['n'])!=n: continue
        a,b,v,p,d=[int(row[x]) for x in ('long_arm','short_arm','tree_minimum','path_minimum','difference')]
        label=f'{n} vertices, arms {a}, {b}, 1. Tree {v}, path {p}.'
        sym=['−','·','+'][d+1]
        cells.append(f'<button aria-label="{label}" title="{label}" data-n="{n}" data-t="{b}" data-v="{v}" data-p="{p}" class="d{d+1}">{sym}</button>')
    rows.append(f'<div class="row"><b>{n}</b>' + ''.join(cells) + '</div>')
t = Path('design.html').read_text()
t=t.replace('%%rows%%','\n'.join(rows))
(src/'MathDB_pairs.html').write_text(t)
