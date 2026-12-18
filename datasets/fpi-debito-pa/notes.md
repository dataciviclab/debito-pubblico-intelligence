# fpi_debito_pa — note

## Fonte

- Banca d'Italia — BDS Finanza Pubblica Italia (FPI): ZIP con 9 tavole `TCCE*` normalizzate da `preprocess.py` in formato lungo (`data`, `tavola`, `tavola_nome`, `codice`, `controparte`, `descrizione`, `valore_mln_eur`, `fonte`); copertura 1861-12-31 → 2026-09-30, 115.497 righe.

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Clean: 115497 righe, 8 colonne (`data`, `tavola`, `tavola_nome`, `codice`, `controparte`, `descrizione`, `valore_mln_eur`, `fonte`).
- Mart: `mart_debito_ap` (55234 righe, 7 colonne), `mart_fabbisogno` (5646 righe, 7 colonne), `mart_detentori` (13038 righe, 6 colonne), `mart_variazione_mensile` (1978 righe, 4 colonne), `mart_vita_residua` (4624 righe, 6 colonne), `mart_valuta` (25522 righe, 6 colonne), `mart_liquidita` (11433 righe, 6 colonne).

## Grano e chiave

- Clean: chiave `[data, tavola, codice, controparte, valore_mln_eur]` unica nello snapshot; `not_null`: `[data, tavola, codice, controparte]`.
  - `mart_debito_ap`: chiave `[data, tavola, codice, controparte]`, `not_null`: `[data, tavola, codice, controparte]`, `min_rows`: 10000.
  - `mart_fabbisogno`: chiave `[data, tavola, codice, controparte, valore_mln_eur]`, `not_null`: `[data, tavola, codice, controparte]`, `min_rows`: 1000.
  - `mart_detentori`: chiave `[data, codice]`, `not_null`: `[data, codice]`, `min_rows`: 500.
  - `mart_variazione_mensile`: chiave `[data]`, `not_null`: `[data]`, `min_rows`: 100.
  - `mart_vita_residua`: chiave `[data, codice]`, `not_null`: `[data, codice, unita]`, `min_rows`: 4000.
  - `mart_valuta`: chiave `[data, codice, controparte]`, `not_null`: `[data, codice, controparte]`, `min_rows`: 20000.
  - `mart_liquidita`: chiave `[data, codice, controparte]`, `not_null`: `[data, codice, controparte, natura]`, `min_rows`: 10000.

## Qualità

- Null nel clean: nessuno.
- Null in `mart_variazione_mensile`: `prev` 1, `delta_pct` 1.

## Cautele

- Il clean contiene 9 tavole, 71 codici e 19 controparti: la stessa voce può comparire in più tavole con lo stesso valore (es. S1313.MGD in TCCE0225, TCCE0250 e TCCE0275) — sommare il clean senza filtrare `tavola` triplica il debito. I mart filtrano per tavola.
- Restano 31 gruppi duplicati di fonte su `(data, tavola, codice, controparte)` confinati a TCCE0125 (fine anno, valori diversi): la chiave del clean e di `mart_fabbisogno` include `valore_mln_eur`. Il test `test_duplicati_solo_su_tcce0125` controlla che restino entro 40 casi e solo lì.
- `controparte` non va persa: per i sotto-settori la stessa voce esiste in più versioni (SBI3 totale, S13BI1, ...). `mart_debito_ap` ha chiave `[data, tavola, codice, controparte]`; `mart_fabbisogno` espone ora `controparte` (come clean e `mart_debito_ap`) e ha chiave `[data, tavola, codice, controparte, valore_mln_eur]`; in `mart_detentori` la controparte è invece già dentro `codice`.
- Unità: valori in milioni di euro tranne `mart_vita_residua` dove `unita = anni` per `S13.MGD10` e `mln_eur` per le fasce; non sommare righe con unità diverse. In `mart_vita_residua` le fasce MGD05/06/07 partizionano il debito AP mentre MGD08/09 sono sottoinsiemi a tasso variabile (non sommare alle fasce).
- `mart_variazione_mensile` è la variazione percentuale m/m di S13.MGD (tavola `debito_ap_sottosettori`): prima riga con `prev` e `delta_pct` NULL. `mart_valuta` raggruppa in `dimensione` tre letture non esaustive tra loro (valuta, scadenza, strumento): non sommare dimensioni diverse. `mart_liquidita` distingue `natura` flusso/consistenza e per il totale usa la controparte SBI3.
- Il mart `mart_fabbisogno` viene rigenerato dalla pipeline dopo il merge per pubblicare la nuova colonna `controparte`; lo snapshot GCS pre-merge ne è privo.
