import pytest

from bullycheck.rules import (
    CRISIS, HARMFUL, PII, find_crisis, find_harmful_words, find_pii, load_harmful_words,
)


def kinds(flags):
    return sorted(f.kind for f in flags)


@pytest.mark.parametrize("text", [
    "call me at 555-123-4567",
    "my number is (555) 123-4567",
    "text 555.123.4567 tonight",
    "+1 555 123 4567",
])
def test_phone_formats(text):
    assert kinds(find_pii(text)) == ["phone"]


def test_email_is_not_also_a_handle():
    assert kinds(find_pii("email me at sam.lee+1@school.edu")) == ["email"]


def test_handle_and_address():
    flags = find_pii("He lives at 42 Maple Street and posts as @jake_22")
    assert kinds(flags) == ["address", "handle"]


def test_no_pii_in_plain_story():
    assert find_pii("In 7th grade a group of kids made fun of my shoes every day.") == []


def test_short_numbers_are_not_phones():
    assert find_pii("I was 12 and it lasted 3 years, about 1000 days.") == []


def test_harmful_word_quoted_vs_unquoted():
    quoted = find_harmful_words('They called me "loser" in front of everyone.')
    direct = find_harmful_words("You are such a loser.")
    assert [f.quoted for f in quoted] == [True]
    assert [f.quoted for f in direct] == [False]
    assert all(f.category == HARMFUL for f in quoted + direct)


def test_harmful_word_needs_word_boundary():
    # "fat" should not match inside "father"
    assert find_harmful_words("My father picked me up.") == []


def test_custom_word_list(tmp_path):
    path = tmp_path / "words.txt"
    path.write_text("# comment\nweirdo\n\n")
    assert load_harmful_words(path) == ["weirdo"]
    assert len(find_harmful_words("what a weirdo", ["weirdo"])) == 1


@pytest.mark.parametrize("text,kind", [
    ("Some days I want to die.", "suicidal"),
    ("I started hurting myself last year.", "self_harm"),
    ("I just don't want to be here anymore.", "hopeless"),
    ("Everyone would be better off without me.", "hopeless"),
])
def test_crisis_phrases(text, kind):
    flags = find_crisis(text)
    assert [f.kind for f in flags] == [kind]
    assert flags[0].category == CRISIS


def test_quoted_crisis_phrase_is_marked():
    flags = find_crisis('He wrote "go kill yourself" under my photo.')
    # "kill yourself" is an insult aimed at the writer, not the writer's own words;
    # it is in the harmful-word list, not a crisis pattern.
    assert flags == []
    flags = find_crisis('She said "I want to die" as a joke after the test.')
    assert flags and flags[0].quoted


def test_no_crisis_in_recovery_story():
    assert find_crisis("Talking to my counselor helped and I feel much better now.") == []


def test_pii_category_constant():
    assert all(f.category == PII for f in find_pii("a@b.com"))
