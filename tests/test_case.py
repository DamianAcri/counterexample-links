"""Regression tests for the finite leaf example. Run from the repository root."""
import csv
import unittest
from collections import Counter
from itertools import product

from tools import check_case as case


def rows(filename):
    with (case.ROOT / 'data' / filename).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


class LeafExample(unittest.TestCase):
    def test_nine_vertex_origin(self):
        for shape, q, count in [((1, 3, 4), 3, 9), ((1, 2, 5), 4, 2), ((8,), 4, 1)]:
            with self.subTest(shape=shape):
                self.assertEqual(case.exact(shape, q), count)

    def test_bad_witnesses_and_bounds(self):
        for u in [(0, 1), (2, 2), (-1,), (29,)]:
            self.assertFalse(case.valid(case.SEED, u))
        with self.assertRaises(ValueError):
            case.exact((8,), 3)  # feasible, but not optimal
        with self.assertRaises(ValueError):
            case.exact((8,), 5)  # infeasible

    def test_seed(self):
        self.assertEqual(case.exact(case.SEED, 7), 147)

    def test_all_ordered_deletions(self):
        for depth, layer in enumerate(case.levels()):
            # Count direct, labelled choices, independently of children().
            counts = Counter()
            for sequence in product(range(3), repeat=depth):
                lengths = [x - sequence.count(i) for i, x in enumerate(case.SEED)]
                counts[tuple(sorted(lengths))] += 1
            self.assertEqual(layer, counts)
            self.assertEqual(sum(layer.values()), 3**depth)
        self.assertEqual(case.levels()[3][(2, 9, 14)], 1)
        self.assertEqual(case.levels()[3][(4, 8, 13)], 6)

    def test_shape_table(self):
        nodes = rows('leaf_cases.csv')
        self.assertEqual(len(nodes), 20)
        self.assertEqual(Counter(int(r['removed']) for r in nodes),
                         {0: 1, 1: 3, 2: 6, 3: 10})
        for row in nodes:
            depth = int(row['removed'])
            shape = tuple(int(row[x]) for x in 'abc')
            u = tuple(map(int, row['unobserved_U'].split()))
            self.assertEqual(len(u), 7)
            self.assertTrue(case.valid(shape, u))
            self.assertEqual(row['violates'], '1' if depth < 3 else '0')
            self.assertEqual(int(row['eqdim_tree']), 22 - depth)
            if depth == 3:
                self.assertEqual(int(row['eqdim_path']), 19)

    def test_edge_table(self):
        table = rows('leaf_steps.csv')
        self.assertEqual(len(table), 30)
        self.assertEqual(Counter(e['outcome'] for e in table),
                         {'inherited_violation': 12, 'witnessed_tie': 18})
        def node(row, side):
            return tuple(int(row[side + '_' + k]) for k in 'abc')
        observed = {(node(e, 'parent'), node(e, 'child')) for e in table}
        expected = {(p, c) for level in case.levels()[:3]
                    for p in level for c in case.children(p)}
        self.assertEqual(observed, expected)
        self.assertEqual(len(observed), len(table))


if __name__ == '__main__':
    unittest.main()
