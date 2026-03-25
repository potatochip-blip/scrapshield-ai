from urllib.parse import urlparse

from app.core.config import get_settings
from app.models.pretrain import DatasetScanRequest
from app.utils.text import normalize_text, safe_preview


def extract_source_domain(source: str) -> str:
    return urlparse(source).netloc.lower().replace("www.", "")


def scan_dataset_payload(payload: DatasetScanRequest) -> dict:
    settings = get_settings()

    content = payload.content[: settings.max_content_chars]
    normalized = normalize_text(content, payload.content_type)

    return {
        "source": payload.source,
        "source_domain": extract_source_domain(payload.source),
        "content_type": payload.content_type,
        "original_content": content,
        "normalized_content": normalized,
        "normalized_preview": safe_preview(normalized),
        "metadata": payload.metadata,
    }
