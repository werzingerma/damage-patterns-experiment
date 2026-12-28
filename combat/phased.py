"""D. Reuse C's rules. Validate and assemble once before running any hits."""

from .bus import DEFAULT, READERS, Pending, armor, boost, limit
from .model import Hit, Outcome, publish


def assemble(registration=DEFAULT):
    if len(registration) != len(DEFAULT) or set(registration) != set(DEFAULT):
        raise ValueError("register every rule and reader exactly once")
    readers = tuple(fn.__name__ for fn in registration if fn in READERS)

    # Rule order belongs to the domain. Reader order stays configurable.
    def resolve(hit: Hit) -> Outcome:
        ctx = Pending(hit, hit.base)
        boost(ctx)
        armor(ctx)
        limit(ctx)
        return publish(ctx.amount, readers)

    return resolve
