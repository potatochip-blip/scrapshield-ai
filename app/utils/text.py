import json
import re
from typing import Any


WHITESPACE_RE = re.compile(r"\s+")
HTML_TAG_RE = re.compile(r"<[^>]+>")


def normalize_text(content: str, content_type: str) -> str:
    value = content.strip()

    if "json" in content_type:
        try:
            parsed: Any = json.loads(value)
            value = json.dumps(parsed, sort_keys=True, ensure_ascii=False)
        except json.JSONDecodeError:
            pass

    if "html" in content_type:
        value = HTML_TAG_RE.sub(" ", value)

    value = WHITESPACE_RE.sub(" ", value).strip()
    return value


def safe_preview(text: str, limit: int = 240) -> str:
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "..."
