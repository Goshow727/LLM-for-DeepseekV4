import base64
import pytest
import requests
from unittest.mock import patch, MagicMock
from multimodal import prepare_image


def test_local_png_returns_base64_data_url(tmp_path):
    img = tmp_path / "test.png"
    img.write_bytes(b"\x89PNG fake image bytes")
    result = prepare_image(str(img))
    assert result["type"] == "image_url"
    url = result["image_url"]["url"]
    assert url.startswith("data:image/png;base64,")
    # Verify the base64 payload decodes to the original bytes
    payload = url.split(",", 1)[1]
    assert base64.b64decode(payload) == b"\x89PNG fake image bytes"


def test_local_jpeg_uses_correct_mime(tmp_path):
    img = tmp_path / "photo.jpg"
    img.write_bytes(b"fake jpeg")
    result = prepare_image(str(img))
    assert "data:image/jpeg;base64," in result["image_url"]["url"]


def test_local_file_not_found_raises_value_error():
    with pytest.raises(ValueError, match="not found"):
        prepare_image("/nonexistent/image.png")


def test_http_url_passes_through():
    url = "https://example.com/image.png"
    mock_resp = MagicMock()
    mock_resp.raise_for_status.return_value = None
    with patch("multimodal.requests.head", return_value=mock_resp) as mock_head:
        result = prepare_image(url)
    mock_head.assert_called_once_with(url, timeout=5)
    assert result == {"type": "image_url", "image_url": {"url": url}}


def test_http_url_connection_error_raises_value_error():
    url = "https://example.com/bad.png"
    with patch("multimodal.requests.head", side_effect=requests.ConnectionError):
        with pytest.raises(ValueError, match="Unreachable"):
            prepare_image(url)


def test_http_url_404_raises_value_error():
    url = "https://example.com/missing.png"
    mock_resp = MagicMock()
    mock_resp.raise_for_status.side_effect = requests.HTTPError("404")
    with patch("multimodal.requests.head", return_value=mock_resp):
        with pytest.raises(ValueError, match="Unreachable"):
            prepare_image(url)
