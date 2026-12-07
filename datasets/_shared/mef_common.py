"""Utility condivise degli script del repo (MEF, OCPI, Banca d'Italia).

Il trasporto HTTP passa da `lab_connectors.http.HttpClient` (retry, SSL e
proxy condivisi del Lab); qui restano parsing e selezione dei file MEF.
"""

import csv
import io
import re
from pathlib import Path

from lab_connectors.http import HttpClient

MEF_BASE = "https://www.dt.mef.gov.it/it/debito_pubblico/dati_statistici"
USER_AGENT = "Mozilla/5.0"

MONTHS = {
    "gennaio": 1,
    "febbraio": 2,
    "marzo": 3,
    "aprile": 4,
    "maggio": 5,
    "giugno": 6,
    "luglio": 7,
    "agosto": 8,
    "settembre": 9,
    "ottobre": 10,
    "novembre": 11,
    "dicembre": 12,
}


def _client(timeout: int, user_agent: str | None = None) -> HttpClient:
    """Client HTTP del repo: UA browser, retry del Lab (GET idempotente)."""
    return HttpClient(timeout=timeout, user_agent=user_agent or USER_AGENT)


def _get(url: str, timeout: int, *, user_agent: str | None = None) -> bytes:
    """GET con HttpClient; errore esplicito con URL e causa."""
    result = _client(timeout, user_agent=user_agent).get(url)
    response = result.response
    if response is None:
        raise RuntimeError(
            f"GET {url} fallita: {type(result.err).__name__}: {result.err}"
        )
    if response.status_code >= 400:
        raise RuntimeError(f"HTTP {response.status_code} per {url}")
    return response.content


def http_get(url: str, timeout: int = 45, *, user_agent: str | None = None) -> bytes:
    """GET generica per gli script del repo (pagina HTML, CSV o ZIP)."""
    return _get(url, timeout=timeout, user_agent=user_agent)


def mef_csv_links(page_path: str, year: int | None = None) -> list[str]:
    """Scarica la pagina HTML e estrae i link ai CSV.

    Con `year` usa il filtro `?selezione-anno=` del portale DT, che espone
    l'archivio storico (una pagina per anno).
    """
    url = f"{MEF_BASE}/{page_path}/"
    if year is not None:
        url = f"{url}?selezione-anno={year}"
    html = _get(url, timeout=30).decode("utf-8", "ignore")
    pat = re.compile(r'href="([^"]*\.csv)"', re.IGNORECASE)
    return sorted({m.group(1) for m in pat.finditer(html)})


def file_date(base: str):
    """Estrae la data dal nome file MEF. Formati: al-DD-mese-AAAA o DD.MM.AAAA"""
    m = re.search(r"al(\d{1,2})?-?(\d{1,2})-([a-z]+)-(\d{4})", base)
    if m:
        day = m.group(2) or m.group(1)
        month_num = MONTHS.get(m.group(3).lower())
        if month_num:
            return (int(m.group(4)), month_num, int(day))
    m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", base)
    if m:
        return (int(m.group(3)), int(m.group(2)), int(m.group(1)))
    return None


def download_csv(link: str, timeout: int = 60):
    """Scarica un CSV MEF da path relativo ('/export/...') o URL assoluto."""
    url = link if link.startswith("http") else f"https://www.dt.mef.gov.it{link}"
    return _get(url, timeout=timeout)


def download_latest_csv(page_path: str):
    """Scarica l'ultimo CSV dalla pagina MEF e ritorna i bytes."""
    links = mef_csv_links(page_path)
    best, best_key = None, None
    for link in links:
        key = file_date(Path(link).name)
        if key and (best_key is None or key > best_key):
            best_key, best = key, link
    if best is None:
        print(f"[mef] nessun CSV datato su {page_path}")
        return None
    url = f"https://www.dt.mef.gov.it{best}"
    print(f"[mef] download {best} ...")
    data = _get(url, timeout=120)
    print(f"[mef] scaricato {len(data)} bytes")
    return data


def read_mef_csv(data: bytes) -> list[list[str]]:
    """Legge un CSV MEF gestendo encoding latin-1."""
    for enc in ("utf-8", "latin-1"):
        try:
            text = data.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    return list(csv.reader(io.StringIO(text), delimiter=";"))


def parse_amount(s: str):
    """Parsing numero italiano: 1.234,56 -> 1234.56"""
    s = (s or "").strip()
    if not s:
        return None
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def parse_amount_leading(s: str):
    """Numero italiano all'inizio della cella, ignorando le etichette che seguono.

    Il MEF mescola numero e descrizione nella stessa cella: la cedola arriva come
    '0,550  Cedola reale' (BTP Italia / BTP€i) o come '3,250 "step up"' (BTP Valore).
    `parse_amount` su queste stringhe ritorna None.
    """
    s = (s or "").strip()
    if not s:
        return None
    m = re.match(r"(-?\d[\d.]*)(?:,(\d+))?", s)
    if not m:
        return None
    token = f"{m.group(1)},{m.group(2)}" if m.group(2) else m.group(1)
    return parse_amount(token)


def parse_date(s: str):
    """Parsing data GG/MM/AAAA."""
    from datetime import datetime

    s = (s or "").strip()
    if not s:
        return None
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None
