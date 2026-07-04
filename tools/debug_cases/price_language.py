from __future__ import annotations

import re


PRICE_WORD = r"(?:bid|bidder|quote|quotation|price|offer|amount|cost|total|fee|proposal)"
EXPLICIT_PERCENT_GAP_RE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:%|percent)\s+price\s+gap\b", re.I)
PRICE_PERCENT_CONTEXT_RE = re.compile(
    rf"\b{PRICE_WORD}\b.{{0,80}}\b\d+(?:\.\d+)?\s*(?:%|percent)\s+"
    r"(?:price\s+)?(?:gap|higher|lower|premium|difference|saving|cheaper|more|less)\b"
    rf"|\b\d+(?:\.\d+)?\s*(?:%|percent)\s+"
    r"(?:price\s+)?(?:gap|higher|lower|premium|difference|saving|cheaper|more|less)\b"
    rf".{{0,80}}\b{PRICE_WORD}\b",
    re.I,
)
EXACT_PRICE_MULTIPLIER_RE = re.compile(r"\b\d+(?:\.\d+)?\s*(?:x|times)\b", re.I)
APPROX_RATIO = r"(?:half|twice|double)"
APPROX_PRICE_RATIO_RE = re.compile(
    rf"\b(?:about|roughly|around|nearly|almost|approximately)?\s*{APPROX_RATIO}\b"
    rf".{{0,60}}\b{PRICE_WORD}\b"
    rf"|\b{PRICE_WORD}\b.{{0,60}}\b(?:about|roughly|around|nearly|almost|approximately)?\s*{APPROX_RATIO}\b",
    re.I,
)
PRICE_COMPARISON_WORD_RE = re.compile(r"\b(?:other|another|lower|higher|than|of|against)\b", re.I)


def has_percentage_price_gap(text: object) -> bool:
    for sentence in re.split(r"[.;\n]", str(text)):
        if EXPLICIT_PERCENT_GAP_RE.search(sentence) or PRICE_PERCENT_CONTEXT_RE.search(sentence):
            return True
    return False


def has_exact_price_multiplier(text: object) -> bool:
    return bool(EXACT_PRICE_MULTIPLIER_RE.search(str(text)))


def has_approx_price_ratio(text: object) -> bool:
    for sentence in re.split(r"[.;\n]", str(text)):
        if "%" in sentence:
            continue
        if APPROX_PRICE_RATIO_RE.search(sentence) and PRICE_COMPARISON_WORD_RE.search(sentence):
            return True
    return False
