# eurostat_tassi_breve — note

## Fonte

- Eurostat SDMX `irt_st_m` (ESTAT, geo EA, `int_rt` IRT_M3/IRT_M6/IRT_M12, frequenza M); tassi del mercato monetario dell'area euro; copertura 1990-01 → 2026-11.

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Clean: 1233 righe, 3 colonne (`mese`, `scadenza_mesi`, `tasso_pct`).
- Mart: `mart_tassi_breve` (1233 righe, 3 colonne).

## Grano e chiave

- Clean: chiave `[mese, scadenza_mesi]` unica nello snapshot; `not_null`: `[mese, scadenza_mesi, tasso_pct]`.
  - `mart_tassi_breve`: chiave `[mese, scadenza_mesi]`, `not_null`: `[mese, scadenza_mesi, tasso_pct]`, `min_rows`: 200.

## Qualità

- Null nel clean: nessuno.
- I mart non hanno NULL nelle colonne pubblicate (salvo quanto indicato sopra per singoli campi).

## Cautele

- Una riga per mese × scadenza (mesi): `scadenza_mesi` vale 3, 6 o 12; `mese` è una DATE al primo del mese (dal 1990-01-01).
- Sono solo 3 scadenze (3/6/12 mesi): la fonte `irt_st_m` configurata non include il tasso a 1 mese.
- `tasso_pct` è in punti percentuali; usato come proxy di rendimento per BOT (12 mesi) e CCTeu (6 mesi + spread nel compose `debt_service`).
