import csv
from itertools import product
from pathlib import Path

from combat.model import Hit, Outcome

OUT = Path("results")
EXAMPLE = Hit(12, 5, 16, True)


def cases():
    for args in product(range(31), range(11), range(1, 26), (False, True)):
        yield Hit(*args)


def oracle(hit):
    raw = hit.base + (hit.base if hit.critical else 0)
    if raw <= hit.armor:
        return 0
    if raw >= hit.armor + hit.limit:
        return hit.limit
    return raw - hit.armor


def expected(hit):
    value = oracle(hit)
    return Outcome(value, (value,), (value,))


def save(name, rows):
    OUT.mkdir(exist_ok=True)
    with (OUT / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
