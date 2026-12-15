"""SQLite storage for stories, tool decisions and human review results.

Schema
------
stories(id, text, source, created_at)
decisions(id, story_id -> stories.id, outcome, reasons, model_name, toxicity, created_at)
reviews(id, decision_id -> decisions.id, reviewer, verdict, note, created_at)

``verdict`` is 'approve' or 'reject'. Keeping reviews in their own table means the
tool's decision is never overwritten: you can later measure how often humans
agreed with it.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from .decision import NO_FLAGS, PRIORITY, Decision

SCHEMA = """
CREATE TABLE IF NOT EXISTS stories (
    id          INTEGER PRIMARY KEY,
    text        TEXT NOT NULL,
    source      TEXT,
    created_at  TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS decisions (
    id          INTEGER PRIMARY KEY,
    story_id    INTEGER NOT NULL REFERENCES stories(id),
    outcome     TEXT NOT NULL CHECK (outcome IN ('no_flags', 'review', 'priority')),
    reasons     TEXT,
    model_name  TEXT,
    toxicity    REAL,
    created_at  TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS reviews (
    id           INTEGER PRIMARY KEY,
    decision_id  INTEGER NOT NULL REFERENCES decisions(id),
    reviewer     TEXT NOT NULL,
    verdict      TEXT NOT NULL CHECK (verdict IN ('approve', 'reject')),
    note         TEXT,
    created_at   TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

VERDICTS = ("approve", "reject")


def connect(path: str | Path) -> sqlite3.Connection:
    """Open (and if needed create) the review database."""
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def add_story(conn: sqlite3.Connection, text: str, decision: Decision,
              source: str = "", model_name: str = "none") -> int:
    """Save a story and the tool's decision; return the decision id."""
    with conn:
        cur = conn.execute("INSERT INTO stories (text, source) VALUES (?, ?)", (text, source))
        story_id = cur.lastrowid
        toxicity = decision.model.toxicity if decision.model else None
        cur = conn.execute(
            "INSERT INTO decisions (story_id, outcome, reasons, model_name, toxicity) "
            "VALUES (?, ?, ?, ?, ?)",
            (story_id, decision.outcome, "; ".join(decision.reasons), model_name, toxicity),
        )
    return cur.lastrowid


def pending_reviews(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Flagged decisions with no human review yet, priority first, then oldest."""
    return conn.execute(
        """
        SELECT d.id AS decision_id, d.outcome, d.reasons, s.text
        FROM decisions d
        JOIN stories s ON s.id = d.story_id
        LEFT JOIN reviews r ON r.decision_id = d.id
        WHERE d.outcome != ? AND r.id IS NULL
        ORDER BY (d.outcome = ?) DESC, d.id
        """,
        (NO_FLAGS, PRIORITY),
    ).fetchall()


def record_review(conn: sqlite3.Connection, decision_id: int, reviewer: str,
                  verdict: str, note: str = "") -> int:
    """Store a human verdict ('approve' or 'reject') for a decision."""
    if verdict not in VERDICTS:
        raise ValueError(f"verdict must be one of {VERDICTS}")
    with conn:
        cur = conn.execute(
            "INSERT INTO reviews (decision_id, reviewer, verdict, note) VALUES (?, ?, ?, ?)",
            (decision_id, reviewer, verdict, note),
        )
    return cur.lastrowid


def review_summary(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Count human verdicts by tool outcome (how often reviewers approved flagged stories)."""
    return conn.execute(
        """
        SELECT d.outcome, r.verdict, COUNT(*) AS n
        FROM reviews r JOIN decisions d ON d.id = r.decision_id
        GROUP BY d.outcome, r.verdict
        ORDER BY d.outcome, r.verdict
        """
    ).fetchall()
