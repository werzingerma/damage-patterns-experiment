"""E01–E03. Measure rule errors separately from early reads."""

from itertools import permutations

from combat.bus import DEFAULT, READERS, RULES, dispatch
from combat.composed import armored, capped, composed, critical, normal
from combat.direct import direct

from .grid import EXAMPLE, cases, expected, save


def label(order):
    return " ".join(fn.__name__ for fn in order)


def check_designs(grid):
    swapped = {False: armored(capped(normal)), True: armored(capped(critical))}
    rows = []
    for name, run in [("A", direct), ("B", composed), ("C canonical", dispatch)]:
        errors = sum(run(hit) != want for hit, want in grid)
        assert not errors
        rows.append(dict(design=name, checks=len(grid), mismatches=errors))
    wrong = sum(swapped[h.critical](h) != e.final for h, e in grid)
    rows.append(dict(design="B swapped (final only)", checks=len(grid), mismatches=wrong))
    save("baseline.csv", rows)


def arithmetic(grid):
    rows = []
    for order in permutations(RULES):
        trace = []
        example = dispatch(EXAMPLE, order + READERS, trace)
        bad = sum(dispatch(h, order + READERS).final != e.final for h, e in grid)
        rows.append(
            dict(
                order=label(order),
                wrong_final=bad,
                first=trace[0][1],
                second=trace[1][1],
                final=example.final,
            )
        )
    save("rules.csv", rows)


def measure(order, grid):
    bad_final = bad_display = bad_stats = incorrect = only_readers = 0
    for hit, want in grid:
        actual = dispatch(hit, order)
        bad_final += actual.final != want.final
        bad_display += actual.display != want.display
        bad_stats += actual.stats != want.stats
        incorrect += actual != want
        only_readers += actual.final == want.final and actual != want
    assert incorrect == bad_final + only_readers
    example = dispatch(EXAMPLE, order)
    return dict(
        order=label(order),
        inputs=len(grid),
        bad_final=bad_final,
        bad_display=bad_display,
        bad_stats=bad_stats,
        incorrect=incorrect,
        only_readers=only_readers,
        example_final=example.final,
        example_display=example.display[0],
        example_stats=example.stats[0],
    )


def main():
    grid = [(h, expected(h)) for h in cases()]
    check_designs(grid)
    arithmetic(grid)
    rows = [measure(order, grid) for order in permutations(DEFAULT)]
    save("orders.csv", rows)
    print(
        len(rows) * len(grid),
        "runs;",
        sum(not r["bad_final"] for r in rows),
        "final-only passes;",
        sum(not r["incorrect"] for r in rows),
        "full passes",
    )


if __name__ == "__main__":
    main()
