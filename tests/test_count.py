import pytest

from readtime.count import minutes, words


@pytest.mark.parametrize("text, number", [("", 0), ("one", 1), ("don't stop", 2), ("a well-known fact", 3), ("one, two; three.", 3),
                                          ("about 3.14 or 1,000.5", 4), ("in 2025, 7 left.", 4), ("1,2 and a.b", 4)])
def test_words(text, number):
    assert words(text) == number


@pytest.mark.parametrize("number, expected", [(0, 0), (1, 1), (200, 1), (201, 2)])
def test_minutes_are_rounded_up(number, expected):
    assert minutes("word " * number) == expected
