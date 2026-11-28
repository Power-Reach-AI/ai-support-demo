"""Website crawler and knowledge-base refresh loop for Northstar Workspace.

The crawler intentionally uses only ``httpx`` and the Python standard library.
It extracts readable page text, follows a small number of same-origin links,
and writes a normalized knowledge file that ``chain.py`` indexes into Chroma.
"""

from __future__ import annotations

import asyncio
import hashlib
import ipaddress
import logging
import os
import re
import socket
from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse, urldefrag

import httpx
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

KNOWLEDGE_DIR = Path(__file__).with_name("knowledge")
CRAWLED_KB_FILE = KNOWLEDGE_DIR / "crawled_kb.txt"

DEFAULT_MAX_PAGES = 10
DEFAULT_MAX_DEPTH = 1
REQUEST_TIMEOUT_SECONDS = 10.0
MAX_REDIRECTS = 5
MAX_SITEMAPS = 5
USER_AGENT = "NorthstarWorkspaceCrawler/1.0"

_SKIP_TAGS = {"script", "style", "noscript", "svg"}
_LOOPBACK_HOSTNAMES = {
    "localhost",
    "localhost.localdomain",
    "ip6-localhost",
    "ip6-loopback",
}
_BLOCK_TAGS = {
    "address",
    "article",
    "aside",
    "blockquote",
    "br",
    "button",
    "dd",
    "div",
    "dl",
    "dt",
    "fieldset",
    "figcaption",
    "figure",
    "footer",
    "form",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "header",
    "hr",
    "li",
    "main",
    "nav",
    "ol",
    "p",
    "pre",
    "section",
    "table",
    "td",
    "th",
    "tr",
    "ul",
}
_REDIRECT_STATUSES = {301, 302, 303, 307, 308}
_METADATA_IPS = {
    ipaddress.ip_address("169.254.169.254"),
    ipaddress.ip_address("169.254.170.2"),
    ipaddress.ip_address("fd00:ec2::254"),
}
_SITEMAP_LOC_RE = re.compile(r"<loc[^>]*>\s*(.*?)\s*</loc>", re.IGNORECASE | re.DOTALL)
_SOURCE_URL_RE = re.compile(r"(?m)^Source URL:\s*(.+?)\s*$")

_last_crawl_at: str | None = None
_last_crawl_urls: list[str] = []
_last_pages_crawled = 0
_last_content_hash: str | None = None
_crawl_lock = asyncio.Lock()


class CrawlError(RuntimeError):
    """Raised when a URL cannot be crawled safely."""


@dataclass
class CrawledPage:
    url: str
    title: str
    text: str


@dataclass
class CrawlResult:
    pages_crawled: int
    urls: list[str]
    changed: bool
    content_hash: str
    file: str


def _load_env() -> None:
    """Reload ``.env`` at call time so env changes are picked up without a restart."""
    try:
        # Keep this call-time (rather than module-time) because callers and
        # tests may change CRAWL_* settings while the process is running.
        load_dotenv(override=False)
        load_dotenv(dotenv_path=Path(__file__).with_name(".env"), override=False)
    except Exception:  # pragma: no cover - defensive, dotenv is a soft dependency
        logger.debug("Could not reload .env for crawler settings", exc_info=True)


def _env_flag(name: str, default: bool = False) -> bool:
    _load_env()
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on", "enabled"}


def _env_int(name: str, default: int, minimum: int = 0) -> int:
    _load_env()
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        return max(minimum, int(raw))
    except ValueError:
        return default


def configured_urls() -> list[str]:
    """Return the deduplicated URLs configured through ``CRAWL_URLS``."""
    _load_env()
    raw = os.getenv("CRAWL_URLS", "")
    urls: list[str] = []
    seen: set[str] = set()
    for part in re.split(r"[\s,]+", raw.strip()):
        if part and part not in seen:
            seen.add(part)
            urls.append(part)
    return urls


