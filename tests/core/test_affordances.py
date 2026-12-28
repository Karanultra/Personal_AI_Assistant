"""Pure capability vocabulary and query rules. No fabricated window or snapshot IDs."""

from itertools import combinations

import pytest

from perception.affordances import Capability, KNOWN_PATTERNS, _patterns
from perception.fusion import _key


def test_pattern_policy_is_an_intersection_for_every_subset():
    vocabulary = ("Invoke", "Value", "Toggle", "SelectionItem", "Text")
    assert set(vocabulary) == KNOWN_PATTERNS
    subsets = [frozenset(group) for n in range(len(vocabulary) + 1)
               for group in combinations(vocabulary, n)]
    for reported in subsets:
        for allowed in subsets:
            assert _patterns(tuple(reported), allowed) == tuple(sorted(reported & allowed))


def test_unknown_patterns_are_excluded_even_if_requested():
    reported = ("Text", "Text", "Invoke", "Custom", "invoke", "SetValue")
    allowed = frozenset(reported)
    assert _patterns(reported, allowed) == ("Invoke", "Text")
    assert _patterns(reported, frozenset()) == ()


@pytest.mark.parametrize("label,role,pattern,expected", [
    ("  café    MENU ", None, None, True),
    ("Cafe\u0301 menu", "MenuItem", "Invoke", True),
    ("", "MenuItem", None, True),
    ("Menu", None, None, False),
    ("Café menu", "Button", None, False),
    ("Café menu", "MenuItem", "Value", False),
    ("Café menu", "MenuItem", "invoke", False),
])
def test_label_role_and_pattern_filters_are_conjunctive(label, role, pattern, expected):
    description = Capability("Café menu", "MenuItem", ("Invoke",), "uia")
    assert description.matches(_key(label), role, pattern) is expected


def test_text_only_description_never_satisfies_a_native_pattern_query():
    label = "Local text"
    description = Capability(label, "Text", (), "ocr")
    assert description.matches(_key(label), "Text", None)
    for pattern in KNOWN_PATTERNS:
        assert not description.matches(_key(label), "Text", pattern)
    assert label not in repr(description)
