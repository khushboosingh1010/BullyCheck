"""Model-based scorers: Detoxify and Claude.

Both are optional. Heavy libraries are imported only when a scorer is created,
so the rules, decision logic and tests work without them installed.

Every scorer returns a ``ModelResult`` with the same fields, which lets the
decision step and the evaluation compare them directly.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field


@dataclass
class ModelResult:
    """Output of one model on one story."""

    toxicity: float  # 0-1, higher = more toxic language
    crisis: bool = False  # model thinks the writer may be at risk
    describes_bullying: bool | None = None  # story is *about* bullying (Claude only)
    reason: str = ""
    raw: dict = field(default_factory=dict)


class NullScorer:
    """Scorer that never flags anything. Used for the rules-only baseline."""

    name = "none"

    def score(self, text: str) -> ModelResult:
        return ModelResult(toxicity=0.0, reason="no model")


class DetoxifyScorer:
    """Wraps the open-source Detoxify model (https://github.com/unitaryai/detoxify).

    Detoxify has no crisis category, so ``crisis`` is always False here; crisis
    detection comes from the rules and, optionally, Claude.
    """

    name = "detoxify"

    def __init__(self, variant: str = "original"):
        from detoxify import Detoxify  # imported lazily: large dependency

        self._model = Detoxify(variant)

    def score(self, text: str) -> ModelResult:
        scores = self._model.predict(text)
        scores = {k: float(v) for k, v in scores.items()}
        return ModelResult(toxicity=scores["toxicity"], raw=scores)

    def score_many(self, texts: list[str]) -> list[ModelResult]:
        """Batch version; much faster than calling ``score`` in a loop."""
        scores = self._model.predict(list(texts))
        results = []
        for i in range(len(texts)):
            row = {k: float(v[i]) for k, v in scores.items()}
            results.append(ModelResult(toxicity=row["toxicity"], raw=row))
        return results


CLAUDE_PROMPT = """You are helping moderate an anti-bullying app where people share \
their own experiences of being bullied. Stories often QUOTE or DESCRIBE what a \
bully said; that is allowed and is not toxic on the writer's part.

Read the story and reply with ONLY a JSON object with these keys:
- "toxicity": number from 0 to 1, how hostile or abusive the WRITER is being \
toward someone (not quoted words from a bully)
- "describes_bullying": true if the story describes bullying the writer \
experienced or saw
- "crisis": true if the writer may be at risk of self-harm or suicide
- "reason": one short sentence

Story:
<story>
{story}
</story>"""


class ClaudeScorer:
    """Asks a Claude model to score a story. Needs ANTHROPIC_API_KEY set."""

    name = "claude"

    def __init__(self, model: str | None = None, max_tokens: int = 300):
        import anthropic  # imported lazily: optional dependency

        self._client = anthropic.Anthropic()
        self.model = model or os.environ.get("BULLYCHECK_CLAUDE_MODEL", "claude-sonnet-5-5")
        self.max_tokens = max_tokens

    def score(self, text: str) -> ModelResult:
        msg = self._client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[{"role": "user", "content": CLAUDE_PROMPT.format(story=text)}],
        )
        reply = "".join(block.text for block in msg.content if block.type == "text")
        return parse_claude_reply(reply)


def parse_claude_reply(reply: str) -> ModelResult:
    """Turn Claude's JSON reply into a ModelResult.

    If the reply cannot be parsed, fail *safe*: mark it for human review
    (toxicity 1.0) rather than silently passing the story.
    """
    match = re.search(r"\{.*\}", reply, re.DOTALL)
    try:
        data = json.loads(match.group()) if match else None
    except json.JSONDecodeError:
        data = None
    if not isinstance(data, dict):
        return ModelResult(toxicity=1.0, reason="unparseable model reply", raw={"reply": reply})
    try:
        toxicity = min(max(float(data.get("toxicity", 1.0)), 0.0), 1.0)
    except (TypeError, ValueError):
        toxicity = 1.0
    return ModelResult(
        toxicity=toxicity,
        crisis=bool(data.get("crisis", False)),
        describes_bullying=data.get("describes_bullying"),
        reason=str(data.get("reason", "")),
        raw=data,
    )


def get_scorer(name: str):
    """Create a scorer by name: 'none', 'detoxify' or 'claude'."""
    scorers = {"none": NullScorer, "detoxify": DetoxifyScorer, "claude": ClaudeScorer}
    if name not in scorers:
        raise ValueError(f"unknown model {name!r}; choose from {sorted(scorers)}")
    return scorers[name]()
