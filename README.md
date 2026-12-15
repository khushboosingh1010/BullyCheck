# BullyCheck

My final project for PUBH 6854 (Fall 2026). Khushboo Singh.

## What this project is

I am making an anti-bullying app where people can share their bullying stories.
Before a story goes up, someone should check it. Some stories might have a phone
number or address in them, some people might use the app to be mean to others,
and some stories might show that the writer is not safe.

So I made a small Python tool that reads each story and puts it in one of three groups:

| Group | What it means |
|---|---|
| `priority` | The story might have crisis words (like self-harm or wanting to die). A person should look at it first. |
| `review` | The story has personal info (phone, email, address, @username) or mean words. A person should check it. |
| `no_flags` | The tool did not find anything. This does not mean the story is 100% safe. |

The tool never deletes or rejects a story by itself. A person always makes the
final call. This matters because people who were bullied often write down what
the bully said, like *They called me "loser"*. A normal filter would block that
story even though the writer is the victim. My tool marks words that are in
quotes so the reviewer can see that.

**Note:** This is a class project, not a real safety system. It will miss
things. If you or someone you know is in crisis in the US, call or text **988**.

## How it works

```
story -> rules (regex) -> decision -> priority / review / no_flags -> saved in SQLite -> a person reviews it
            + optional model score (Detoxify or Claude)
```

| File | What it does |
|---|---|
| `rules.py` | Uses regex to look for phone numbers, emails, addresses, @usernames, mean words and crisis phrases. It also checks if a word is inside quotes. |
| `models.py` | Optional. Can add a toxicity score from Detoxify or Claude. |
| `decision.py` | Looks at everything found and picks the group. Crisis comes first, then review, then no flags. |
| `evaluate.py` | Compares the tool's answers to my labels and works out precision, recall and F1. |
| `review_db.py` | Saves the stories and the reviewer's approve/reject choice in a SQLite database. |
| `cli.py` | Lets you run everything from the terminal with `bullycheck ...` commands. |

## How to set it up

Download the project and go into the folder:

```bash
git clone <this repo>
cd bullycheck
```

Make a Python environment and install the project:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

If you want to try the Detoxify model too (it is a big download):

```bash
pip install -e ".[detoxify]"
```

To use Claude, you need an API key: `export ANTHROPIC_API_KEY=...`

You can also use conda instead: `conda env create -f environment.yml` and then
`conda activate bullycheck`.

## How to run it

Run the tests (there are 35, they should all pass):

```bash
pytest
```

Check one story:

```bash
bullycheck check 'They called me "loser" in front of everyone.'
```

Get the same results as my report (rules only, 100 stories):

```bash
bullycheck evaluate data/stories.csv --out-dir results
python scripts/category_breakdown.py results/stories_none_predictions.csv --out-dir results
```

Get the Detoxify results (you need to install Detoxify first, see above):

```bash
bullycheck evaluate data/stories.csv --out-dir results --model detoxify
python scripts/category_breakdown.py results/stories_detoxify_predictions.csv --out-dir results
```

Try the review step (you approve or reject flagged stories):

```bash
bullycheck run data/stories.csv --out results/run.csv --db review.db
bullycheck review --db review.db --reviewer khushboo
```

Test on the public Kaggle datasets (see `data/README.md` for how to download them):

```bash
python scripts/eval_public_data.py jigsaw data/raw/jigsaw/train.csv --n 2000 --model detoxify
python scripts/eval_public_data.py cyberbullying data/raw/cyberbullying_tweets.csv --n 2000 --model detoxify
```

## My results (100 labeled stories)

| | Precision | Recall | F1 |
|---|---|---|---|
| Flagging, rules only | 1.00 | 0.63 | 0.78 |
| Flagging, rules + Detoxify | 1.00 | 0.70 | 0.82 |
| Crisis, rules only | 1.00 | 0.59 | 0.74 |
| Crisis, rules + Detoxify | 1.00 | 0.59 | 0.74 |

What I found:
- The tool never flagged a safe story by mistake (no false alarms), with or without Detoxify.
- It caught all 12 stories with personal info.
- It missed 9 out of 22 crisis stories. All 9 were written in an indirect way,
  like "I'm so tired of existing", so none of my keyword phrases matched.
- Adding Detoxify helped with mean posts. It caught 5 of 6 hostile writers
  (the rules alone caught 2). But it did not catch any extra crisis
  stories, because Detoxify only scores toxicity, not whether someone is at risk.
- After looking at the mistakes, I added plurals ("losers", "idiots") to the
  word list in `rules.py` and re-ran everything. The numbers above use the updated list.
- I have not tested Claude yet. The code for it is there.

All the tables, charts and the list of mistakes are in the `results/` folder.

## Data

The main data is 100 short practice stories in `data/stories.csv`. They are
made up, not from real people. I did not use any real app users or data from
kids. `data/labeling_guidelines.md` explains how I decided each label, and
`data/README.md` explains where the public datasets come from.

## AI use

I used AI in this project. Everything is written down in `AI_LOG.md`, including
which AI I used, what the AI made, and what I changed.

## Problems I know about

- Keyword rules can't understand meaning, so they miss crisis stories that don't
  use the exact phrases (like "everyone would be happier if I wasn't around").
- It only matches exact words, so insults not on the list (like "waste of space") are missed.
- If there's an apostrophe inside single quotes ('You're worthless'), the quote check breaks.
- It can't tell when someone names another student.
- The Kaggle data is comments and tweets, not stories. My 100 stories are made
  up with AI help and only labeled by one person (me).
