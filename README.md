# Damage · Design patterns and anti-patterns

[![Replay damage experiments](https://github.com/werzingerma/damage-patterns-experiment/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/werzingerma/damage-patterns-experiment/actions/workflows/tests.yml)
[German article](https://werzingerma.github.io/#/software-architecture/1/5) · [Field report](https://werzingerma.github.io/#/software-architecture/1/5/treffer) · [Protocol](docs/protocol.md) · [Evidence and limits](docs/results.md) · [Reproduce](docs/reproduction.md)

**One hit. The player sees 24. The statistics say 16. The final damage test passes.**

Start with 12, double for a critical hit, subtract 5 armor and cap damage at 16. A display that listens too soon sees an intermediate value. Try both orders with Python 3.13 and uv.

```sh
git clone https://github.com/werzingerma/damage-patterns-experiment.git
cd damage-patterns-experiment
uv sync --locked
uv run python -m combat --order boost,display,armor,limit,stats
uv run python -m combat --order boost,armor,limit,display,stats
```

The CLI prints a trace of the deliberately fragile design C. Change `--base`, `--armor`, `--limit` or add `--normal` for a noncritical hit.

## Four designs

| Implementation | What decides the order? |
|---|---|
| [A · Direct](combat/direct.py) | Statements in a single function |
| [B · Strategy and Decorator](combat/composed.py) | The chosen strike and the nesting of two wrappers |
| [C · Mutable event](combat/bus.py) | Registration order of five callbacks, including two readers |
| [D · Separate phases](combat/phased.py) | One explicit calculation, followed by notifications of a frozen value |

![120 registrations grouped by incorrect damage, early readings and correct outcomes](results/orders.png)

Of 120 possible registrations, 20 calculate the correct final damage across all 17,050 inputs. Only two also send the right number to both readers for every input. After the [repair](https://github.com/werzingerma/damage-patterns-experiment/compare/baseline-v1...phased-v1), all 120 registrations satisfy the contract. **The calculation still requires a particular order.** D owns that order instead of inheriting it from the caller.

## Replay the evidence

```sh
uv run --locked pytest -q
uv run --locked python -m analysis.orders
uv run --locked python -m analysis.repair
uv run --locked python -m analysis.charts
git diff --exit-code -- 'results/*.csv'
```

[Baseline and swapped wrappers](results/baseline.csv) · [Rule orders](results/rules.csv) · [All registrations](results/orders.csv) · [After repair](results/repair.csv) · [Example selection](results/examples.csv) · [Observer failures](results/failures.csv) · [Extra strategy](results/strategy.csv)

These permutations are deliberate stress cases in a synthetic model. They do not measure error rates in real games, developer productivity or the general value of a design pattern.
