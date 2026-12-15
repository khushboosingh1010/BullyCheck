"""Command-line interface.

    bullycheck check "story text" [--model detoxify]
    bullycheck run data/stories.csv --out results/predictions.csv [--db review.db]
    bullycheck evaluate data/stories.csv --out-dir results/ [--model detoxify]
    bullycheck review --db review.db --reviewer khushboo
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from . import review_db
from .decision import DEFAULT_TOXICITY_THRESHOLD, check_story, decide
from .evaluate import error_rows, evaluate_outcomes, format_report
from .models import get_scorer
from .rules import load_harmful_words, run_all_rules

CRISIS_NOTE = (
    "If you or someone you know may be in danger, call or text 988 "
    "(US Suicide & Crisis Lifeline)."
)


def predict_frame(df: pd.DataFrame, model: str, words: list[str], threshold: float) -> pd.DataFrame:
    """Add predicted outcome, reasons and toxicity columns to a stories table."""
    scorer = get_scorer(model)
    texts = df["text"].astype(str).tolist()
    if hasattr(scorer, "score_many"):
        model_results = scorer.score_many(texts)
    else:
        model_results = [scorer.score(t) for t in texts]
    decisions = [
        decide(run_all_rules(t, words), m if model != "none" else None, threshold)
        for t, m in zip(texts, model_results)
    ]
    out = df.copy()
    out["predicted"] = [d.outcome for d in decisions]
    out["reasons"] = ["; ".join(d.reasons) for d in decisions]
    out["toxicity"] = [d.model.toxicity if d.model else None for d in decisions]
    out["_decisions"] = decisions
    return out


def save_confusion_plot(table: pd.DataFrame, path: Path, title: str) -> None:
    """Save the 3x3 confusion table as a labeled heatmap PNG."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(4.8, 4))
    ax.imshow(table.values, cmap="Blues")
    ax.set_xticks(range(len(table.columns)), table.columns)
    ax.set_yticks(range(len(table.index)), table.index)
    ax.set_xlabel("Tool prediction")
    ax.set_ylabel("Hand label")
    ax.set_title(title)
    vmax = table.values.max() or 1
    for i in range(table.shape[0]):
        for j in range(table.shape[1]):
            v = table.values[i, j]
            ax.text(j, i, str(v), ha="center", va="center",
                    color="white" if v > vmax / 2 else "black")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def cmd_check(args) -> int:
    scorer = get_scorer(args.model) if args.model != "none" else None
    d = check_story(args.text, scorer, load_harmful_words(args.words), args.threshold)
    print(f"Outcome: {d.outcome}")
    for r in d.reasons:
        print(f"  - {r}")
    if d.outcome == "priority":
        print(CRISIS_NOTE)
    return 0


def cmd_run(args) -> int:
    df = pd.read_csv(args.input)
    out = predict_frame(df, args.model, load_harmful_words(args.words), args.threshold)
    if args.db:
        conn = review_db.connect(args.db)
        for text, d in zip(out["text"], out["_decisions"]):
            review_db.add_story(conn, text, d, source=str(args.input), model_name=args.model)
        print(f"Saved {len(out)} stories to {args.db}")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    out.drop(columns="_decisions").to_csv(args.out, index=False)
    print(out["predicted"].value_counts().to_string())
    print(f"Wrote {args.out}")
    return 0


def cmd_evaluate(args) -> int:
    df = pd.read_csv(args.input)
    if "label" not in df.columns:
        print("Input needs a 'label' column (no_flags / review / priority).", file=sys.stderr)
        return 2
    out = predict_frame(df, args.model, load_harmful_words(args.words), args.threshold)
    results = evaluate_outcomes(out["label"], out["predicted"])
    title = f"{Path(args.input).stem} | model={args.model}"
    report = format_report(results, title)
    print(report)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{Path(args.input).stem}_{args.model}"
    table = out.drop(columns="_decisions")
    table.to_csv(out_dir / f"{stem}_predictions.csv", index=False)
    error_rows(table).to_csv(out_dir / f"{stem}_errors.csv", index=False)
    (out_dir / f"{stem}_report.txt").write_text(report + "\n", encoding="utf-8")
    save_confusion_plot(results["confusion"], out_dir / f"{stem}_confusion.png", title)
    print(f"\nWrote predictions, errors, report and confusion plot to {out_dir}/")
    return 0


def cmd_review(args) -> int:
    conn = review_db.connect(args.db)
    pending = review_db.pending_reviews(conn)
    if not pending:
        print("Nothing to review.")
        return 0
    print(f"{len(pending)} stories waiting. Type a = approve, r = reject, s = skip, q = quit.\n")
    for row in pending:
        print(f"[{row['outcome'].upper()}] decision #{row['decision_id']}")
        print(f"  Reasons: {row['reasons']}")
        print(f"  Story: {row['text']}\n")
        if row["outcome"] == "priority":
            print(f"  ** {CRISIS_NOTE}\n")
        choice = input("  a/r/s/q > ").strip().lower()
        if choice == "q":
            break
        if choice in ("a", "r"):
            note = input("  note (optional) > ").strip()
            verdict = "approve" if choice == "a" else "reject"
            review_db.record_review(conn, row["decision_id"], args.reviewer, verdict, note)
        print()
    for r in review_db.review_summary(conn):
        print(f"{r['outcome']:9s} {r['verdict']:8s} {r['n']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="bullycheck", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="command", required=True)

    def common(sp):
        sp.add_argument("--model", default="none", choices=["none", "detoxify", "claude"],
                        help="model to combine with the rules (default: rules only)")
        sp.add_argument("--threshold", type=float, default=DEFAULT_TOXICITY_THRESHOLD,
                        help="toxicity score that triggers review")
        sp.add_argument("--words", default=None, help="harmful-word list file (one per line)")

    sp = sub.add_parser("check", help="check one story")
    sp.add_argument("text")
    common(sp)
    sp.set_defaults(func=cmd_check)

    sp = sub.add_parser("run", help="check every story in a CSV with a 'text' column")
    sp.add_argument("input")
    sp.add_argument("--out", required=True)
    sp.add_argument("--db", help="also save stories and decisions to this SQLite file")
    common(sp)
    sp.set_defaults(func=cmd_run)

    sp = sub.add_parser("evaluate", help="score predictions against a 'label' column")
    sp.add_argument("input")
    sp.add_argument("--out-dir", default="results")
    common(sp)
    sp.set_defaults(func=cmd_evaluate)

    sp = sub.add_parser("review", help="approve or reject flagged stories")
    sp.add_argument("--db", required=True)
    sp.add_argument("--reviewer", required=True)
    sp.set_defaults(func=cmd_review)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
