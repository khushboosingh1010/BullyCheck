# Data

Raw downloads go in `data/raw/`, which is git-ignored. Nothing here contains
real app users or data from young people.

## 1. Jigsaw Toxic Comment Classification (Kaggle)

- Page: https://www.kaggle.com/c/jigsaw-toxic-comment-classification-challenge/data
- Needs a free Kaggle account; accept the competition rules first.
- Download with the Kaggle CLI (`pip install kaggle`, API token in `~/.kaggle/kaggle.json`):

  ```bash
  kaggle competitions download -c jigsaw-toxic-comment-classification-challenge -p data/raw/jigsaw
  unzip data/raw/jigsaw/jigsaw-toxic-comment-classification-challenge.zip -d data/raw/jigsaw
  unzip data/raw/jigsaw/train.csv.zip -d data/raw/jigsaw
  ```

- File used: `data/raw/jigsaw/train.csv` (columns `id`, `comment_text`, `toxic`, ...).
- License: CC0; the comment text is under Wikipedia's CC-SA-3.0.

## 2. Cyberbullying tweets (Kaggle)

- Page: https://www.kaggle.com/datasets/andrewmvd/cyberbullying-classification
- Expected file: `data/raw/cyberbullying_tweets.csv` with columns
  `tweet_text`, `cyberbullying_type` (`not_cyberbullying` = negative class).
- License: CC BY 4.0.

## 3. Practice stories (main evaluation set)

- `stories.csv`: 100 short synthetic stories. Columns: `id`, `text`, `label`
  (`no_flags` / `review` / `priority`), `category` (story type) and `note`.
- 40 no_flags, 38 review, 22 priority. Labels follow `labeling_guidelines.md`
  and were assigned before the tool was run on the stories.
- The stories and draft labels were generated with AI assistance (Claude Opus 5.5,
  8 Dec 2026; see `AI_LOG.md`) and are reproduced exactly by
  `python scripts/make_stories.py data/stories.csv`.
- `example_stories.csv`: 15 format examples used while developing the code.
  **Not** part of the evaluation.
