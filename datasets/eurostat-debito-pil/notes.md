# eurostat_debito_pil — note

## Fonte

- Eurostat SDMX `gov_10dd_edpt1` (ESTAT, geo IT, unità `PC_GDP` e `MIO_EUR`, settori S13/S1311/S1313/S1314, `na_item = GD`, frequenza A); copertura 1995-2025.

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Clean: 124 righe, 4 colonne (`anno`, `settore`, `debito_pil_pct`, `stock_mln_eur`).
- Mart: `mart_debito_pil` (124 righe, 4 colonne).

## Grano e chiave

- Clean: chiave `[anno, settore]` unica nello snapshot; `not_null`: `[anno, settore]`.
  - `mart_debito_pil`: chiave `[anno, settore]`, `not_null`: `[anno, settore]`, `min_rows`: 50.

## Qualità

- Null nel clean: nessuno.
- I mart non hanno NULL nelle colonne pubblicate (salvo quanto indicato sopra per singoli campi).

## Cautele

- Una riga per anno × settore istituzionale: 124 righe = 31 anni (1995-2025) × 4 settori (`S13` AP, `S1311` amministrazioni centrali, `S1313` amministrazioni locali, `S1314` enti di previdenza).
- `debito_pil_pct` è il rapporto debito/PIL (punti percentuali, unità `PC_GDP`); `stock_mln_eur` lo stock in milioni di euro (unità `MIO_EUR`). Il clean fa il pivot delle due unità su `(anno, settore)`.
- Definizione Maastricht/EDP: nel 1995 diverge dalla serie FPI Banca d'Italia (~-7%) per il diverso perimetro transitorio delle notifiche EDP; non è un errore di dato (vedi `notes/2026-08-15_anomalia_1995.md`).
- Il mart `mart_debito_pil` replica il clean senza aggregazioni: stesso grano e stesse 124 righe.
