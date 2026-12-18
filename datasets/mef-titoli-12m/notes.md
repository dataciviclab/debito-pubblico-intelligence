# mef_titoli_12m — note

## Fonte

- MEF — Dipartimento del Tesoro, Titoli in scadenza nei prossimi 12 mesi (`titoli_scadenza_prossimi_12_mesi`, ultimo CSV datato scaricato da `preprocess.py`); 84 righe, mesi di scadenza 2026-11 → 2027-10.

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Clean: 84 righe, 3 colonne (`mese_scadenza`, `tipologia`, `valore_mln_eur`).
- Mart: `mart_titoli_12m` (84 righe, 3 colonne).

## Grano e chiave

- Clean: chiave `[mese_scadenza, tipologia]` unica nello snapshot; `not_null`: `[mese_scadenza, tipologia]`.
  - `mart_titoli_12m`: chiave `[mese_scadenza, tipologia]`, `not_null`: `[mese_scadenza, tipologia]`, `min_rows`: 20.

## Qualità

- Null nel clean: nessuno.
- I mart non hanno NULL nelle colonne pubblicate (salvo quanto indicato sopra per singoli campi).

## Cautele

- Una riga per `mese_scadenza` × `tipologia` (chiave); `valore_mln_eur` è in milioni di euro ed è il valore ufficiale di rimborso (per i BTP€i usa il capitale rivalutato, non il nominale): è il termine di confronto del caso reconcile 4 contro il calcolo ISIN.
- La tipologia include `TOTALE` e voci come `BTP (1)`, `Altre emissioni (2)` e `BTP€i` (nell'ultimo snapshot il simbolo € arriva come `BTP\x80i` nel raw perché questo preprocess non normalizza il byte 0x80). Non sommare `TOTALE` alle singole tipologie.
- Nessun NULL nello snapshot; la serie copre solo i 12 mesi successivi alla data di riferimento del file MEF.
