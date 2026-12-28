"""E04–E07. Replay after refactoring, then probe example selection and failures."""

import csv
from itertools import permutations

from combat.bus import DEFAULT, dispatch
from combat.composed import compose
from combat.model import Damage, Hit, ObserverError, notify
from combat.phased import assemble

from .grid import EXAMPLE, OUT, cases, expected, save
from .orders import label


def repair(grid, orders):
    rows = []
    for order in orders:
        resolve = assemble(order)
        errors = sum(resolve(h) != want for h, want in grid)
        rows.append(dict(order=label(order), inputs=len(grid), incorrect=errors))
    save("repair.csv", rows)
    assert not any(row["incorrect"] for row in rows)
    print("Fixed:", len(rows) * len(grid), "runs, all correct")


def examples(orders):
    with (OUT / "orders.csv").open(encoding="utf-8") as f:
        faulty = {r["order"] for r in csv.DictReader(f) if int(r["incorrect"])}
    rows = []
    for h in [Hit(12, 0, 25, False), Hit(12, 5, 25, True), EXAMPLE]:
        answers = {label(o): dispatch(h, o) for o in orders}
        caught = {name for name, value in answers.items() if value != expected(h)}
        assert caught <= faulty
        rows.append(
            dict(
                base=h.base,
                armor=h.armor,
                limit=h.limit,
                critical=h.critical,
                faulty=len(faulty),
                detected=len(caught),
                missed=len(faulty - caught),
            )
        )
    save("examples.csv", rows)


def failures():
    def offline(event):
        raise ObserverError("display offline")

    rows = []
    for order in permutations(("display", "stats")):
        for isolate in (False, True):
            stored = []
            handlers = {"display": offline, "stats": stored.append}
            observers = [(name, handlers[name]) for name in order]
            try:
                failed = notify(Damage(16), observers, isolate=isolate)
                outcome = "recorded " + ",".join(failed)
            except ObserverError:
                outcome = "propagated"
            rows.append(
                dict(
                    order=" ".join(order),
                    isolate=isolate,
                    stats_calls=len(stored),
                    outcome=outcome,
                )
            )
    save("failures.csv", rows)


def substitute(grid):
    def charged(hit):
        return hit.base + 3

    strike = compose(charged)
    selected = [h for h, _ in grid if not h.critical]
    mismatch = 0
    for hit in selected:
        equivalent = Hit(hit.base + 3, hit.armor, hit.limit, False)
        mismatch += strike(hit) != expected(equivalent).final
    assert not mismatch
    save("strategy.csv", [dict(strategy="charged", inputs=len(selected), incorrect=mismatch)])


def main():
    grid = [(h, expected(h)) for h in cases()]
    orders = list(permutations(DEFAULT))
    repair(grid, orders)
    examples(orders)
    failures()
    substitute(grid)


if __name__ == "__main__":
    main()
