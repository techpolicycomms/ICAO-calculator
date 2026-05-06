from __future__ import annotations

import pytest

from icec_engine.cabin_mapping import DEFAULT_MAP, map_letter, map_letters


def test_economy_letters_map_to_y() -> None:
    for letter in ("Y", "B", "M", "H", "K", "L", "Q", "T", "V", "X", "N", "S", "G", "U", "O"):
        assert map_letter(letter).mapped == "Y", letter


def test_business_letters_map_to_c() -> None:
    for letter in ("C", "J", "D", "I", "Z", "R"):
        assert map_letter(letter).mapped == "C", letter


def test_first_letters_map_to_f() -> None:
    for letter in ("F", "A"):
        assert map_letter(letter).mapped == "F", letter


def test_premium_economy_letters_map_to_w() -> None:
    for letter in ("W", "E", "P"):
        assert map_letter(letter).mapped == "W", letter


def test_unknown_letter_returns_unresolved() -> None:
    d = map_letter("Z9")
    assert d.mapped is None
    assert d.source == "unresolved"


def test_overrides_take_precedence() -> None:
    d = map_letter("J", overrides={"J": "F"})
    assert d.mapped == "F"
    assert d.source == "override"


def test_lowercase_normalised() -> None:
    assert map_letter(" j ").mapped == "C"


def test_default_map_only_uses_valid_classes() -> None:
    for v in DEFAULT_MAP.values():
        assert v in ("Y", "W", "C", "F")


def test_map_letters_preserves_order_and_diff_helpers() -> None:
    diff = map_letters(["J", "Y", "ZZ"], overrides={"Y": "W"})
    assert [d.mapped for d in diff.decisions] == ["C", "W", None]
    assert [d.raw for d in diff.unresolved] == ["ZZ"]
    assert [d.raw for d in diff.overridden] == ["Y"]


@pytest.mark.parametrize("bad", ["", None, " "])
def test_empty_inputs_unresolved(bad: object) -> None:
    d = map_letter(bad)  # type: ignore[arg-type]
    assert d.mapped is None
