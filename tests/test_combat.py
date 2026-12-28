import pytest

from combat.bus import armor, boost, dispatch, display, limit, stats
from combat.composed import armored, capped, composed, critical
from combat.direct import direct
from combat.model import Hit, Outcome


@pytest.mark.parametrize("run", [direct, composed, dispatch])
@pytest.mark.parametrize(
    "hit,expected",
    [
        (Hit(12, 5, 16, True), 16),
        (Hit(12, 5, 25, True), 19),
        (Hit(12, 5, 16, False), 7),
        (Hit(0, 5, 1, True), 0),
        (Hit(5, 5, 2, False), 0),
        (Hit(30, 0, 25, False), 25),
    ],
)
def test_examples(run, hit, expected):
    assert run(hit) == Outcome(expected, (expected,), (expected,))


def test_display_can_be_wrong_in_isolation():
    hit = Hit(12, 5, 16, True)
    result = dispatch(hit, (boost, display, armor, limit, stats))
    assert result == Outcome(16, (24,), (16,))


def test_wrapper_order():
    hit = Hit(12, 5, 16, True)
    assert capped(armored(critical))(hit) == 16
    assert armored(capped(critical))(hit) == 11
