import os
import tempfile
from typing import Optional, Tuple
import requests
from pdfminer.high_level import extract_text


def _download_pdf(url: str) -> str:
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    fd, tmp_path = tempfile.mkstemp(prefix="ril_iar_", suffix=".pdf")
    with os.fdopen(fd, "wb") as f:
        f.write(response.content)
    return tmp_path


def acquire_pdf_text(pdf_path: Optional[str] = None, url: Optional[str] = None) -> Tuple[str, Optional[str]]:
    """
    Acquire text from a local PDF or a URL. Returns (text, tmp_pdf_path_if_downloaded).
    """
    if not pdf_path and not url:
        raise ValueError("Either pdf_path or url must be provided")

    tmp_pdf_path = None
    if url:
        tmp_pdf_path = _download_pdf(url)
        source_pdf = tmp_pdf_path
    else:
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        source_pdf = pdf_path

    text = extract_text(source_pdf)
    return text, tmp_pdf_path