def _collapse(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def _normalize_url(url: str) -> str | None:
    """Return a normalized http(s) URL, dropping fragments and credentials."""
    if not url or not isinstance(url, str):
        return None
    cleaned, _ = urldefrag(url.strip())
    try:
        parsed = urlparse(cleaned)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError:
        return None
    if parsed.scheme.lower() not in {"http", "https"} or not hostname:
        return None
    host = hostname.lower()
    if ":" in host and not host.startswith("["):
        host = f"[{host}]"
    netloc = host if port is None else f"{host}:{port}"
    path = parsed.path or "/"
    return parsed._replace(
        scheme=parsed.scheme.lower(),
        netloc=netloc,
        path=path,
        params="",
        fragment="",
    ).geturl()


def _origin_key(url: str) -> tuple[str, str, int] | None:
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        port = parsed.port or (443 if parsed.scheme.lower() == "https" else 80)
    except ValueError:
        return None
    if not host:
        return None
    return parsed.scheme.lower(), host, port


def _origin_url(url: str) -> str | None:
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        return None
    return f"{parsed.scheme}://{parsed.netloc}"


def _same_origin(base: str, candidate: str) -> str | None:
    normalized = _normalize_url(urljoin(base, candidate))
    if not normalized:
        return None
    base_key = _origin_key(base)
    candidate_key = _origin_key(normalized)
    if not base_key or base_key != candidate_key:
        return None
    return normalized


def _is_loopback_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    return ip.is_loopback


def _is_loopback_host(host: str) -> bool:
    """Return True for loopback hostnames and literals (localhost, 127.0.0.1, ::1)."""
    candidate = (host or "").strip().strip("[]").split("%", 1)[0].lower()
    if not candidate:
        return False
    if candidate in _LOOPBACK_HOSTNAMES:
        return True
    try:
        return _is_loopback_ip(ipaddress.ip_address(candidate))
    except ValueError:
        return False


def _is_blocked_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address, allow_localhost: bool) -> bool:
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    if ip in _METADATA_IPS:
        return True
    # Loopback/private checks happen before the broader link-local/reserved
    # checks so an explicit localhost opt-in is never shadowed by them.
    if ip.is_loopback or ip.is_private:
        return not allow_localhost
    if ip.is_link_local or ip.is_multicast or ip.is_unspecified or ip.is_reserved:
        return True
    return False


def _resolve_host_ips(host: str, port: int) -> list[ipaddress.IPv4Address | ipaddress.IPv6Address]:
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise CrawlError(f"Could not resolve host {host}: {exc}") from exc
    addresses: list[ipaddress.IPv4Address | ipaddress.IPv6Address] = []
    for info in infos:
        raw_ip = str(info[4][0]).split("%", 1)[0]
        try:
            addresses.append(ipaddress.ip_address(raw_ip))
        except ValueError:
            continue
    return addresses


def _validate_url(url: str, allow_localhost: bool) -> str:
    normalized = _normalize_url(url)
    if not normalized:
        raise CrawlError("Only http and https URLs can be crawled.")
    parsed = urlparse(normalized)
    host = parsed.hostname or ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    # Explicit localhost opt-in is honoured before any SSRF/private rejection.
    if allow_localhost and _is_loopback_host(host):
        return normalized
    if host.lower() in {"localhost", "localhost.localdomain"} and not allow_localhost:
        raise CrawlError(
            "Localhost crawling is disabled. Set CRAWLER_ALLOW_LOCALHOST=true for local demos."
        )
    addresses = _resolve_host_ips(host, port)
    if not addresses:
        raise CrawlError(f"Could not resolve host {host}.")
    if allow_localhost and all(_is_loopback_ip(address) for address in addresses):
        return normalized
    if any(_is_blocked_ip(address, allow_localhost) for address in addresses):
        raise CrawlError(
            f"Blocked private or metadata address for {host}. "
            "Set CRAWLER_ALLOW_LOCALHOST=true only for trusted local demos."
        )
    return normalized


