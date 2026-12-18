# mef_scadenze_isin — note

## Fonte

- MEF — Dipartimento del Tesoro, Scadenze titoli suddivise per anno (`scadenze_titoli_suddivise_anno`, ultimo CSV datato); `preprocess.py` scarica e produce il raw, `data_ref = 2026-10-31`; 474 righe.

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Clean: 474 righe, 12 colonne (`isin`, `tipo`, `emissione`, `scadenza`, `cedola_pct`, `valuta`, `circolante_riv_eur`, `circolante_nom_eur`, `data_ref`, `classe_strumento`, `tipo_famiglia`, `stato`).
- Mart: `mart_scadenze_isin` (474 righe, 12 colonne), `mart_rollover_12m` (38 righe, 8 colonne).

## Grano e chiave

- Clean: chiave `[isin, scadenza]` unica nello snapshot; `not_null`: `[isin, scadenza, classe_strumento, tipo_famiglia, stato]`.
  - `mart_scadenze_isin`: chiave `[isin, scadenza]`, `not_null`: `[isin, scadenza, classe_strumento, tipo_famiglia, stato]`, `min_rows`: 300.
  - `mart_rollover_12m`: chiave `[anno_scadenza, data_ref]`, `not_null`: `[anno_scadenza, data_ref]`, `min_rows`: 5.

## Qualità

- Null nel clean: `cedola_pct` 264.
- Null in `mart_scadenze_isin`: `cedola_pct` 264.

## Cautele

- La chiave è `[isin, scadenza]`, non il solo ISIN: 11 ISIN compaiono più volte (tranche/rimborsi diversi, es. NGEU e SURE). Il preprocess deduplica le tranche per `(isin, scadenza)` tenendo il massimo circolante.
- La colonna "Codice ISIN" della fonte non contiene sempre un ISIN: oltre ai titoli di Stato (`IT` + 10 cifre, GLOBAL/EMTN/EUROBOND) elenca prestiti UE SURE/NGEU; `classe_strumento` (4 valori) e `stato` (`in_circolazione`/`scaduto` rispetto a `data_ref`) rendono espliciti i filtri. Per lo stock in circolazione filtrare `classe_strumento = 'Titoli di Stato' AND stato = 'in_circolazione'`: i prestiti UE non sono titoli di Stato e le scadenze passate servono al rollover realizzato.
- `circolante_riv_eur` è il controvalore rivalutato (per BTP€i include l'inflazione), `circolante_nom_eur` il nominale; `cedola_pct` è NULL su 264 righe (in gran parte BOT zero coupon e famiglie senza cedola pubblicata come Ispa/EMTN).
- `tipo_famiglia` normalizza il simbolo € (byte 0x80) e le famiglie (BOT, BTP, BTP€i, CCTeu, BTP Italia, ...); il raw `tipo` conserva la descrizione della fonte.
- `mart_scadenze_isin` espone tutte le righe (titoli di Stato, prestiti UE, scadute); `mart_rollover_12m` filtra titoli di Stato in circolazione con scadenza ≥ data_ref e calcola per anno di scadenza la quota sul residuo e il flag `in_rollover_12m` (finestra mobile di 365 giorni).
