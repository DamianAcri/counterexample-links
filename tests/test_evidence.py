"""Cross-check the archived samples and the two fixed witnesses."""
import csv
import unittest
from collections import Counter
from itertools import combinations

from tools import check_case as case, two_patterns as fixed


def records(filename):
    with (case.ROOT / "experiments" / filename).open(encoding="utf-8", newline="") as file:
        yield from csv.DictReader(file)


class Patterns(unittest.TestCase):
    def test_self_contained_proof(self):
        self.assertEqual(fixed.verify(), (10, 20))

    def test_coverage_by_bfs(self):
        # Independent check on each of the ten actual trees, with local labels.
        coverage = Counter()
        for shape in case.levels()[3]:
            labels = fixed.vertices(shape)
            fits = []
            for core, positions in fixed.PATTERNS.items():
                if set(positions) <= set(labels):
                    u = tuple(labels.index(v) for v in positions)
                    self.assertTrue(case.valid(shape, u))
                    coverage[core] += 1
                    fits.append(core)
            self.assertTrue(fits)
        self.assertEqual(coverage, {(2, 8, 10): 7, (4, 6, 10): 7})

    def test_no_single_pattern_by_bfs(self):
        # Enumerate feasible seed placements first, then test survival.
        labels = fixed.vertices(case.SEED)
        outcomes = [set(fixed.vertices(k)) for k in case.levels()[3]]
        survivors = []
        for part in case.constraints(case.SEED)[0]:
            for u in combinations(part, 7):
                if case.valid(case.SEED, u):
                    survivors.append(sum({labels[i] for i in u} <= v for v in outcomes))
        self.assertEqual(len(survivors), 147)
        self.assertEqual(max(survivors), 7)

    def test_invalid_pattern(self):
        tree = set(fixed.vertices((2, 8, 10)))
        for bad in [(fixed.O, fixed.O), (fixed.O, ("A", 1)), (("A", 3),)]:
            self.assertFalse(fixed.feasible(tree, bad))


class Archive(unittest.TestCase):
    def test_overlapping_minima(self):
        # j on a spine with n-2 edges corresponds to lengths (1, j, n-2-j).
        direct = {(int(r["n"]), int(r["j"])): int(r["eqdim"])
                  for r in records("MathDB_verificacion/direct.csv")}
        broad = {(int(r["n"]), int(r["b"])): (int(r["eqdim"]), int(r["path"]))
                 for r in records("MathDB_prueba/spiders.csv") if r["a"] == "1"}
        self.assertEqual(len(broad), 1560)
        self.assertEqual(broad, {(n, j): (d, direct[n, -1])
                                 for (n, j), d in direct.items() if j > 0})
        pilot = {(int(r["n"]), int(r["short_arm"])):
                 (int(r["tree_minimum"]), int(r["path_minimum"]))
                 for r in records("MathDB_pilot/trees.csv")}
        self.assertEqual(len(pilot), 225)
        self.assertEqual(pilot, {k: v for k, v in broad.items() if k[0] <= 32})

    def test_leaf_coverage_by_window(self):
        # Use the second solver's threshold decisions, independently of audit.py.
        failed = {}
        for r in records("MathDB_prueba/midpoint.csv"):
            if r["possible_even"] == r["possible_odd"] == "0":
                failed[tuple(int(r[k]) for k in "abc")] = int(r["target"])
        self.assertEqual(len(failed), 248)
        links = set()
        for parent, q in failed.items():
            for i in range(3):
                lengths = list(parent)
                lengths[i] -= 1
                child = tuple(sorted(lengths))
                if failed.get(child) == q:
                    links.add((parent, child))
        recorded = {(tuple(int(r[x]) for x in "abc"),
                     tuple(int(r["child_" + x]) for x in "abc"))
                    for r in records("MathDB_prueba/deletions.csv")}
        self.assertEqual(links, recorded)
        self.assertEqual(len(links), 278)
        for limit, total, covered in [(81, 160, 11), (100, 248, 166)]:
            sample = {k for k in failed if sum(k) + 1 <= limit}
            targets = {c for p, c in links if p in sample}
            self.assertEqual((len(sample), len(targets)), (total, covered))
