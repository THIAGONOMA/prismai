"""Cascading PDF fetcher: Unpaywall -> PMC -> arXiv -> DOI resolver."""
from __future__ import annotations

import hashlib
import ipaddress
import logging
import re
import socket
from pathlib import Path
from urllib.parse import urlparse

import httpx

from prismai.connectors.pmc import fetch_pmc_pdf_url
from prismai.connectors.unpaywall import fetch_pdf_url

logger = logging.getLogger(__name__)

MAX_PDF_BYTES = 50 * 1024 * 1024  # 50 MB


def _safe_segment(value: str, fallback: str = "item") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", (value or "").strip()).strip("._-")
    if not cleaned:
        cleaned = fallback
    if len(cleaned) > 120:
        digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:12]
        cleaned = f"{cleaned[:100]}_{digest}"
    return cleaned


def safe_storage_path(storage_path: str, review_id: str, record_id: str) -> Path:
    """Resolve a safe PDF path strictly confined within storage_path."""
    base = Path(storage_path).resolve()
    safe_review = _safe_segment(review_id, fallback="default")
    safe_record = _safe_segment(record_id, fallback="unknown")
    dest = (base / safe_review / f"{safe_record}.pdf").resolve()
    if not dest.is_relative_to(base):
        raise ValueError("Invalid storage path traversal attempt")
    return dest


def _is_safe_url(url: str) -> bool:
    """Block non-HTTP(S) schemes and private/loopback/link-local/metadata IPs (SSRF guard)."""
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return False
        host = parsed.hostname
        if host.lower() in ("localhost", "metadata.google.internal"):
            return False
        infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if (
                ip.is_private
                or ip.is_loopback
                or ip.is_link_local
                or ip.is_multicast
                or ip.is_reserved
                or ip.is_unspecified
            ):
                return False
        return True
    except Exception:
        return False


def _arxiv_pdf_url(record: dict) -> str | None:
    """Build arXiv PDF URL from record source/id."""
    source = record.get("source", "")
    ext_id = record.get("id", "")
    if source == "arxiv" or "arxiv.org" in ext_id:
        arxiv_id = ext_id.replace("http://arxiv.org/abs/", "").replace("https://arxiv.org/abs/", "")
        return f"https://arxiv.org/pdf/{arxiv_id}.pdf"
    return None


def _doi_resolver_url(doi: str) -> str:
    return f"https://doi.org/{doi}"


async def _download_pdf(url: str, dest: str, timeout: int = 60) -> bool:
    """Download a PDF from URL to dest path with SSRF and size guards. Returns True on success."""
    if not _is_safe_url(url):
        logger.warning("Blocked unsafe PDF URL: %s", url)
        return False

    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
        try:
            async with client.stream("GET", url) as resp:
                if resp.status_code != 200:
                    return False
                if not _is_safe_url(str(resp.url)):
                    logger.warning("Blocked unsafe redirect target: %s", resp.url)
                    return False
                content_type = resp.headers.get("content-type", "")
                chunks: list[bytes] = []
                total = 0
                async for chunk in resp.aiter_bytes():
                    total += len(chunk)
                    if total > MAX_PDF_BYTES:
                        logger.warning("PDF exceeded max size (%d bytes) from %s", MAX_PDF_BYTES, url)
                        return False
                    chunks.append(chunk)
                payload = b"".join(chunks)
                if "pdf" not in content_type and not payload.startswith(b"%PDF-"):
                    return False
                Path(dest).parent.mkdir(parents=True, exist_ok=True)
                Path(dest).write_bytes(payload)
                return True
        except Exception as e:
            logger.warning("Download failed from %s: %s", url, e)
            return False


async def fetch_pdf(
    record: dict,
    storage_path: str,
    review_id: str = "default",
    timeout: int = 60,
) -> dict:
    """Cascade: Unpaywall -> PMC -> arXiv -> DOI resolver.

    Returns {"path": ..., "source": ..., "error": ...}.
    """
    record_id = record.get("id", "unknown")
    dest = str(safe_storage_path(storage_path, review_id, record_id))
    doi = record.get("doi")

    sources: list[tuple[str, str | None]] = []

    if doi:
        pdf_url = await fetch_pdf_url(doi)
        if pdf_url:
            sources.append(("unpaywall", pdf_url))

        pmc_url = await fetch_pmc_pdf_url(doi)
        if pmc_url:
            sources.append(("pmc", pmc_url))

    arxiv_url = _arxiv_pdf_url(record)
    if arxiv_url:
        sources.append(("arxiv", arxiv_url))

    if doi:
        sources.append(("doi", _doi_resolver_url(doi)))

    for source_name, url in sources:
        if url and await _download_pdf(url, dest, timeout):
            return {"path": dest, "source": source_name, "error": None}

    return {"path": None, "source": None, "error": f"No PDF found for record {record_id}"}
