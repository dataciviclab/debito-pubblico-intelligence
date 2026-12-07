"""
Preprocess OCPI - Osservatorio sul Conto Pubblico Italiano.

Scarica il file Excel delle serie storiche e produce raw_input.csv.
Usage: python preprocess.py raw_input.csv
"""

import csv
import io
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_shared"))
from mef_common import http_get

OCPI_PAGE = "https://osservatoriocpi.unicatt.it/ocpi-servizi-serie-storiche"
USER_AGENT = "Mozilla/5.0"


def _absolute_url(href: str) -> str:
    """Risolve l'href della pagina in URL assoluto percent-encoded.

    Gli href del sito contengono spazi e caratteri accentati
    (``... OCPI - Serie Storiche marzo 2026.xlsx``): il client HTTP li rifiuta
    come URL non validi. ``urljoin`` risolve href relativi, assoluti e
    protocol-relative; ``quote`` codifica solo il path, lasciando intatti gli
    escape già presenti.
    """
    parts = urllib.parse.urlsplit(urllib.parse.urljoin(OCPI_PAGE, href))
    return urllib.parse.urlunsplit(
        (
            parts.scheme,
            parts.netloc,
            urllib.parse.quote(parts.path, safe="/%"),
            parts.query,
            parts.fragment,
        )
    )


def _find_xlsx_url() -> str:
    html = http_get(OCPI_PAGE, timeout=30, user_agent=USER_AGENT).decode(
        "utf-8", "ignore"
    )
    all_links = [m.group(1) for m in re.finditer(r"href=\"([^\"]+)\"", html)]
    links = [link for link in all_links if link.lower().endswith((".xlsx", "xls"))]

    if not links:
        print("[ERRORE] ocpi: nessun link .xlsx trovato")
        sys.exit(1)
    return _absolute_url(links[0])


def main():
    output = sys.argv[1] if len(sys.argv) > 1 else "raw_input.csv"
    import openpyxl

    url = _find_xlsx_url()
    print(f"[ocpi] download {url} ...")
    xlsx_bytes = http_get(url, timeout=120, user_agent=USER_AGENT)
    print(f"[ocpi] scaricato {len(xlsx_bytes)} bytes")
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes), read_only=True, data_only=True)
    ws = wb["serie storiche"]
    rows = list(ws.iter_rows(values_only=True))
    header = rows[1]
    years = [h for h in header[5:] if h is not None]
    series_rows = []
    for r in rows[2:]:
        sid, name, unit = r[1], r[2], r[3]
        if sid is None or name is None:
            continue
        for i, y in enumerate(years):
            val = r[5 + i] if (5 + i) < len(r) else None
            if val is None:
                continue
            try:
                val = float(val)
            except (TypeError, ValueError):
                continue
            series_rows.append(
                {
                    "serie": sid,
                    "nome": name,
                    "unita": unit,
                    "anno": int(y),
                    "valore": val,
                }
            )
    fieldnames = ["serie", "nome", "unita", "anno", "valore"]
    with open(output, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(series_rows)
    n = len({r["serie"] for r in series_rows})
    print(f"[ocpi] OK {output}: {len(series_rows)} celle, {n} serie")


if __name__ == "__main__":
    main()
