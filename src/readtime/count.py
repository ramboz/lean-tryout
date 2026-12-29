"""Counting words, and how long they take."""
import math
import re

WORDS_PER_MINUTE = 200


def words(text):
    return len(re.findall(r"\d+(?:[.,]\d+)+|\w+(?:['’-]\w+)*", text))


def minutes(text, speed=WORDS_PER_MINUTE):
    """Whole minutes, rounded up. An empty text takes none."""
    return math.ceil(words(text) / speed)
