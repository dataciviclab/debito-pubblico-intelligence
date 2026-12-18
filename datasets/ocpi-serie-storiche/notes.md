# ocpi_serie_storiche — note

## Fonte

- OCPI — Osservatorio sul Conto Pubblico Italiano (Università Cattolica), file Excel `serie storiche` scaricato da `preprocess.py`; 27 serie storiche, 4.439 celle, anni 1861-2025.

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Clean: 4439 righe, 5 colonne (`serie`, `nome`, `unita`, `anno`, `valore`).
- Mart: `mart_serie_storiche` (4439 righe, 5 colonne).

## Grano e chiave

- Clean: chiave `[serie, anno]` unica nello snapshot; `not_null`: `[serie, anno]`.
  - `mart_serie_storiche`: chiave `[serie, anno]`, `not_null`: `[serie, anno]`, `min_rows`: 3000.

## Qualità

- Null nel clean: nessuno.
- I mart non hanno NULL nelle colonne pubblicate (salvo quanto indicato sopra per singoli campi).

## Cautele

- Una riga per `serie` × `anno` (chiave); `serie` è il codice della serie, `nome` la descrizione, `anno` l'anno di riferimento e `valore` il dato.
- Le 8 unità di misura sono eterogenee (`% Pil`, `milioni di €, prezzi 2020`, `milioni di €, prezzi correnti`, `punti percentuali`, `rapporto, base 2020`, `valori in migliaia`, `variazione %`, `€ pro capite, prezzi 2020`): filtrare per `serie`/`unita` e non sommare serie con unità diverse.
- Le serie coprono 1861-2025 ma il pannello non è completo su tutti gli anni (4.439 celle su 27 serie); i NULL non esistono nel clean: le celle mancanti non vengono emesse dal preprocess.
- Usato da reconcile (FPI vs OCPI: 0 anomalie, delta 2025 ≈ -0,01%) e da signals/scenarios (serie D debito/PIL, S i−g, G saldo primario, I interessi, C debito); il file README storico cita 26 serie, lo snapshot corrente ne contiene 27.
