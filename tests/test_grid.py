from analysis.grid import cases, expected
from combat.bus import dispatch
from combat.composed import composed
from combat.direct import direct


def test_full_grid():
    count = 0
    for h in cases():
        assert direct(h) == composed(h) == dispatch(h) == expected(h)
        count += 1
    assert count == 17050
