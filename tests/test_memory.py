import pytest
from memory import Memory


def test_history_starts_empty():
    m = Memory()
    assert m.get_history() == []


def test_add_string_message():
    m = Memory()
    m.add_message("user", "hello")
    history = m.get_history()
    assert len(history) == 1
    assert history[0] == {"role": "user", "content": "hello"}


def test_add_multiple_messages_preserves_order():
    m = Memory()
    m.add_message("user", "hello")
    m.add_message("assistant", "hi there")
    history = m.get_history()
    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"


def test_add_multimodal_content():
    m = Memory()
    content = [
        {"type": "text", "text": "What is this?"},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64,abc"}},
    ]
    m.add_message("user", content)
    assert m.get_history()[0]["content"] == content


def test_get_history_returns_reference_to_same_list():
    m = Memory()
    m.add_message("user", "hello")
    h1 = m.get_history()
    h2 = m.get_history()
    assert h1 is h2
