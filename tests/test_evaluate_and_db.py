import pandas as pd
import pytest

from bullycheck import review_db
from bullycheck.cli import main
from bullycheck.decision import check_story
from bullycheck.evaluate import binary_scores, error_rows, evaluate_outcomes


def test_binary_scores_counts():
    s = binary_scores([True, True, False, False], [True, False, True, False])
    assert (s.true_pos, s.false_neg, s.false_pos, s.true_neg) == (1, 1, 1, 1)
    assert s.precision == 0.5 and s.recall == 0.5


def test_evaluate_outcomes_crisis_separate():
    labels = pd.Series(["priority", "priority", "review", "no_flags"])
    preds = pd.Series(["priority", "review", "review", "no_flags"])
    res = evaluate_outcomes(labels, preds)
    assert res["flagging"].recall == 1.0  # every story needing a human got one
    assert res["crisis"].recall == 0.5  # but one crisis was down-graded
    assert res["confusion"].loc["priority", "review"] == 1


def test_evaluate_rejects_bad_labels():
    with pytest.raises(ValueError):
        evaluate_outcomes(pd.Series(["maybe"]), pd.Series(["review"]))


def test_error_rows_puts_missed_crisis_first():
    df = pd.DataFrame({"label": ["review", "priority"], "predicted": ["no_flags", "review"]})
    assert error_rows(df).iloc[0]["missed_crisis"]


def test_review_db_flow(tmp_path):
    conn = review_db.connect(tmp_path / "r.db")
    review_db.add_story(conn, "nice day", check_story("nice day"))
    d_rev = review_db.add_story(conn, "email a@b.com", check_story("email a@b.com"))
    d_pri = review_db.add_story(conn, "I want to die", check_story("I want to die"))

    pending = review_db.pending_reviews(conn)
    assert [r["decision_id"] for r in pending] == [d_pri, d_rev]  # priority first, no_flags hidden

    review_db.record_review(conn, d_pri, "tester", "approve", "followed up")
    assert [r["decision_id"] for r in review_db.pending_reviews(conn)] == [d_rev]
    with pytest.raises(ValueError):
        review_db.record_review(conn, d_rev, "tester", "maybe")


def test_cli_evaluate_end_to_end(tmp_path, capsys):
    csv = tmp_path / "s.csv"
    pd.DataFrame({
        "id": [1, 2, 3],
        "text": ["fine story", "call 555-123-4567", "I want to die"],
        "label": ["no_flags", "review", "priority"],
    }).to_csv(csv, index=False)
    assert main(["evaluate", str(csv), "--out-dir", str(tmp_path / "out")]) == 0
    assert "crisis" in capsys.readouterr().out
    assert (tmp_path / "out" / "s_none_confusion.png").exists()
    assert (tmp_path / "out" / "s_none_errors.csv").exists()
