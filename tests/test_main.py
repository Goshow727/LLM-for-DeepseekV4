import pytest
from unittest.mock import patch, MagicMock
from main import parse_user_input, build_content


def test_parse_plain_text():
    source, text = parse_user_input("hello world")
    assert source is None
    assert text == "hello world"


def test_parse_local_image_prefix():
    source, text = parse_user_input("image:/path/to/photo.png describe this")
    assert source == "/path/to/photo.png"
    assert text == "describe this"


def test_parse_url_image_prefix():
    source, text = parse_user_input("image:https://example.com/img.png what is this?")
    assert source == "https://example.com/img.png"
    assert text == "what is this?"


def test_parse_image_prefix_no_text():
    source, text = parse_user_input("image:/path/to/photo.png")
    assert source == "/path/to/photo.png"
    assert text == ""


def test_build_content_no_image():
    result = build_content(None, "hello")
    assert result == "hello"


def test_build_content_with_image(tmp_path):
    img = tmp_path / "test.png"
    img.write_bytes(b"\x89PNG fake")
    result = build_content(str(img), "describe this")
    assert isinstance(result, list)
    assert result[0] == {"type": "text", "text": "describe this"}
    assert result[1]["type"] == "image_url"
    assert "data:image/png;base64," in result[1]["image_url"]["url"]


def test_build_content_propagates_value_error():
    with pytest.raises(ValueError):
        build_content("/nonexistent/image.png", "describe this")


def test_parse_image_prefix_empty_source():
    source, text = parse_user_input("image: some text")
    assert source is None
    assert text == "image: some text"
