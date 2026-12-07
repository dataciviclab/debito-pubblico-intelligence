"""Trasporto HTTP di `mef_common` su `lab_connectors.http.HttpClient`.

Protegge il comportamento osservabile condiviso dai 5 dataset MEF:
- i link CSV vengono estratti, deduplicati e ordinati dalla pagina (con anno);
- `download_csv` risolve i path relativi `/export/...` sul sito DT;
- `download_latest_csv` sceglie il file con la data più recente;
- un errore HTTP o di rete diventa un `RuntimeError` con URL e causa.
"""

import sys
from pathlib import Path

import pytest
from lab_connectors.http import HttpResult
from lab_connectors.testing import FakeHttpClient, fake_response

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "datasets" / "_shared"))

import mef_common

pytestmark = pytest.mark.contract

PAGE = "https://www.dt.mef.gov.it/it/debito_pubblico/dati_statistici/composizione_titoli_stato/"
PAGE_2024 = f"{PAGE}?selezione-anno=2024"


def _client_con(fake: FakeHttpClient, monkeypatch) -> FakeHttpClient:
    monkeypatch.setattr(mef_common, "_client", lambda _timeout, user_agent=None: fake)
    return fake


def test_mef_csv_links_estrae_dedup_e_ordina(monkeypatch):
    html = (
        '<a href="/export/b.csv">b</a>'
        '<a href="/export/a.csv">a</a>'
        '<a href="/export/a.csv">a duplicato</a>'
        '<a href="/export/pagina.html">no</a>'
    )
    fake = FakeHttpClient()
    fake.responses[PAGE_2024] = HttpResult(
        response=fake_response(200, text=html), err=None
    )
    _client_con(fake, monkeypatch)

    links = mef_common.mef_csv_links("composizione_titoli_stato", year=2024)

    assert links == ["/export/a.csv", "/export/b.csv"]
    assert fake.requests[0][1] == PAGE_2024


def test_download_csv_risolve_path_relativo(monkeypatch):
    url = "https://www.dt.mef.gov.it/export/dati.csv"
    fake = FakeHttpClient()
    fake.responses[url] = HttpResult(
        response=fake_response(200, text="a;b\n1;2\n"), err=None
    )
    _client_con(fake, monkeypatch)

    data = mef_common.download_csv("/export/dati.csv")

    assert data == b"a;b\n1;2\n"
    assert fake.requests[0][1] == url


def test_download_latest_csv_sceglie_la_data_piu_recente(monkeypatch):
    html = (
        '<a href="/export/debito-al-30-giugno-2025.csv">giu</a>'
        '<a href="/export/debito-al-31-dicembre-2025.csv">dic</a>'
        '<a href="/export/debito-al-31-dicembre-2024.csv">vecchio</a>'
    )
    fake = FakeHttpClient()
    fake.responses[PAGE] = HttpResult(response=fake_response(200, text=html), err=None)
    fake.responses[
        "https://www.dt.mef.gov.it/export/debito-al-31-dicembre-2025.csv"
    ] = HttpResult(response=fake_response(200, text="a;b\n1;2\n"), err=None)
    _client_con(fake, monkeypatch)

    data = mef_common.download_latest_csv("composizione_titoli_stato")

    assert data == b"a;b\n1;2\n"
    requested = [entry[1] for entry in fake.requests]
    assert requested[-1].endswith("debito-al-31-dicembre-2025.csv")


def test_errore_http_diventa_runtime_error(monkeypatch):
    fake = FakeHttpClient()
    fake.responses[PAGE] = HttpResult(response=fake_response(503), err=None)
    _client_con(fake, monkeypatch)

    with pytest.raises(RuntimeError, match="HTTP 503"):
        mef_common.mef_csv_links("composizione_titoli_stato")


def test_errore_di_rete_diventa_runtime_error(monkeypatch):
    fake = FakeHttpClient()
    fake.responses[PAGE] = HttpResult(response=None, err=ConnectionError("reset"))
    _client_con(fake, monkeypatch)

    with pytest.raises(RuntimeError, match="GET .* fallita"):
        mef_common.mef_csv_links("composizione_titoli_stato")


def test_http_get_pubblico_usa_il_client(monkeypatch):
    """`http_get` è il punto unico usato anche dagli script (es. riepilogo)."""
    url = "https://www.dt.mef.gov.it/export/x.csv"
    fake = FakeHttpClient()
    fake.responses[url] = HttpResult(
        response=fake_response(200, text="a;b\n1;2\n"), err=None
    )
    _client_con(fake, monkeypatch)

    assert mef_common.http_get(url) == b"a;b\n1;2\n"


def test_http_get_passa_user_agent_custom(monkeypatch):
    """OCPI/FPI usano lo stesso helper con il proprio UA."""
    url = "https://example.invalid/x.csv"
    fake = FakeHttpClient()
    fake.responses[url] = HttpResult(response=fake_response(200, text="x"), err=None)
    visti: dict = {}

    def fake_client(timeout, user_agent=None):
        visti["timeout"] = timeout
        visti["user_agent"] = user_agent
        return fake

    monkeypatch.setattr(mef_common, "_client", fake_client)

    mef_common.http_get(url, timeout=90, user_agent="DataCivicLab pipeline/1.0")

    assert visti == {"timeout": 90, "user_agent": "DataCivicLab pipeline/1.0"}
