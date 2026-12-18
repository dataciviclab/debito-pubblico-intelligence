# mef_composizione — note

## Fonte

- MEF — Dipartimento del Tesoro, pagina Composizione Titoli di Stato (`composizione_titoli_stato`), un CSV per mese scaricato da `preprocess.py`; serie mensile 2021-01-31 → 2026-10-31 (69 mesi, 940 righe).

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Clean: 940 righe, 7 colonne (`data_ref`, `tipologia`, `famiglia`, `colonna`, `valore_mln_eur`, `sottoinsieme`, `aggregato`).
- Mart: `mart_composizione` (940 righe, 6 colonne).

## Grano e chiave

- Clean: chiave `[data_ref, tipologia]` unica nello snapshot; `not_null`: `[data_ref, tipologia, famiglia, colonna]`.
  - `mart_composizione`: chiave `[data_ref, tipologia]`, `not_null`: `[data_ref, tipologia, famiglia, valore_mln_eur]`, `min_rows`: 500.

## Qualità

- Null nel clean: nessuno.
- I mart non hanno NULL nelle colonne pubblicate (salvo quanto indicato sopra per singoli campi).

## Cautele

- Una riga per `data_ref` × `tipologia` (chiave del clean e del mart); `colonna` nel clean è solo `mln. Euro` (la colonna percentuale è scartata dal mart) e `valore_mln_eur` è in milioni di euro.
- Due flag booleani da rispettare prima di sommare: `sottoinsieme = true` sono le voci "di cui ..." (incluse nel totale); `aggregato = true` sono contenitori (`Totale`, `Estero`, `Altri programmi di emissione`) presenti anche come righe separate. Per lo stock del mese o per aggregare per `famiglia` usare `NOT sottoinsieme AND NOT aggregato` (nello snapshot: 87 righe sottoinsieme, 102 aggregato).
- `famiglia` raggruppa le tipologie che cambiano nome tra mesi/fonti (es. BTP€i, BTP Italia, BTP Valore); il calcolo di quadratura per mese è nel test `test_quadratura_ogni_mese`.
- Alcuni mesi non hanno tabella o sono in inglese: il preprocess scarta i mesi non quadrabili e lavora su una serie discontinua (69 mesi coperti su 70 possibili tra gen-2021 e ott-2026).
