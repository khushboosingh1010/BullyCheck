"""bullycheck: flag shared bullying stories for human review.

Prototype for PUBH 6854. Not a replacement for trained moderators or crisis
counselors. In the US, call or text 988 (Suicide & Crisis Lifeline).
"""

from .decision import NO_FLAGS, PRIORITY, REVIEW, Decision, check_story, decide
from .rules import Flag, run_all_rules

__all__ = [
    "NO_FLAGS", "REVIEW", "PRIORITY", "Decision", "Flag",
    "check_story", "decide", "run_all_rules",
]
__version__ = "0.1.0"