class _PageParser(HTMLParser):
    """Extract readable text, the page title, and same-page link targets."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_stack: list[str] = []
        self._in_head = False
        self._in_title = False
        self._title_parts: list[str] = []
        self._text_parts: list[str] = []
        self.links: list[str] = []

    def _collect_link(self, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name.lower() == "href" and value:
                self.links.append(value)
                break

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if self._skip_stack:
            if tag in _SKIP_TAGS:
                self._skip_stack.append(tag)
            return
        if tag in _SKIP_TAGS:
            self._skip_stack.append(tag)
            return
        # Separate adjacent inline elements too (for example, price and
        # cadence spans in SSR markup) before whitespace is collapsed.
        self._text_parts.append(" ")
        if tag == "a":
            self._collect_link(attrs)
        elif tag == "head":
            self._in_head = True
        elif tag == "title" and self._in_head:
            self._in_title = True

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in _SKIP_TAGS or self._skip_stack:
            return
        self._text_parts.append(" ")
        if tag == "a":
            self._collect_link(attrs)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in _SKIP_TAGS:
            if tag in self._skip_stack:
                self._skip_stack.remove(tag)
            return
        if self._skip_stack:
            return
        if tag == "title":
            self._in_title = False
        elif tag == "head":
            self._in_head = False
            self._in_title = False
        self._text_parts.append(" ")

    def handle_data(self, data: str) -> None:
        if self._skip_stack or not data:
            return
        if self._in_title:
            self._title_parts.append(data)
        else:
            self._text_parts.append(data)

    @property
    def title(self) -> str:
        return _collapse(" ".join(self._title_parts))

    @property
    def text(self) -> str:
        return _collapse(" ".join(self._text_parts))


def _sitemap_locations(xml_text: str) -> list[str]:
    locations: list[str] = []
    for match in _SITEMAP_LOC_RE.findall(xml_text or ""):
        value = match.strip()
        if value.startswith("<![CDATA[") and value.endswith("]]>"):
            value = value[9:-3].strip()
        if value:
            locations.append(unescape(value))
    return locations


def _ipv4_loopback_url(url: str) -> str | None:
    """Return an equivalent URL pinned to ``127.0.0.1`` for loopback hosts."""
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").strip("[]").lower()
        port = parsed.port
    except ValueError:
        return None
    if not _is_loopback_host(host):
        return None
    netloc = "127.0.0.1" if port is None else f"127.0.0.1:{port}"
    return parsed._replace(netloc=netloc).geturl()


async def _request(
    client: httpx.AsyncClient,
    url: str,
    allow_localhost: bool,
) -> httpx.Response:
    """GET a URL, retrying loopback hosts over IPv4 when IPv6 connect fails."""
    try:
        return await client.get(url)
    except httpx.TransportError as exc:
        fallback = _ipv4_loopback_url(url) if allow_localhost else None
        if not fallback or fallback == url:
            raise
        logger.warning(
            "Fetch failed for %s (%s); retrying over IPv4 loopback %s",
            url,
            exc,
            fallback,
        )
        return await client.get(fallback)


async def _fetch(
    client: httpx.AsyncClient,
    url: str,
    allow_localhost: bool,
) -> tuple[str, httpx.Response]:
    """Fetch a URL while validating every redirect target."""
    current = url
    for _ in range(MAX_REDIRECTS + 1):
        current = _validate_url(current, allow_localhost)
        try:
            response = await _request(client, current, allow_localhost)
        except httpx.HTTPError as exc:
            logger.warning("HTTP fetch error for %s: %s", current, exc)
            raise
        if response.status_code in _REDIRECT_STATUSES:
            location = response.headers.get("location")
            if not location:
                raise CrawlError(f"Redirect without a Location header from {current}.")
            current = urljoin(current, location)
            continue
        response.raise_for_status()
        return current, response
    raise CrawlError(f"Too many redirects while fetching {url}.")


async def _discover_sitemap_pages(
    client: httpx.AsyncClient,
    origin: str,
    allow_localhost: bool,
) -> list[str]:
    """Read sitemap.xml (and simple sitemap indexes) for same-origin pages."""
    pending = [f"{origin}/sitemap.xml"]
    seen_sitemaps: set[str] = set()
    pages: list[str] = []
    while pending and len(seen_sitemaps) < MAX_SITEMAPS:
        sitemap_url = pending.pop(0)
        if sitemap_url in seen_sitemaps:
            continue
        seen_sitemaps.add(sitemap_url)
        try:
            final_url, response = await _fetch(client, sitemap_url, allow_localhost)
        except Exception as exc:
            logger.warning("No sitemap available at %s: %s", sitemap_url, exc)
            continue
        content_type = response.headers.get("content-type", "").lower()
        if "xml" not in content_type and not final_url.lower().split("?", 1)[0].endswith(".xml"):
            continue
        for location in _sitemap_locations(response.text):
            absolute = _normalize_url(urljoin(final_url, location))
            if not absolute or not _same_origin(final_url, absolute):
                continue
            if absolute.lower().split("?", 1)[0].endswith(".xml"):
                if absolute not in seen_sitemaps:
                    pending.append(absolute)
            else:
                pages.append(absolute)
    return pages


def _render_pages(pages: Iterable[CrawledPage]) -> str:
    blocks: list[str] = []
    for page in pages:
        header = f"Source URL: {page.url}"
        if page.title:
            header = f"{header}\nTitle: {page.title}"
        blocks.append(f"{header}\n\n{page.text}")
    return "\n\n".join(blocks).strip() + "\n"


def _file_hash(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except FileNotFoundError:
        return ""


def _write_if_changed(content: str) -> tuple[bool, str]:
    new_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
    old_hash = _file_hash(CRAWLED_KB_FILE)
    if new_hash == old_hash:
        return False, new_hash
    CRAWLED_KB_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = CRAWLED_KB_FILE.with_name(CRAWLED_KB_FILE.name + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(CRAWLED_KB_FILE)
    return True, new_hash


def _record_result(result: CrawlResult) -> None:
    global _last_crawl_at, _last_crawl_urls, _last_pages_crawled, _last_content_hash
    if result.pages_crawled == 0:
        return
    _last_crawl_at = datetime.now(timezone.utc).isoformat()
    _last_crawl_urls = list(result.urls)
    _last_pages_crawled = result.pages_crawled
    _last_content_hash = result.content_hash


def get_crawl_status() -> dict[str, Any]:
    """Return the latest crawl metadata, recovering basics from the file."""
    urls = list(_last_crawl_urls)
    last_crawl = _last_crawl_at
    content_hash = _last_content_hash
    if CRAWLED_KB_FILE.exists():
        if not urls:
            try:
                urls = [
                    match.strip()
                    for match in _SOURCE_URL_RE.findall(
                        CRAWLED_KB_FILE.read_text(encoding="utf-8")
                    )
                ]
            except OSError:
                urls = []
        if not last_crawl:
            last_crawl = datetime.fromtimestamp(
                CRAWLED_KB_FILE.stat().st_mtime,
                tz=timezone.utc,
            ).isoformat()
        if not content_hash:
            content_hash = _file_hash(CRAWLED_KB_FILE)
    return {
        "file": str(CRAWLED_KB_FILE),
        "last_crawl": last_crawl,
        "urls": urls,
        "pages_crawled": _last_pages_crawled,
        "content_hash": content_hash,
    }


async def crawl_site(
    urls: Iterable[str] | None = None,
    max_pages: int = DEFAULT_MAX_PAGES,
    max_depth: int = DEFAULT_MAX_DEPTH,
) -> CrawlResult:
    """Crawl configured or supplied URLs and update ``crawled_kb.txt``."""
    try:
        max_pages = int(max_pages)
    except (TypeError, ValueError):
        max_pages = DEFAULT_MAX_PAGES
    try:
        max_depth = int(max_depth)
    except (TypeError, ValueError):
        max_depth = DEFAULT_MAX_DEPTH
    max_pages = max(1, min(max_pages, 100))
    max_depth = max(0, min(max_depth, 3))

    start_urls: list[str] = []
    seen_start: set[str] = set()
    source_urls = urls if urls is not None else configured_urls()
    for raw_url in source_urls:
        normalized = _normalize_url(str(raw_url))
        if normalized and normalized not in seen_start:
            seen_start.add(normalized)
            start_urls.append(normalized)

    if not start_urls:
        return CrawlResult(
            pages_crawled=0,
            urls=[],
            changed=False,
            content_hash=_file_hash(CRAWLED_KB_FILE),
            file=str(CRAWLED_KB_FILE),
        )

    allow_localhost = _env_flag("CRAWLER_ALLOW_LOCALHOST", False)
    if allow_localhost:
        logger.info("CRAWLER_ALLOW_LOCALHOST=true; loopback addresses are permitted.")
    queue: deque[tuple[str, int]] = deque((url, 0) for url in start_urls)
    queued: set[str] = set(start_urls)
    visited: set[str] = set()
    pages: list[CrawledPage] = []

    async with httpx.AsyncClient(
        timeout=httpx.Timeout(REQUEST_TIMEOUT_SECONDS),
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
        follow_redirects=False,
    ) as client:
        for origin in dict.fromkeys(filter(None, (_origin_url(url) for url in start_urls))):
            for sitemap_page in await _discover_sitemap_pages(client, origin, allow_localhost):
                if sitemap_page not in queued:
                    queued.add(sitemap_page)
                    queue.append((sitemap_page, 0))

        while queue and len(pages) < max_pages:
            url, depth = queue.popleft()
            if url in visited:
                continue
            visited.add(url)
            try:
                final_url, response = await _fetch(client, url, allow_localhost)
            except Exception as exc:
                logger.warning("Crawl failed for %s: %s", url, exc)
                continue
            if final_url in visited and final_url != url:
                continue
            visited.add(final_url)
            content_type = response.headers.get("content-type", "").lower()
            if content_type and "html" not in content_type and "xhtml" not in content_type:
                continue
            parser = _PageParser()
            try:
                parser.feed(response.text)
            except Exception as exc:
                logger.warning("Could not parse HTML at %s: %s", final_url, exc)
                continue
            text = parser.text
            if not text:
                logger.warning(
                    "No visible text extracted from %s (content-type=%s, bytes=%s)",
                    final_url,
                    content_type or "unknown",
                    len(response.content),
                )
                continue
            pages.append(CrawledPage(url=final_url, title=parser.title, text=text))
            if depth >= max_depth:
                continue
            for href in parser.links:
                link = _same_origin(final_url, href)
                if link and link not in queued:
                    queued.add(link)
                    queue.append((link, depth + 1))

    if not pages:
        logger.warning(
            "Crawl produced no pages for %s (allow_localhost=%s). "
            "Check that the site is reachable and CRAWLER_ALLOW_LOCALHOST is set for local demos.",
            ", ".join(start_urls),
            allow_localhost,
        )
        return CrawlResult(
            pages_crawled=0,
            urls=[],
            changed=False,
            content_hash=_file_hash(CRAWLED_KB_FILE),
            file=str(CRAWLED_KB_FILE),
        )

    content = _render_pages(pages)
    changed, content_hash = _write_if_changed(content)
    result = CrawlResult(
        pages_crawled=len(pages),
        urls=[page.url for page in pages],
        changed=changed,
        content_hash=content_hash,
        file=str(CRAWLED_KB_FILE),
    )
    _record_result(result)
    logger.info(
        "Crawled %s page(s) into %s (changed=%s)",
        result.pages_crawled,
        CRAWLED_KB_FILE,
        changed,
    )
    return result


async def crawl_and_refresh(
    urls: Iterable[str] | None = None,
    max_pages: int = DEFAULT_MAX_PAGES,
    max_depth: int = DEFAULT_MAX_DEPTH,
    force_refresh: bool = False,
) -> tuple[CrawlResult, int]:
    """Crawl pages and rebuild the Chroma index when the content changed."""
    async with _crawl_lock:
        result = await crawl_site(urls=urls, max_pages=max_pages, max_depth=max_depth)
        from .chain import refresh_knowledge_base

        if result.changed or force_refresh:
            chunks = refresh_knowledge_base()
            if result.changed:
                logger.info("[auto-crawler] Website changed -> knowledge base refreshed")
        else:
            # A stable crawl must not touch the KB file or rebuild/read Chroma.
            chunks = 0
        return result, chunks


async def auto_crawl_loop(
    urls: Iterable[str] | None = None,
    interval: int | None = None,
    on_startup: bool | None = None,
) -> None:
    """Crawl configured URLs on startup and then at a fixed interval."""
    urls = list(urls) if urls is not None else configured_urls()
    if not urls:
        logger.info("CRAWL_URLS is empty; automatic knowledge-base crawling is disabled.")
        return

    if interval is None:
        interval = _env_int("CRAWL_INTERVAL_SECONDS", 3, minimum=0)
    if on_startup is None:
        on_startup = _env_flag("CRAWL_ON_STARTUP", False)
    if on_startup:
        try:
            await crawl_and_refresh(urls=urls)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Startup knowledge-base crawl failed")

    if interval <= 0:
        return

    while True:
        try:
            await asyncio.sleep(interval)
            await crawl_and_refresh(urls=urls)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Scheduled knowledge-base crawl failed")
