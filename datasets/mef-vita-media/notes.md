# mef_vita_media — note

## Fonte

- MEF — Dipartimento del Tesoro, Vita media ponderata dei titoli di Stato (`vita_media_ponderata`, ultimo CSV datato scaricato da `preprocess.py`); 94 righe, mesi 2026-01 → 2026-09.

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Clean: 94 righe, 3 colonne (`mese`, `tipologia`, `vita_media_mesi`).
- Mart: `mart_vita_media` (94 righe, 3 colonne).

## Grano e chiave

- Clean: chiave `[mese, tipologia]` unica nello snapshot; `not_null`: `[mese, tipologia]`.
  - `mart_vita_media`: chiave `[mese, tipologia]`, `not_null`: `[mese, tipologia]`, `min_rows`: 30.

## Qualità

- Null nel clean: nessuno.
- I mart non hanno NULL nelle colonne pubblicate (salvo quanto indicato sopra per singoli campi).

## Cautele

- Una riga per `mese` × `tipologia` (chiave); `vita_media_mesi` è espressa in mesi (non anni) ed è la vita media ponderata del portafoglio.
- Le tipologie includono `TOTALE`, `BOT`, `BTP`, `BTP€i` (scritto come `BTP €i`), `BTP Italia`, `BTP Futura`, `BTP Valore`, `BTP Green`, `CCTeu` e `Altri programmi di emissione(1)`; non sommare `TOTALE` alle singole voci.
- Nessun NULL nello snapshot.
