# Why two deletions work here

## The inequality

Let T be a tree on n vertices. An observer set S works if every pair of distinct vertices outside S has some s in S at equal distance from both. The minimum size of S is eqdim(T). Write U for the unobserved vertices and q(T) for the maximum size of a feasible U. Then eqdim(T) = n − q(T).

The proposed inequality is eqdim(T) ≤ eqdim(Pₙ), with Pₙ the path on **the same number of vertices**. A counterexample therefore has q(T) < q(Pₙ). This is Conjecture 14 in the [preprint](https://arxiv.org/pdf/2107.10805).

## The one-step implication

Let H be T with one leaf removed. Take any feasible U in H. Restore the leaf, put an observer there, and leave all the existing observers in place. Distances among the old vertices are unchanged, so each pair in U still has a witness. Thus

**q(H) ≤ q(T).**

If T violates the bound and q(Pₙ₋₁) = q(Pₙ), then q(H) ≤ q(T) < q(Pₙ₋₁). Every choice of leaf preserves the violation under these hypotheses. This proof works for arbitrary trees. The constant path value is a sufficient condition.

## A concrete seed

T(a,b,c) has one centre and three arms of a, b and c edges. The three lengths, sorted, determine the unlabelled tree. T(5,9,14) has 29 vertices. Direct enumeration gives q = 7. There are 147 feasible sets of size seven and none of size eight. The four reference paths have q values 8, 8, 8 and 7 for orders 29, 28, 27 and 26 respectively.

For the first two deletions the upper bound seven on q is already enough to guarantee a violation. These nine descendants need no individual optimality searches. The existence of a size-seven set in each also gives its exact dimension.

After the third deletion, seven is exactly the path value. The inequality q(H) ≤ 7 still allows q(H) < 7. To settle this, [the table](../data/leaf_cases.csv) gives a feasible seven-vertex U for each of the ten distinct 26-vertex trees. These witnesses prove q(H) ≥ 7. Together the bounds give equality, hence eqdim(H) = eqdim(P₂₆) = 19 in all ten cases.

The number three is specific to this starting tree. For example, the recorded family rooted at T(4,34,45) still violates the bound after three leaf deletions.

## What counts as a deletion?

Remove one **current** terminal vertex at each step. An arm may be shortened twice or three times, since a new endpoint becomes a leaf. The shortest arm starts at five, so none disappears in this example. The three arm lengths stay distinct over these three steps.

Taking one vertex from each of the first two arms yields T(4,8,14) in either order. These are two sequences leading to one shape. Over three steps there are 27 ordered sequences but only ten shapes. The tree T(4,8,13), for instance, occurs six times.

## How to inspect the data

- [leaf_cases.csv](../data/leaf_cases.csv) contains 20 rows. `sequences` counts ordered choices leading to a shape. `violates` is 1 for a strict violation. `unobserved_U` lists a feasible set. Vertex 0 is the centre. Number the remaining vertices consecutively along arm a, then b, then c, going outwards. Labels are local to each row.
- [leaf_steps.csv](../data/leaf_steps.csv) has 30 one-step transitions. Twelve preserve the violation by the lemma. The remaining eighteen end in one of the ten witnessed ties. The same child can have several parents. Edge counts, shape counts and sequence counts answer different questions.
- In the row for T(5,9,14), U is `0 2 7 13 16 22 24`. Vertex 1, for example, is observed and equally far from 0 and 2. The checker verifies every pair, with potentially different observers.

## Why the enumeration suffices

Every tree is bipartite. Vertices of opposite colours have distances of opposite parity to any observer, so every feasible U lies within a single colour. Feasibility is downward closed because adding observers cannot remove witnesses. Existence at k and impossibility at k+1 therefore prove optimality. The [checker](../tools/check_case.py) computes every distance by breadth-first search, builds the possible observer set for each pair, and tests both colour classes.

The checker takes the proposed values of q as hypotheses to verify. In the default mode the search verifies them independently, then cross-checks the archived rows and witnesses. In `--proof-only` mode only the seed and reference paths need exhaustive checks. Both modes use [spiders.csv](../experiments/MathDB_prueba/spiders.csv) for the particular witness labels. The flag describes a shorter computational proof, with no Lean component.

To regenerate the two tables without changing the snapshots, choose an empty directory and run `python3 tools/check_case.py --write-to scratch/rebuilt`.
