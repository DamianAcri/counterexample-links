# What would count as discovering a rule?

Given a counterexample and the statement it violates, could a program propose a change to the object, determine when the violation survives, and produce a justification that another person can check?

The pilot supplies the change and its sufficient condition. It shows what a successful answer could look like. Both the choice of example and the two reusable placements benefited from looking at the results. All the examples here are development material.

## What a link can tell a reader

Start at T(4,8,14). Remove the last vertex of arm C and the result is T(4,8,13). The path value q drops from 8 to 7. The upper bound inherited by the smaller tree is 7, so this alone leaves two possibilities. A feasible seven-vertex set settles the tie.

Now look at how T(4,8,14) itself was obtained. It follows from T(4,9,14) by cutting B, or from T(5,8,14) by cutting A. In both cases the path value stays at 8. Either parent suffices to prove that the smaller tree violates the inequality. A reviewer can skip a new optimality search.

These examples motivate recording the direction of a link, its hypotheses, the changing reference object, and the evidence for the conclusion. Here the [edge records](../data/leaf_steps.csv) and [vertex sets](../data/leaf_cases.csv) provide a local example. A general representation and its usefulness to reviewers remain open questions.

## What the pilot cannot measure

- **Discovery.** Giving the program a menu that includes deleting a leaf tests whether it can select the operation. A discovery experiment would have to specify what information and primitives the program receives and track any hints about the operation or the sufficient condition.
- **Transfer.** Related shapes can share a proof. A useful evaluation would hold out entire statements and related families, keep isomorphic copies together, and count results per problem. The [window comparison](experiments.md#how-much-does-the-search-window-matter) shows how easily a count of successful links can change.
- **Reliability and cost.** With equal search budgets, how often does a method return a valid implication? How many proposed implications fail independent checking? How much work is needed to find and verify the first useful link? A search that exhausts its budget cannot certify impossibility.
- **Value to a reader.** Do linked examples help a reviewer predict which changes preserve a violation or identify a missing hypothesis? This requires a separate evaluation with people.

## Related work

[MathDB](https://mathdb.com/about) describes a knowledge graph connecting mathematical statements, examples and implications. [House of Graphs](https://arxiv.org/abs/2210.17253) catalogues interesting graphs, including counterexamples. [TxGraffiti](https://arxiv.org/abs/2409.19379) generates conjectures. [Adaptive Monte Carlo search](https://arxiv.org/abs/2306.07956) has been used to refute graph conjectures, with several counterexamples subsequently generalized to families. A literature review would need to compare existing methods for producing and explaining related examples before making a claim of novelty.

This repository contains no automated rule discovery system, held-out benchmark or integration with MathDB. The method, evaluation design and choice of new problems remain open.
