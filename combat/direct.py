from .model import Hit, Outcome, publish


def direct(hit: Hit) -> Outcome:
    raw = hit.base * 2 if hit.critical else hit.base
    reduced = max(0, raw - hit.armor)
    return publish(min(hit.limit, reduced))
