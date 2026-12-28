# Findings and limits

The [study plan](protocol.md) was committed before the implementations. All runs are deterministic. The experiment explores how an ordering guarantee is expressed, how it can be violated and how a test can miss the violation.

## E01 · Same contract, different structures

A, B and correctly wired C each pass all 17,050 inputs. [The alternative wrapper order](../results/baseline.csv) applies the damage cap before armor and gives 9,940 incorrect final amounts. For the canonical hit, capped(armored(critical)) yields 16 while armored(capped(critical)) yields 11. The outer wrapper processes the inner result last.

## E02 · Six calculation orders

There are six permutations of boost, armor and limit. [rules.csv](../results/rules.csv) includes the three intermediate values for the same critical hit in every order. Five orders fail somewhere on the grid. Three orders happen to return 14 for the example, yet their mismatch counts differ. Matching on one example is weaker than matching on the full domain.

## E03 · The value returned to the caller is insufficient

Each relative order of the three writers occurs in twenty of the 120 permutations: choose three of five positions, then arrange the two readers. Exactly one writer order is correct everywhere. Its twenty interleavings give a correct final result. Only the two permutations with both readers at the end also guarantee that each observer always sees the correct value.

A row in [orders.csv](../results/orders.csv) represents one permutation, not one hit. bad_final, bad_display and bad_stats may overlap. incorrect is their union. only_readers counts inputs where final damage was correct and at least one observation was wrong. Each order uses the same grid. The example columns let you inspect one particular hit.

## E04 · Repair

[assemble](../combat/phased.py) validates exactly one registration per rule and reader. It calls the original arithmetic functions in fixed order. Only reader order is taken from registration. The two original mutable read callbacks are replaced by observers that record a frozen Damage event. All 2,046,000 repaired cases match the oracle. We are deliberately removing the caller's power to rearrange the calculation. This does not make the arithmetic commutative.

## E05 · The example is part of the test

![Three individual inputs expose 0, 110 and 118 of 118 faulty registrations](../results/examples.png)

For base 12 without a critical bonus, armor or an active cap, every intermediate value stays 12. Both early reads and incorrect orders are invisible. A critical hit with armor 5 and cap 25 still leaves eight faulty registrations undetected. A cap of 16 makes each step visible. For this input all five wrong rule orders give a wrong final result, and every premature read of the correct sequence differs from 16. This one test cannot prove general correctness. Bugs such as failing to clamp negative damage require other inputs.

## E06 · Observer failure

The display raises a known ObserverError. Immediate propagation prevents a later statistics observer from running. Reversing the two calls allows it to store the event before failure. With explicit isolation, both orders reach statistics once and record the failing recipient. Unrelated exceptions still propagate. This probe uses synthetic collectors and a synchronous publisher. It implements neither retries nor durable storage. The calculation order fix alone does not isolate exceptions.

## E07 · New strike

A new function adds three to the base before mitigation. It uses the same armor and cap wrappers and passes all 8,525 combinations of base, armor and limit. The comparison uses the ordinary-strike oracle with a base shifted by three. We supply the strategy to compose directly. The public CLI still exposes only normal and critical modes.

## Interpretation

An explicit formula is a good starting point for a fixed set of rules. A strategy helps where alternatives really vary. Decorators make order visible at construction time but still allow wrong compositions. Observation is convenient for independent consumers of a finished fact. Asking those consumers to complete the computation creates a hidden protocol. The [companion article](https://werzingerma.github.io/#/software-architecture/1/5) discusses the sources, including the different outcomes of two maintenance experiments. This study has no human participants and tests no claims about comprehension.
