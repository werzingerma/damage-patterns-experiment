from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Hit:
    base: int
    armor: int
    limit: int
    critical: bool


@dataclass(frozen=True, slots=True)
class Damage:
    amount: int


@dataclass(frozen=True, slots=True)
class Outcome:
    final: int
    display: tuple[int, ...]
    stats: tuple[int, ...]


class ObserverError(Exception):
    """A known notification failure, never an arithmetic failure."""


def notify(event: Damage, observers, *, isolate=False):
    failures = []
    for name, receive in observers:
        try:
            receive(event)
        except ObserverError:
            if not isolate:
                raise
            failures.append(name)
    return failures


def publish(amount, readers=("display", "stats")):
    event = Damage(amount)
    log = {"display": [], "stats": []}
    notify(event, [(name, log[name].append) for name in readers])
    return Outcome(
        amount, tuple(e.amount for e in log["display"]), tuple(e.amount for e in log["stats"])
    )
