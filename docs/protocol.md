# Study plan before implementation

A small deterministic combat model. Input is a tuple of integers and a flag. Apply a normal strike or double the base for a critical hit. Subtract armor, flooring at zero. Finally limit damage per hit. A display and a statistics collector must each receive exactly one copy of the final number. The canonical example is base 12, critical, armor 5, limit 16. The intermediate values are 24, 19, 16.

Cover all 31 base values (0–30), 11 armor values (0–10), 25 limits (1–25) and two modes. This gives 17,050 inputs. The oracle uses piecewise comparisons and does not call production rules. There is no random sampling, state across hits, negative damage, network or game engine.

## Designs and probes

- **A** · A direct formula, followed by notifications. Reference design for fixed rules.
- **B** · Strategy selects the raw strike. Decorators apply armor and limit. Observers receive an immutable result.
- **C** · Five synchronous callbacks share a mutable hit. Three write damage, two read it. Registration order is execution order.
- **D** · Refactor C by making rule order explicit and separating notifications. Keep the same three rule implementations and vary registration order again.

1. Check A, B and canonical C against the oracle. Swap the two decorators to test whether composition alone enforces order.
2. Enumerate the six possible orders of the three arithmetic rules. Count mismatches and record concrete traces.
3. Enumerate all 120 registration orders including the two readers. Count wrong final values separately from wrong readings. An order only passes if all inputs match. Predict more orders will pass a final-only test than the full contract.
4. Replay the same 120 configurations after the repair. Predict that varying the registration order no longer changes any result.
5. Compare single examples to the full input grid. Use the canonical hit, the same hit with a nonbinding limit of 25, and a normal unarmored hit of 12 with limit 25. Measure which faulty orders escape. Do not infer detection of unrelated faults.
6. Inject a failing observer. Compare immediate propagation with handling the known observer failure per recipient. Check both reader orders and record the failure. No promise of durable delivery.
7. Substitute a strike that adds three before mitigation. Check it on the entire base/armor/limit grid without changing the decorator code.

The permutations are stress cases, not equally likely production events. C is intentionally fragile. We are testing an ordering contract, not claiming all observers are harmful. The study does not measure comprehension or development time.
