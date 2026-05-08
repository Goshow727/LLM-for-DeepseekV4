import base64
import mimetypes
import os
import requests


def prepare_image(source: str) -> dict:
    if source.startswith("http://") or source.startswith("https://"):
        try:
            resp = requests.head(source, timeout=5)
            resp.raise_for_status()
        except requests.RequestException as e:
            raise ValueError(f"Unreachable image URL '{source}': {e}") from e
        return {"type": "image_url", "image_url": {"url": source}}

    if not os.path.exists(source):
        raise ValueError(f"Image file not found: {source}")

    mime_type, _ = mimetypes.guess_type(source)
    if mime_type is None:
        mime_type = "image/jpeg"

    with open(source, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")

    return {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{data}"}}
