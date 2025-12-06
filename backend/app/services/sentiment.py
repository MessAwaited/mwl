from __future__ import annotations

import re
from typing import Literal

POSITIVE_WORDS = {
    "отлично",
    "хорошо",
    "нравится",
    "удобно",
    "чисто",
    "качественно",
    "люблю",
    "классно",
    "приятно",
    "рекомендую",
}

NEGATIVE_WORDS = {
    "плохо",
    "грязно",
    "дорого",
    "ненавижу",
    "ужасно",
    "неудобно",
    "сломано",
    "опасно",
    "шумно",
    "жаль",
}

Label = Literal["positive", "neutral", "negative"]


def normalize_text(text: str) -> list[str]:
    words = re.findall(r"\w+", text.lower())
    return words


def analyze_sentiment(text: str) -> tuple[Label, float, int]:
    words = normalize_text(text)
    if not words:
        return "neutral", 0.0, 0

    positive_hits = sum(word in POSITIVE_WORDS for word in words)
    negative_hits = sum(word in NEGATIVE_WORDS for word in words)

    score = (positive_hits - negative_hits) / max(len(words), 1)

    if score > 0.05:
        return "positive", round(score, 3), 1
    if score < -0.05:
        return "negative", round(score, 3), -1

    return "neutral", round(score, 3), 0
