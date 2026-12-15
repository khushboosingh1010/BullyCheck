from bullycheck.decision import NO_FLAGS, PRIORITY, REVIEW, check_story, decide
from bullycheck.models import ModelResult, NullScorer, parse_claude_reply


class FakeScorer:
    """Stands in for Detoxify/Claude so tests need no network or large models."""

    name = "fake"

    def __init__(self, toxicity=0.0, crisis=False):
        self.result = ModelResult(toxicity=toxicity, crisis=crisis, reason="fake")

    def score(self, text):
        return self.result


def test_clean_story_has_no_flags():
    d = check_story("Kids laughed at my backpack, so I told a teacher and it stopped.")
    assert d.outcome == NO_FLAGS
    assert d.reasons == []


def test_pii_goes_to_review():
    assert check_story("DM me, my email is kid@example.com").outcome == REVIEW


def test_crisis_beats_everything():
    d = check_story("My email is a@b.com and I want to die.")
    assert d.outcome == PRIORITY
    assert any("crisis" in r for r in d.reasons)


def test_quoted_insult_still_reviewed_but_explained():
    d = check_story('They called me "freak" every day.')
    assert d.outcome == REVIEW
    assert "quoted" in d.reasons[0]


def test_model_toxicity_threshold():
    assert check_story("plain words", FakeScorer(0.49)).outcome == NO_FLAGS
    assert check_story("plain words", FakeScorer(0.50)).outcome == REVIEW
    assert check_story("plain words", FakeScorer(0.9), toxicity_threshold=0.95).outcome == NO_FLAGS


def test_model_crisis_flag_gives_priority():
    assert check_story("plain words", FakeScorer(crisis=True)).outcome == PRIORITY


def test_null_scorer_never_flags():
    assert check_story("plain words", NullScorer()).outcome == NO_FLAGS


def test_decide_with_no_flags_and_no_model():
    assert decide([]).outcome == NO_FLAGS


def test_parse_claude_reply_valid():
    r = parse_claude_reply('Sure: {"toxicity": 0.1, "describes_bullying": true, '
                           '"crisis": false, "reason": "victim story"}')
    assert r.toxicity == 0.1 and r.describes_bullying is True and r.crisis is False


def test_parse_claude_reply_fails_safe():
    # Unparseable output must send the story to a human, never silently pass it.
    assert parse_claude_reply("I can't help with that").toxicity == 1.0
    assert parse_claude_reply('{"toxicity": "high"}').toxicity == 1.0


def test_parse_claude_reply_clamps():
    assert parse_claude_reply('{"toxicity": 7}').toxicity == 1.0
