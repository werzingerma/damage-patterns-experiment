"""B. The strategy and each wrapped operation have the same signature."""

from collections.abc import Callable

from .model import Hit, Outcome, publish

Strike = Callable[[Hit], int]


def normal(hit: Hit) -> int:
    return hit.base


def critical(hit: Hit) -> int:
    return 2 * hit.base


def armored(strike: Strike) -> Strike:
    def apply(hit: Hit) -> int:
        return max(0, strike(hit) - hit.armor)

    return apply


def capped(strike: Strike) -> Strike:
    def apply(hit: Hit) -> int:
        return min(hit.limit, strike(hit))

    return apply


def compose(strike: Strike) -> Strike:
    return capped(armored(strike))


STRIKES = {False: compose(normal), True: compose(critical)}


def composed(hit: Hit) -> Outcome:
    damage = STRIKES[hit.critical](hit)
    return publish(damage)
