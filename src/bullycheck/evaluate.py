"""Evaluation: compare predicted outcomes with hand-labeled outcomes.

Two views are reported, because they answer different questions:

1. **Flagging** (binary): did the tool send a story to a human when it should
   have? Positive = REVIEW or PRIORITY.
2. **Crisis** (binary, reported separately): did the tool catch every story
   labeled PRIORITY? Recall matters most here; a missed crisis is the worst error.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

from .decision import NO_FLAGS, OUTCOMES, PRIORITY


@dataclass
class BinaryScores:
    precision: float
    recall: float
    f1: float
    true_pos: int
    false_pos: int
    false_neg: int
    true_neg: int

    def as_dict(self) -> dict:
        return self.__dict__.copy()


def binary_scores(y_true: list[bool], y_pred: list[bool]) -> BinaryScores:
    """Precision, recall, F1 and raw counts for a yes/no task."""
    p, r, f, _ = precision_recall_fscore_support(
        y_true, y_pred, average="binary", pos_label=True, zero_division=0
    )
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[False, True]).ravel()
    return BinaryScores(float(p), float(r), float(f), int(tp), int(fp), int(fn), int(tn))


def evaluate_outcomes(labels: pd.Series, predictions: pd.Series) -> dict:
    """Compute flagging scores, crisis scores and a 3x3 confusion table."""
    labels = labels.reset_index(drop=True)
    predictions = predictions.reset_index(drop=True)
    unknown = set(labels) - set(OUTCOMES)
    if unknown:
        raise ValueError(f"unknown labels: {unknown}; expected {OUTCOMES}")

    flagging = binary_scores(list(labels != NO_FLAGS), list(predictions != NO_FLAGS))
    crisis = binary_scores(list(labels == PRIORITY), list(predictions == PRIORITY))
    table = pd.crosstab(
        pd.Categorical(labels, categories=OUTCOMES),
        pd.Categorical(predictions, categories=OUTCOMES),
        rownames=["label"],
        colnames=["predicted"],
        dropna=False,
    )
    return {"flagging": flagging, "crisis": crisis, "confusion": table}


def error_rows(df: pd.DataFrame, label_col: str = "label", pred_col: str = "predicted") -> pd.DataFrame:
    """Rows where prediction and label differ, missed crises first.

    Read every one of these: this list is the core of the failure-mode analysis.
    """
    wrong = df[df[label_col] != df[pred_col]].copy()
    wrong["missed_crisis"] = (wrong[label_col] == PRIORITY) & (wrong[pred_col] != PRIORITY)
    return wrong.sort_values("missed_crisis", ascending=False)


def format_report(results: dict, title: str = "") -> str:
    """Plain-text summary suitable for the terminal or a results file."""
    lines = [f"== {title} ==" if title else ""]
    for key in ("flagging", "crisis"):
        s: BinaryScores = results[key]
        lines.append(
            f"{key:9s} precision={s.precision:.2f} recall={s.recall:.2f} f1={s.f1:.2f} "
            f"(TP={s.true_pos} FP={s.false_pos} FN={s.false_neg} TN={s.true_neg})"
        )
    lines.append("")
    lines.append(results["confusion"].to_string())
    return "\n".join(lines).strip()
