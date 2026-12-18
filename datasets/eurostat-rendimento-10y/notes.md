# eurostat_rendimento_10y — note

## Fonte

- Eurostat SDMX `irt_lt_mcby_m` (ESTAT), rendimento a lungo termine mensile (10 anni); copertura 1980-01 → 2026-10.

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Clean: 12032 righe, 3 colonne (`mese`, `paese`, `rendimento_pct`).
- Mart: `mart_rendimento_10y` (12032 righe, 3 colonne).

## Grano e chiave

- Clean: chiave `[mese, paese]` unica nello snapshot; `not_null`: `[mese, paese, rendimento_pct]`.
  - `mart_rendimento_10y`: chiave `[mese, paese]`, `not_null`: `[mese, paese, rendimento_pct]`, `min_rows`: 1000.

## Qualità

- Null nel clean: nessuno.
- I mart non hanno NULL nelle colonne pubblicate (salvo quanto indicato sopra per singoli campi).

## Cautele

- Una riga per mese × paese (`mese` stringa `YYYY-MM`); il clean legge tutte le 30 geografie presenti nella fonte, non solo Italia e Germania: includono anche `EA`, `EU27_2020`, `UK` e altri paesi europei.
- `rendimento_pct` è in punti percentuali; il clean scarta le celle con `year`, `month` o `value` NULL, quindi il pannello può essere sbilanciato tra paesi e periodi.
- Lo spread BTP-Bund non è una colonna del mart: si calcola affiancando `paese = 'IT'` e `paese = 'DE'` sullo stesso `mese`.
- Il mart `mart_rendimento_10y` replica il clean (stesso grano e stesse 12.032 righe).
