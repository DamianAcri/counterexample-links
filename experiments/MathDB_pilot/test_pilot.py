"""Run with python -m unittest -v in this directory."""
import csv
import json
import unittest
from pathlib import Path
from itertools import combinations
from checks import (graph, connected, path, spider, equidistance, middle, outer,
                    rayleigh, secure, ir_graph)
from crosscheck import verify, alternate
import pilot
import trees
import pairs

HERE = Path(__file__).parent


class FiniteExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = pilot.run()

    def test_ir(self):
        ir = self.data['350452']
        self.assertEqual(ir['IR']['maximum'], 3)
        self.assertEqual(len(ir['IR']['sets']), 9)
        self.assertTrue(ir['IR']['is_path'])
        self.assertFalse(ir['IR']['is_cycle'])
        self.assertFalse(ir['full_tripartite_is_path'])
        self.assertTrue(ir_graph(graph(3,combinations(range(3),2)))[1]['is_cycle'])

    def test_tree(self):
        t = self.data['351395']
        self.assertEqual(t['tree431']['counts'], [0,0,0,0,0,0,9,16,9,1])
        self.assertEqual(t['tree521']['minimum'], 5)
        self.assertEqual(t['derived_path9']['counts'],t['path9']['counts'])
        self.assertEqual(t['path9']['minimum'], 5)
        self.assertEqual(t['degree_lists'][0], t['degree_lists'][1])
        self.assertEqual(t['tree431']['diameter'], t['tree521']['diameter'])

    def test_middle(self):
        m = self.data['355217']
        self.assertTrue(m['connected'])
        self.assertEqual((m['middle_order'],m['middle_edges']), (19,48))
        self.assertEqual((m['graph']['minimum'],m['middle']['minimum']), (4,4))
        K3 = graph(3,combinations(range(3),2))
        self.assertLess(outer(K3)['minimum'], outer(middle(K3))['minimum'])

    def test_rayleigh(self):
        record = self.data['327440']['L12']
        self.assertEqual(record['squared_margin'], '44/12321')
        self.assertTrue(record['refutes'])
        self.assertFalse(rayleigh(path(4),[1]*4)['refutes'])
        self.assertFalse(rayleigh(path(4),[1,-1,1,-1])['refutes'])

    def test_secure(self):
        for key, bound, optimum, strong in [('three_cycles',8,9,False),('five_with_hub',14,15,True)]:
            obj = self.data['330096'][key]
            self.assertEqual((obj['bound'], obj['strong']), (bound,strong))
            for name in ['oso','iso']:
                self.assertEqual(obj[name]['minimum'], optimum)
        with self.assertRaises(ValueError):
            secure(3,[(0,1),(1,2)])
        # Direct, set-based enumeration catches a swapped arc convention.
        arcs = [(0,1),(0,2),(0,3),(1,0),(2,0),(3,1)]
        V = set(range(4))
        def dom(S):
            return all(any((u,v) in arcs for u in S) for v in V-S)
        result = secure(4,arcs)
        for key in ['oso','iso']:
            def good(S):
                return dom(S) and all(any(((u,v) if key=='oso' else (v,u)) in arcs
                                          and dom((S-{u}) | {v}) for u in S) for v in V-S)
            optimum = min(len(S) for k in range(5) for S in combinations(V,k) if good(set(S)))
            self.assertEqual(result[key]['minimum'],optimum)
            self.assertTrue(good(set(result[key]['example'])))

    def test_examples_snapshot(self):
        self.assertEqual(json.loads(json.dumps(self.data)),json.loads((HERE/'results.json').read_text()))

    def test_swaps(self):
        results = pairs.run()
        for key, counts in [('351395',(17,6)),('355217',(22,14))]:
            r = results[key]
            self.assertEqual((r['labelled'],r['changed']),counts)
            self.assertEqual(len({tuple(map(tuple,c['remove']+c['add'])) for c in r['comparisons']}),counts[0])
        self.assertEqual(json.loads(json.dumps(results)),json.loads((HERE/'pairs.json').read_text()))

    def test_sweep(self):
        with open(HERE/'trees.csv', encoding='utf8') as f:
            rows = [{k: int(v) for k,v in r.items()} for r in csv.DictReader(f)]
        self.assertEqual(rows,trees.sweep())
        self.assertEqual([(r['n'],r['short_arm']) for r in rows if r['difference']>0],
                         [(9,3),(27,3),(27,4),(27,11),(27,12)])
        self.assertIn('225 trees', verify(HERE/'trees.csv'))

    def test_unrestricted_small_cases(self):
        for n in range(4,13):
            for i in range((n-2)//2+1):
                g = spider(n-2-i,i,1) if i else path(n)
                value = equidistance(g)['minimum']
                self.assertEqual(value, alternate(g))
                self.assertEqual(value,trees.minimum(n,i))
