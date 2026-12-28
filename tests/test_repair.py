from dataclasses import FrozenInstanceError
from itertools import permutations

import pytest

from analysis.grid import EXAMPLE, expected
from combat.bus import DEFAULT
from combat.model import Damage, ObserverError, notify
from combat.phased import assemble


def test_example_in_every_registration():
    for order in permutations(DEFAULT):
        assert assemble(order)(EXAMPLE) == expected(EXAMPLE)


def test_reject_missing_and_duplicate():
    for order in [DEFAULT[1:], DEFAULT + (DEFAULT[0],), DEFAULT[1:] + (DEFAULT[-1],)]:
        with pytest.raises(ValueError):
            assemble(order)


def test_immutable_event():
    event = Damage(16)
    with pytest.raises(FrozenInstanceError):
        event.amount = 24


def test_expected_delivery_error_is_visible():
    calls = []

    def offline(event):
        raise ObserverError

    recipients = [("display", offline), ("stats", calls.append)]
    with pytest.raises(ObserverError):
        notify(Damage(16), recipients)
    assert not calls
    assert notify(Damage(16), recipients, isolate=True) == ["display"]
    assert calls == [Damage(16)]


def test_unexpected_error_is_never_swallowed():
    def broken(event):
        raise TypeError

    with pytest.raises(TypeError):
        notify(Damage(16), [("bug", broken)], isolate=True)
