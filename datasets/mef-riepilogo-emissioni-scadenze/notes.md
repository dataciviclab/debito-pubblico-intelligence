# mef_riepilogo_emissioni_scadenze — note

## Fonte

- MEF — Dipartimento del Tesoro, Riepilogo emissioni e scadenze (file CSV per anno × tipologia BTP/BOT, 2020-2026) scaricati da `preprocess.py`; 189 righe nel clean (fino 2024 formato aggregato annuale, dal 2025 formato ISIN).

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Clean: 189 righe, 10 colonne (`anno`, `tipologia`, `sezione`, `isin`, `scadenza`, `tipo_tenore`, `importo_mln`, `importo_abs_mln`, `grano`, `occorrenza`).
- Mart: `mart_per_anno_tipologia` (26 righe, 8 colonne), `mart_scadenze_per_anno` (40 righe, 7 colonne).

## Grano e chiave

- Clean: chiave `[anno, tipologia, sezione, isin, scadenza, tipo_tenore, grano, occorrenza]` unica nello snapshot; `not_null`: `[anno, tipologia, sezione, isin, grano, occorrenza]`.
  - `mart_per_anno_tipologia`: chiave `[anno, tipologia, sezione]`, `not_null`: `[anno, tipologia, sezione]`, `min_rows`: 4.
  - `mart_scadenze_per_anno`: chiave `[anno, tipologia, isin]`, `not_null`: `[anno, tipologia, isin]`, `min_rows`: 5.

## Qualità

- Null nel clean: `scadenza` 97, `tipo_tenore` 75, `importo_mln` 73, `importo_abs_mln` 73.
- Null in `mart_scadenze_per_anno`: `tipo_tenore` 40.

## Cautele

- Unità: tutti gli importi sono in milioni di euro (`importo_mln`, `importo_abs_mln`), non in miliardi. `importo_mln` conserva il segno (SCADENZE negative), `importo_abs_mln` è il valore assoluto; `sezione` distingue EMISSIONI e SCADENZE.
- `grano`: fino al 2024 il MEF pubblica una sola riga annuale per tipologia (`isin = 'AGGREGATO'`, `grano = 'aggregato'`), dal 2025 una riga per ISIN (`grano = 'isin'`). `n_isin` in `mart_per_anno_tipologia` conta solo gli ISIN reali (non AGGREGATO).
- `occorrenza`: la fonte ripete una riga identica (IT0005454241, anno 2026, SCADENZE, senza scadenza né importo). Il clean non scarta nulla e aggiunge `occorrenza` (`ROW_NUMBER` sulle colonne di business): 188 righe hanno occorrenza 1 e quella duplicata occorrenza 2. La chiave include `occorrenza` e i componenti nullable `scadenza`/`tipo_tenore`.
- `mart_per_anno_tipologia` aggrega per anno × tipologia × sezione (26 righe) con totali con segno e assoluti; `mart_scadenze_per_anno` filtra `sezione = 'SCADENZE'`, `grano = 'isin'` e importo > 0 (40 righe) e ha `tipo_tenore` NULL su tutte le righe dello snapshot (la fonte non lo pubblica per il dettaglio ISIN).
- Lo snapshot GCS pre-merge del clean ha 9 colonne (senza `occorrenza`): la pipeline post-merge rigenera clean e mart pubblicando la colonna.
