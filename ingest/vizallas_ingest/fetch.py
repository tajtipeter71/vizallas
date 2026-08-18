"""Állomás-oldalak letöltése a hydroinfo.hu-ról."""

from __future__ import annotations

import time

import httpx

ARCHIVE_URL = "https://www.hydroinfo.hu/Html/archivum/tb{year}/{file_name}"
CURRENT_URL = "https://www.hydroinfo.hu/Html/hidinfo/AktualisEvesTb/{file_name}"

USER_AGENT = "vizallas-ingest/1.0 (+https://github.com/; hydrology hobby project)"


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


def make_client() -> httpx.Client:
    return httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=httpx.Timeout(20.0),
        follow_redirects=True,
    )
