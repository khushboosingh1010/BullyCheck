"""Evaluate the tool on the two public Kaggle datasets (binary: flagged or not).

These datasets are comments and tweets, not shared stories, so they test the
toxicity side only. See data/README.md for how to download them.

Usage:
    python scripts/eval_public_data.py jigsaw data/raw/jigsaw/train.csv --n 2000 --model detoxify
    python scripts/eval_public_data.py cyberbullying data/raw/cyberbullying_tweets.csv --n 2000 --model detoxify
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from bullycheck.decision import NO_FLAGS
from bullycheck.cli import predict_frame
from bullycheck.evaluate import binary_scores
from bullycheck.rules import load_harmful_words

SEED = 6854  # fixed so the same sample is drawn every run


def load_jigsaw(path: str) -> pd.DataFrame:
    """Jigsaw Toxic Comment train.csv: 'comment_text' and 0/1 'toxic' columns."""
    df = pd.read_csv(path, usecols=["id", "comment_text", "toxic"])
    return pd.DataFrame({"id": df["id"], "text": df["comment_text"], "is_positive": df["toxic"] == 1})


def load_cyberbullying(path: str) -> pd.DataFrame:
    """Cyberbullying tweets: 'tweet_text' and 'cyberbullying_type' columns."""
    df = pd.read_csv(path)
    return pd.DataFrame({
        "id": range(len(df)),
        "text": df["tweet_text"],
        "is_positive": df["cyberbullying_type"] != "not_cyberbullying",
    })


LOADERS = {"jigsaw": load_jigsaw, "cyberbullying": load_cyberbullying}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("dataset", choices=sorted(LOADERS))
    p.add_argument("path")
    p.add_argument("--n", type=int, default=2000, help="stratified sample size (0 = all rows)")
    p.add_argument("--model", default="none", choices=["none", "detoxify", "claude"])
    p.add_argument("--threshold", type=float, default=0.5)
    p.add_argument("--out-dir", default="results")
    args = p.parse_args()

    df = LOADERS[args.dataset](args.path).dropna(subset=["text"])
    if args.n and args.n < len(df):
        # Stratified: keep the original positive/negative ratio.
        frac = args.n / len(df)
        df = pd.concat(
            g.sample(frac=frac, random_state=SEED) for _, g in df.groupby("is_positive")
        )

    out = predict_frame(df, args.model, load_harmful_words(), args.threshold)
    scores = binary_scores(list(out["is_positive"]), list(out["predicted"] != NO_FLAGS))

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{args.dataset}_{args.model}"
    out.drop(columns="_decisions").to_csv(out_dir / f"{stem}_predictions.csv", index=False)
    summary = {"dataset": args.dataset, "model": args.model, "n": len(out),
               "threshold": args.threshold, "seed": SEED, **scores.as_dict()}
    (out_dir / f"{stem}_scores.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
