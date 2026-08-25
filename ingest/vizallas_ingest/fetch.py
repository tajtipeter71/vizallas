"""Állomás-oldalak letöltése a hydroinfo.hu-ról."""

from __future__ import annotations

import glob
import logging
import os
import ssl
import time

import certifi
import httpx

ARCHIVE_URL = "https://www.hydroinfo.hu/Html/archivum/tb{year}/{file_name}"
CURRENT_URL = "https://www.hydroinfo.hu/Html/hidinfo/AktualisEvesTb/{file_name}"

USER_AGENT = "vizallas-ingest/1.0 (+https://github.com/; hydrology hobby project)"

# A hydroinfo.hu hibás tanúsítványlánccal szolgál ki (nem küldi a köztes CA-t),
# ezért a saját CA-ink (certs/*.pem) pótolják. Lásd a certs mappát.
_CERTS_DIR = os.path.join(os.path.dirname(__file__), "certs")

log = logging.getLogger("vizallas.fetch")


class FetchError(Exception):
    pass


def archive_url(file_name: str, year: int) -> str:
    return ARCHIVE_URL.format(year=year, file_name=file_name)


def current_url(file_name: str) -> str:
    return CURRENT_URL.format(file_name=file_name)


def fetch(client: httpx.Client, url: str, retries: int = 3) -> bytes | None:
    """Letölti az URL-t nyers bájtként. 404 -> None (nincs ilyen év/oldal)."""
    last_exc: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            resp = client.get(url)
            if resp.status_code == 404:
                return None
            resp.raise_for_status()
            return resp.content
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                return None
            last_exc = exc
        except httpx.HTTPError as exc:
            last_exc = exc
        time.sleep(0.5 * attempt)
    raise FetchError(f"Sikertelen letöltés: {url}: {last_exc}")


def _build_ssl_context() -> ssl.SSLContext:
    """Certifi gyökerek + a helyi certs/*.pem köztes CA-k.

    A hozzáadott köztes CA önmagában trust-anchorként elfogadható
    (VERIFY_X509_PARTIAL_CHAIN), így a hydroinfo hibás lánca is hitelesíthető.
    """
    ctx = ssl.create_default_context(cafile=certifi.where())
    loaded = 0
    for path in sorted(glob.glob(os.path.join(_CERTS_DIR, "*.pem"))):
        try:
            ctx.load_verify_locations(cafile=path)
            loaded += 1
        except ssl.SSLError as exc:  # hibás PEM ne állítsa meg a betöltést
            log.warning("Nem sikerült betölteni a CA-t: %s: %s", path, exc)
    if loaded:
        ctx.verify_flags |= ssl.VERIFY_X509_PARTIAL_CHAIN
    return ctx


def make_client() -> httpx.Client:
    # Vészhelyzeti kikapcsoló: INGEST_TLS_VERIFY=false esetén nincs ellenőrzés.
    verify: ssl.SSLContext | bool
    if os.getenv("INGEST_TLS_VERIFY", "true").lower() in {"0", "false", "no"}:
        log.warning("TLS-ellenőrzés KIKAPCSOLVA (INGEST_TLS_VERIFY).")
        verify = False
    else:
        verify = _build_ssl_context()
    return httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=httpx.Timeout(20.0),
        follow_redirects=True,
        verify=verify,
    )
