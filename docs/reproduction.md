# Reproduce the seven probes

Use Python 3.13 and uv from the repository root. The model itself has no third-party dependencies. Use normal Python with assertions enabled.

```sh
uv sync --locked
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked pytest -q
uv run --locked python -m analysis.orders
uv run --locked python -m analysis.repair
uv run --locked python -m analysis.charts
git diff --exit-code -- 'results/*.csv'
```

Run the scripts in order. The repair step reads the original order matrix to identify which permutations the three example tests detect. The chart step consumes both runs. CSV files are compared in CI. Fonts and rasterization of the German charts can vary.

[grid.py](../analysis/grid.py) generates every combination of 31 base values, 11 armor values, 25 limits and 2 critical flags. The piecewise oracle doubles by addition, branches on armor and the combined armor-plus-limit boundary, then checks final damage and one-element tuples for both readers. Each hit starts fresh. [orders.py](../analysis/orders.py) compares designs and permutations. [repair.py](../analysis/repair.py) replays the fixed design and probes example choice, failures and an additional strategy.

To inspect the repair directly, compare `git diff baseline-v1 phased-v1 -- combat`. The protocol is tagged `protocol-v1`. No tags are required to run the analysis on main.
