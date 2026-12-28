"""Build the two report figures from the measured CSV files."""

import csv

from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch

from .grid import OUT

BG = "#101923"
INK = "#e6edf7"
DIM = "#adbed0"
MINT = "#8fe5cb"
RED = "#ffad98"
GOLD = "#ffd18c"


def read(name):
    with (OUT / name).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def orders():
    raw = read("orders.csv")
    fixed = read("repair.csv")
    assert [r["order"] for r in raw] == [r["order"] for r in fixed]
    assert len(raw) == len({r["order"] for r in raw}) == 120
    assert all(int(r["inputs"]) == 17050 for r in raw + fixed)
    assert all(int(r["incorrect"]) == 0 for r in fixed)
    wrong = sum(int(row["bad_final"]) > 0 for row in raw)
    correct = sum(int(row["incorrect"]) == 0 for row in raw)
    stale = len(raw) - wrong - correct
    fig = Figure(figsize=(6, 4.35), facecolor=BG)
    ax = fig.subplots()
    fig.subplots_adjust(left=0.05, right=0.95, top=0.81, bottom=0.39)
    fig.text(0.05, 0.88, "120 Reihenfolgen im Vergleich", color=INK, weight="bold", size=17)
    ax.set(xlim=(0, 20), ylim=(6, 0))
    ax.set_axis_off()
    for i in range(len(raw)):
        row, col = divmod(i, 20)
        color = RED if i < wrong else GOLD if i < wrong + stale else MINT
        ax.add_patch(
            FancyBboxPatch(
                (col + 0.1, row + 0.1),
                0.8,
                0.8,
                boxstyle="round,pad=0,rounding_size=0.16",
                facecolor=color,
                linewidth=0,
            )
        )
    for i, (count, title, color) in enumerate(
        [
            (wrong, "Endwert teils falsch", RED),
            (stale, "Nur Anzeige oder Statistik falsch", GOLD),
            (correct, "Alle drei Werte immer korrekt", MINT),
        ]
    ):
        y = 0.28 - i * 0.105
        fig.text(0.165, y, str(count), color=color, size=16, ha="right", weight="bold")
        fig.text(0.21, y, title, color=INK, size=14)
    fig.savefig(OUT / "orders.png", dpi=180)


def examples():
    fig = Figure(figsize=(6, 3.8), facecolor=BG)
    ax = fig.subplots()
    fig.subplots_adjust(left=0.055, right=0.945, top=0.75, bottom=0.07)
    fig.text(0.055, 0.864, "Erkannte Fehlkonfigurationen", color=INK, weight="bold", size=17)
    data = read("examples.csv")
    ax.set(xlim=(0, 1), ylim=(-0.25, 2.85))
    ax.set_axis_off()
    for i, row in enumerate(data):
        y = 2 - i
        n, total = int(row["detected"]), int(row["faulty"])
        mode = "Kritisch" if row["critical"] == "True" else "Normal"
        label = f"{mode} · Rüstung {row['armor']} · Limit {row['limit']}"
        ax.text(0, y + 0.25, label, color=INK, size=13)
        ax.text(1, y + 0.25, f"{n}/{total}", color=MINT, ha="right", weight="bold", size=14)
        ax.barh(y, 1, height=0.14, color="#304359")
        ax.barh(y, n / total, height=0.14, color=MINT)
    fig.savefig(OUT / "examples.png", dpi=180)


if __name__ == "__main__":
    orders()
    examples()
