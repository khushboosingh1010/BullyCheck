"""Per-category results: how many stories of each type the tool sent to the right outcome.

Reads a predictions file written by `bullycheck evaluate` (it keeps the input's
`category` column) and writes a small table plus a bar chart.

Usage:
    python scripts/category_breakdown.py results/stories_none_predictions.csv --out-dir results
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ORDER = [
    "personal_info",
    "crisis",
    "abusive_words_reported",
    "hostile_writer",
    "names_a_minor",
    "no_concern",
]


def breakdown(pred: pd.DataFrame) -> pd.DataFrame:
    """One row per category: stories, correct outcome count and share."""
    pred = pred.assign(correct=pred["label"] == pred["predicted"])
    table = (
        pred.groupby("category")
        .agg(stories=("id", "size"), correct=("correct", "sum"), expected=("label", "first"))
        .reindex([c for c in ORDER if c in set(pred["category"])])
    )
    table["share_correct"] = (table["correct"] / table["stories"]).round(2)
    return table.reset_index()


def plot(table: pd.DataFrame, path: Path, title: str) -> None:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    labels = [c.replace("_", " ") for c in table["category"]]
    ax.barh(labels, table["share_correct"], color="#5B4B8A")
    for y, (c, n) in enumerate(zip(table["correct"], table["stories"])):
        ax.text(min(c / n, 1) + 0.02, y, f"{c}/{n}", va="center", fontsize=9)
    ax.set_xlim(0, 1.15)
    ax.invert_yaxis()
    ax.set_xlabel("Share of stories given the correct outcome")
    ax.set_title(title)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("predictions")
    p.add_argument("--out-dir", default="results")
    args = p.parse_args()

    pred = pd.read_csv(args.predictions)
    if "category" not in pred.columns:
        raise SystemExit("predictions file has no 'category' column")
    table = breakdown(pred)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stem = Path(args.predictions).stem.replace("_predictions", "")
    table.to_csv(out / f"{stem}_by_category.csv", index=False)
    plot(table, out / f"{stem}_by_category.png", f"Correct outcome by story type ({stem})")
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
