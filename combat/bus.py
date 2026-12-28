"""C. Deliberate counterexample: rules and readers share a mutable value."""

from dataclasses import dataclass, field

from .model import Hit, Outcome


@dataclass(slots=True)
class Pending:
    hit: Hit
    amount: int
    display: list[int] = field(default_factory=list)
    stats: list[int] = field(default_factory=list)


def boost(ctx: Pending):
    if ctx.hit.critical:
        ctx.amount *= 2


def armor(ctx: Pending):
    ctx.amount = max(0, ctx.amount - ctx.hit.armor)


def limit(ctx: Pending):
    ctx.amount = min(ctx.amount, ctx.hit.limit)


def display(ctx: Pending):
    ctx.display.append(ctx.amount)


def stats(ctx: Pending):
    ctx.stats.append(ctx.amount)


RULES = (boost, armor, limit)
READERS = (display, stats)
DEFAULT = RULES + READERS
BY_NAME = {fn.__name__: fn for fn in DEFAULT}


def dispatch(hit: Hit, order=DEFAULT, trace=None) -> Outcome:
    ctx = Pending(hit, hit.base)
    for callback in order:
        callback(ctx)
        if trace is not None:
            trace.append((callback.__name__, ctx.amount))
    return Outcome(ctx.amount, tuple(ctx.display), tuple(ctx.stats))
