"""Combine rule flags and model scores into one of three outcomes.

Outcome order (most to least urgent):
    PRIORITY  - possible crisis language: a trained person should look first
    REVIEW    - personal info or harmful language: a person decides
    NO_FLAGS  - nothing detected (not a guarantee the story is safe)

A flag never means "reject". A human makes the final call on every flagged story.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .models import ModelResult
from .rules import CRISIS, HARMFUL, PII, Flag, run_all_rules

NO_FLAGS = "no_flags"
REVIEW = "review"
PRIORITY = "priority"
OUTCOMES = (NO_FLAGS, REVIEW, PRIORITY)

DEFAULT_TOXICITY_THRESHOLD = 0.5


@dataclass
class Decision:
    outcome: str
    reasons: list[str] = field(default_factory=list)
    flags: list[Flag] = field(default_factory=list)
    model: ModelResult | None = None


def decide(
    flags: list[Flag],
    model: ModelResult | None = None,
    toxicity_threshold: float = DEFAULT_TOXICITY_THRESHOLD,
) -> Decision:
    """Apply the decision rules to precomputed flags and model output."""
    reasons: list[str] = []

    crisis_flags = [f for f in flags if f.category == CRISIS]
    if crisis_flags:
        for f in crisis_flags:
            note = " (inside quotes)" if f.quoted else ""
            reasons.append(f"crisis rule '{f.kind}': {f.match!r}{note}")
    if model is not None and model.crisis:
        reasons.append(f"model flagged possible crisis: {model.reason}".rstrip(": "))
    if reasons:
        return Decision(PRIORITY, reasons, flags, model)

    for f in flags:
        if f.category == PII:
            reasons.append(f"personal info ({f.kind}): {f.match!r}")
        elif f.category == HARMFUL:
            note = " (quoted, likely describing bullying)" if f.quoted else ""
            reasons.append(f"harmful word: {f.match!r}{note}")
    if model is not None and model.toxicity >= toxicity_threshold:
        reasons.append(f"model toxicity {model.toxicity:.2f} >= {toxicity_threshold}")
    if reasons:
        return Decision(REVIEW, reasons, flags, model)

    return Decision(NO_FLAGS, [], flags, model)


def check_story(
    text: str,
    scorer=None,
    harmful_words: list[str] | None = None,
    toxicity_threshold: float = DEFAULT_TOXICITY_THRESHOLD,
) -> Decision:
    """Run rules (and optionally a model) on one story and return a Decision."""
    flags = run_all_rules(text, harmful_words)
    model = scorer.score(text) if scorer is not None else None
    return decide(flags, model, toxicity_threshold)
