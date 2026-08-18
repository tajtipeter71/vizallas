"""A hydroinfo.hu vízállás HTML táblák feldolgozása.

Mindkét forrás azonos szerkezetű ``<pre>`` blokkot ad:

    NAP    JAN   FEB   MAR   ...   DEC
      1    340   367   379   ...   310
      ...
     31    397         355   ...   392

Az értékek a **havi fejléc-címke jobb széléhez** igazodnak, ezért az
oszlophatárokat magából a fejlécből származtatjuk – így ugyanaz a kód
kezeli az archív (iso-8859-1) és az aktuális évi (utf-8) oldalt is,
amelyek eltérő térközzel igazítanak.

Hiányzó cella: üres, ``-`` vagy ``...`` (pont) -> ``None``.
Az érték lehet negatív (pl. -50 cm).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


# A <pre> blokk kinyerése
_PRE_RE = re.compile(r"<pre>(.*?)</pre>", re.IGNORECASE | re.DOTALL)
# charset a meta tagből
_CHARSET_RE = re.compile(rb"charset=([\w-]+)", re.IGNORECASE)
# Év a fejlécből: "év:  2002." vagy "ÉV: 2026"
_YEAR_RE = re.compile(r"[ÉEée]V\s*:\s*(\d{4})")
# Nem szám cellának számít (hiányzó mérés)
_MISSING_RE = re.compile(r"^[.\-\s]*$")


@dataclass
class ParsedPage:
    """Egy állomás egy évének feldolgozott táblája."""

    year: int | None = None
    # nap -> 12 havi érték (int vagy None), a január..december sorrendben
    rows: dict[int, list[int | None]] = field(default_factory=dict)
    # opcionális ellenőrző adatok az "ÉVES ..." sorokból
    yearly_min: int | None = None
    yearly_max: int | None = None

    def measurements(self) -> list[tuple[int, int, int]]:
        """(hónap, nap, érték) hármasok a nem-üres cellákból, érvényes dátumokra."""
        out: list[tuple[int, int, int]] = []
        for day, values in self.rows.items():
            for month_idx, value in enumerate(values, start=1):
                if value is None:
                    continue
                if not _valid_date(self.year, month_idx, day):
                    continue
                out.append((month_idx, day, value))
        return out


def _valid_date(year: int | None, month: int, day: int) -> bool:
    if year is None:
        return False
    import datetime

    try:
        datetime.date(year, month, day)
        return True
    except ValueError:
        return False


def decode(raw: bytes) -> str:
    """A meta charset alapján dekódol, hibatűrően (fallback latin-1)."""
    match = _CHARSET_RE.search(raw)
    enc = match.group(1).decode("ascii", "ignore") if match else "latin-1"
    try:
        return raw.decode(enc, errors="replace")
    except (LookupError, UnicodeDecodeError):
        return raw.decode("latin-1", errors="replace")


def _cell(text: str) -> int | None:
    text = text.strip()
    if _MISSING_RE.match(text):
        return None
    try:
        return int(text)
    except ValueError:
        return None


def parse(raw: bytes, fallback_year: int | None = None) -> ParsedPage:
    """Nyers HTML bájtokból ``ParsedPage``.

    ``fallback_year``: ha a fejlécből nem olvasható ki az év, ezt használja.
    """
    text = decode(raw)
    pre = _PRE_RE.search(text)
    body = pre.group(1) if pre else text
    lines = body.split("\n")

    page = ParsedPage()

    # Év
    ymatch = _YEAR_RE.search(body)
    page.year = int(ymatch.group(1)) if ymatch else fallback_year

    # Fejléc: az a sor, amiben szerepel a "NAP" és mögötte 12 hónaposzlop
    header_idx = None
    for i, line in enumerate(lines):
        if re.search(r"\bNAP\b", line) and len(re.findall(r"\S+", line)) >= 13:
            header_idx = i
            break
    if header_idx is None:
        return page  # nem értelmezhető tábla (pl. hiányzó oldal)

    tokens = list(re.finditer(r"\S+", lines[header_idx]))
    # tokens[0] == "NAP", utána 12 hónapcímke; a cella jobb széle = címke vége
    right_edges = [t.end() for t in tokens[1:13]]
    left_edges = [tokens[0].end()] + right_edges[:-1]

    day_re = re.compile(r"^\s*(\d{1,2})\b")
    for line in lines[header_idx + 1:]:
        stripped = line.strip()
        # Min./Átlag/Max./ÉVES ... sorok kihagyása a napi feldolgozásból
        if stripped[:3].lower() in {"min", "max", "atl", "átl", "éve", "eve"}:
            continue
        m = day_re.match(line)
        if not m:
            continue
        day = int(m.group(1))
        if not 1 <= day <= 31:
            continue
        values = [_cell(line[left_edges[j]:right_edges[j]]) for j in range(12)]
        page.rows[day] = values

    # Opcionális éves min/max az ellenőrzéshez
    for line in lines:
        s = line.strip()
        mn = re.search(r"MINIMUM\s*:\s*(-?\d+)", s)
        mx = re.search(r"MAXIMUM\s*:\s*(-?\d+)", s)
        if mn:
            page.yearly_min = int(mn.group(1))
        if mx:
            page.yearly_max = int(mx.group(1))

    return page
