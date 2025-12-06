from __future__ import annotations

from io import BytesIO

from PIL import Image
from pytesseract import TesseractNotFoundError, image_to_string

from app.core.config import settings


class OCRUnavailable(RuntimeError):
    """Raised when OCR is disabled or Tesseract is missing."""


def extract_text(image_bytes: bytes, lang: str | None = None) -> str:
    if not settings.OCR_ENABLED:
        raise OCRUnavailable("OCR disabled by configuration")

    lang_code = lang or settings.OCR_LANG

    try:
        with Image.open(BytesIO(image_bytes)) as img:
            return image_to_string(img, lang=lang_code)
    except TesseractNotFoundError as exc:
        raise OCRUnavailable("Tesseract binary is not available") from exc
