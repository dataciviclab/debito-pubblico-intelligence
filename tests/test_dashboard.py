"""Smoke test — verifica che tutti i moduli della dashboard siano validi."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.smoke

DASHBOARD = Path(__file__).parent.parent / "dashboard"


@pytest.mark.policy
def test_dashboard_non_legge_clean() -> None:
    """La dashboard legge solo MART: la pagina SQL resta l'unico accesso clean."""
    forbidden = ("query_clean", "load_clean", "render_sql_query", "FROM clean_input")
    files = [DASHBOARD / "sources.py", *sorted((DASHBOARD / "pages").glob("*.py"))]
    for path in files:
        if path.name == "07_SQL.py":
            continue
        text = path.read_text()
        for marker in forbidden:
            assert marker not in text, f"{path.name}: usa {marker}"


@pytest.mark.parametrize(
    "page",
    [
        "01_Panoramica",
        "02_Spread",
        "03_Composizione",
        "04_Scadenze",
        "05_Trend_Storico",
        "06_FPI",
        "07_SQL",
        "08_Costo_Debito",
        "09_Detentori",
    ],
)
def test_page_syntax(page: str) -> None:
    """Verifica che ogni pagina sia syntatticamente valida."""
    source = (DASHBOARD / "pages" / f"{page}.py").read_text()
    ast.parse(source, filename=f"{page}.py")


@pytest.mark.parametrize(
    "page,loader",
    [
        ("02_Spread.py", "load_rendimento_10y"),
        ("05_Trend_Storico.py", "load_serie_storiche"),
        ("06_FPI.py", "load_fabbisogno"),
    ],
)
def test_pagina_con_mart_vuoto_mostra_warning(
    page: str, loader: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Un MART non disponibile produce un warning, non un KeyError."""
    pd = pytest.importorskip("pandas")
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    sys.path.insert(0, str(DASHBOARD))
    import sources

    def empty(*args, **kwargs):
        return pd.DataFrame()

    monkeypatch.setattr(sources, loader, empty)
    if page == "06_FPI.py":
        monkeypatch.setattr(sources, "load_debito_ap", empty)

    at = AppTest.from_file(str(DASHBOARD / "pages" / page), default_timeout=120)
    at.run()

    assert not at.exception, [str(e.value) for e in at.exception]
    assert at.warning, "atteso un warning con MART vuoto"
