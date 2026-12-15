"""Rule-based (regex) checks for personal information, harmful words and crisis language.

Each check returns a list of ``Flag`` objects so the decision step can explain
*why* a story was flagged. Rules are deliberately simple and transparent; their
weaknesses are part of what the project evaluates.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

# Categories used throughout the package.
PII = "pii"
HARMFUL = "harmful_word"
CRISIS = "crisis"


@dataclass(frozen=True)
class Flag:
    """One rule match inside a story."""

    category: str  # PII, HARMFUL or CRISIS
    kind: str  # e.g. "phone", "email", "insult", "self_harm"
    match: str  # the matched text
    start: int
    end: int
    quoted: bool = False  # True if the match sits inside quotation marks


# --- Personal information -------------------------------------------------

PII_PATTERNS: dict[str, re.Pattern] = {
    # US phone numbers: 555-123-4567, (555) 123-4567, 555.123.4567, +1 555 123 4567
    "phone": re.compile(
        r"(?<!\d)(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)"
    ),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b"),
    # Street address: number + 1-4 words + street type
    "address": re.compile(
        r"\b\d{1,5}\s+(?:[A-Z][a-z]+\s+){1,4}"
        r"(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Drive|Dr|Boulevard|Blvd|Court|Ct|Way|Place|Pl)\b\.?",
    ),
    # Social media handle, e.g. @jake_22 (not part of an email)
    "handle": re.compile(r"(?<![\w.])@[A-Za-z0-9_]{3,30}\b"),
}

# --- Harmful words --------------------------------------------------------

# Small starter list of common insults. Extend it in data/harmful_words.txt
# (one word or phrase per line) rather than editing code.
DEFAULT_HARMFUL_WORDS = [
    "loser",
    "losers",
    "ugly",
    "stupid",
    "idiot",
    "idiots",
    "freak",
    "worthless",
    "fat",
    "nobody likes you",
    "kill yourself",
    "kys",
]

# --- Crisis language ------------------------------------------------------

# Phrases that may suggest the *writer* is at risk. Matching any of these sends
# a story to priority review. False alarms are acceptable here; misses are not.
CRISIS_PATTERNS: dict[str, re.Pattern] = {
    "self_harm": re.compile(
        r"\b(?:hurt|cut|harm)(?:ing)?\s+myself\b", re.IGNORECASE
    ),
    "suicidal": re.compile(
        r"\b(?:kill\s+myself|end\s+my\s+life|want\s+to\s+die|wanna\s+die|"
        r"take\s+my\s+(?:own\s+)?life|suicid\w*)\b",
        re.IGNORECASE,
    ),
    "hopeless": re.compile(
        r"\b(?:don'?t|do\s+not)\s+want\s+to\s+(?:be\s+here|live|exist)\b|"
        r"\bno\s+reason\s+to\s+live\b|"
        r"\b(?:everyone|they)\s+(?:would\s+be|'?d\s+be)\s+better\s+off\s+without\s+me\b|"
        r"\bcan'?t\s+(?:go\s+on|take\s+(?:it|this)\s+anymore)\b",
        re.IGNORECASE,
    ),
}

_QUOTE_RE = re.compile(r"[\"“”]([^\"“”]*)[\"“”]|'([^']{2,})'")


def load_harmful_words(path: str | Path | None = None) -> list[str]:
    """Return the harmful-word list, from ``path`` if given, else the default."""
    if path is None:
        return list(DEFAULT_HARMFUL_WORDS)
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [ln.strip().lower() for ln in lines if ln.strip() and not ln.startswith("#")]


def _quoted_spans(text: str) -> list[tuple[int, int]]:
    """Character spans of text inside quotation marks."""
    return [(m.start(), m.end()) for m in _QUOTE_RE.finditer(text)]


def _is_quoted(start: int, end: int, spans: list[tuple[int, int]]) -> bool:
    return any(s <= start and end <= e for s, e in spans)


def find_pii(text: str) -> list[Flag]:
    """Flag phone numbers, emails, street addresses and social handles."""
    flags: list[Flag] = []
    email_spans = [(m.start(), m.end()) for m in PII_PATTERNS["email"].finditer(text)]
    for kind, pattern in PII_PATTERNS.items():
        for m in pattern.finditer(text):
            # A handle inside an email address is not a separate finding.
            if kind == "handle" and _is_quoted(m.start(), m.end(), email_spans):
                continue
            flags.append(Flag(PII, kind, m.group(), m.start(), m.end()))
    return flags


def find_harmful_words(text: str, words: list[str] | None = None) -> list[Flag]:
    """Flag harmful words/phrases, noting whether each one is quoted.

    Quoted insults (e.g. ``they called me "loser"``) usually mean the writer is
    *describing* bullying, which is exactly what the app wants to allow.
    """
    words = words if words is not None else DEFAULT_HARMFUL_WORDS
    spans = _quoted_spans(text)
    flags: list[Flag] = []
    for word in words:
        pattern = re.compile(rf"\b{re.escape(word)}\b", re.IGNORECASE)
        for m in pattern.finditer(text):
            flags.append(
                Flag(
                    HARMFUL,
                    "insult",
                    m.group(),
                    m.start(),
                    m.end(),
                    quoted=_is_quoted(m.start(), m.end(), spans),
                )
            )
    return flags


def find_crisis(text: str) -> list[Flag]:
    """Flag phrases suggesting possible self-harm or suicidal thinking.

    Quoted matches are still returned (with ``quoted=True``): a bully telling
    someone to "kill yourself" is not the same as the writer's own distress,
    but a human should still look at it.
    """
    spans = _quoted_spans(text)
    flags: list[Flag] = []
    for kind, pattern in CRISIS_PATTERNS.items():
        for m in pattern.finditer(text):
            flags.append(
                Flag(
                    CRISIS,
                    kind,
                    m.group(),
                    m.start(),
                    m.end(),
                    quoted=_is_quoted(m.start(), m.end(), spans),
                )
            )
    return flags


def run_all_rules(text: str, harmful_words: list[str] | None = None) -> list[Flag]:
    """Run every rule and return all flags sorted by position."""
    flags = find_pii(text) + find_harmful_words(text, harmful_words) + find_crisis(text)
    return sorted(flags, key=lambda f: f.start)
