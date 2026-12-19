"""History behavior can be tested without opening a window."""

from datetime import datetime, timezone

import pytest

from clipnest.clipboard_history import ClipboardHistory


@pytest.mark.parametrize("text", ["", " ", "\n\r\t", "　"])
def test_empty_content_is_ignored(text):
    history = ClipboardHistory()
    assert history.add(text) is None
    assert history.items == ()


def test_newest_first_and_exact_text_and_time_are_preserved():
    history = ClipboardHistory()
    copied_at = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
    first = history.add("first")
    text = "  中文 / Python 🐍\n\tsecond line  "
    second = history.add(text, copied_at=copied_at)
    assert history.items == (second, first)
    assert second.text == text
    assert second.copied_at == copied_at
    assert first.copied_at.tzinfo is not None


def test_only_consecutive_duplicates_are_ignored():
    history = ClipboardHistory()
    history.add("A")
    assert history.add("A") is None
    history.add("B")
    history.add("A")
    assert [entry.text for entry in history.items] == ["A", "B", "A"]


def test_deduplication_does_not_strip_meaningful_whitespace():
    history = ClipboardHistory()
    history.add("A")
    history.add(" A ")
    assert len(history.items) == 2


def test_default_limit_retains_the_latest_100_records():
    history = ClipboardHistory()
    for number in range(130):
        history.add(str(number))
    assert len(history.items) == 100
    assert history.items[0].text == "129"
    assert history.items[-1].text == "30"


def test_pause_and_resume():
    history = ClipboardHistory()
    history.add("before")
    history.paused = True
    assert history.add("private") is None
    history.paused = False
    history.add("after")
    assert [entry.text for entry in history.items] == ["after", "before"]


def test_delete_uses_stable_ids_and_handles_missing_ids():
    history = ClipboardHistory()
    first = history.add("first")
    second = history.add("second")
    assert history.delete(first.id)
    assert not history.delete(first.id)
    assert history.get(first.id) is None
    assert history.get(second.id) == second


def test_clear_allows_the_same_text_again_and_does_not_reuse_ids():
    history = ClipboardHistory()
    first = history.add("repeat")
    history.clear()
    second = history.add("repeat")
    assert history.items == (second,)
    assert second.id != first.id


def test_search_is_case_insensitive_and_searches_full_text():
    history = ClipboardHistory()
    match = history.add("x" * 300 + "\nStraße 中文")
    history.add("unrelated")
    assert history.search("STRASSE") == [match]
    assert history.search("中文") == [match]
    assert history.search("absent") == []
    assert history.search("  ") == list(history.items)


def test_long_text_is_not_truncated_in_storage():
    history = ClipboardHistory()
    text = "long line\n" * 100_000
    entry = history.add(text)
    assert entry.text == text
    assert len(entry.summary) <= 80
    assert entry.summary.endswith("…")
    assert "\n" not in entry.summary


def test_short_multiline_summary_is_one_line():
    entry = ClipboardHistory().add("one\n\t two")
    assert entry.summary == "one two"
    assert entry.text == "one\n\t two"


def test_excerpt_follows_unicode_match_and_keeps_original_spelling():
    text = "ß" * 100 + " first line\r\nStraße 中文 " + "end " * 100
    entry = ClipboardHistory().add(text)
    excerpt = entry.excerpt(" STRASSE ")
    assert "Straße 中文" in excerpt
    assert excerpt.startswith("…") and excerpt.endswith("…")
    assert len(excerpt) <= 80 and "\n" not in excerpt
    assert entry.text == text


@pytest.mark.parametrize("limit", [0, -1])
def test_invalid_limit_is_rejected(limit):
    with pytest.raises(ValueError):
        ClipboardHistory(limit)


@pytest.mark.parametrize("limit", [True, 1.5, "100", None])
def test_non_integer_limit_is_rejected(limit):
    with pytest.raises(TypeError):
        ClipboardHistory(limit)


@pytest.mark.parametrize("value", [None, 42, b"text"])
def test_non_text_is_rejected(value):
    with pytest.raises(TypeError):
        ClipboardHistory().add(value)


def test_each_instance_starts_empty():
    first_session = ClipboardHistory()
    first_session.add("session-only")
    assert ClipboardHistory().items == ()
