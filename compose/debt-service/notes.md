# debt_service — note

## Fonte

- Compose mart-only (nessun raw/clean): legge i mart di `mef_scadenze_isin` (`mart_scadenze_isin`), `eurostat_tassi_breve` (`mart_tassi_breve`) e `eurostat_rendimento_10y` (`mart_rendimento_10y`) via support file. `data_ref` = 2026-10-31.

## Struttura

- Conteggi e null riferiti allo snapshot pubblicato su GCS (`last_run` 2026-12-07, verificato con `gcs_query`), salvo indicazione di colonne/schema aggiornati localmente in attesa di rerun.

- Mart: `mart_interessi_annui` (13 righe, 9 colonne), `mart_debt_service_12m` (6 righe, 8 colonne).

## Grano e chiave

  - `mart_interessi_annui`: chiave `[famiglia]`, `not_null`: `[famiglia, stock_mln_eur, interessi_mln_eur]`, `min_rows`: 8.
  - `mart_debt_service_12m`: chiave `[famiglia]`, `not_null`: `[famiglia, rimborsi_mln_eur]`, `min_rows`: 3.

## Qualità

- Null in `mart_interessi_annui`: `cedola_media_pct` 1, `cedola_ponderata_pct` 1.

## Cautele

- `mart_interessi_annui`: una riga per famiglia di strumento (`tipo_famiglia`) con titoli di Stato in circolazione e circolante nominale > 0; stima il costo annuo degli interessi con ipotesi di tasso dichiarate nella colonna `ipotesi` (BOT → tasso 12m, CCTeu → Euribor 6m + spread, altri → cedola contrattuale; per BTP€i cedola reale senza rivalutazione).
- `mart_debt_service_12m`: una riga per famiglia tra i titoli in scadenza entro 365 giorni dalla `data_ref`, con rimborsi, cedola media e costo corrente; `delta_interessi_mln_eur` = rimborsi × (tasso corrente − cedola media) / 100 e le ipotesi sono nella colonna `ipotesi`.
- Il compose non copre tutto il debito AP: solo i titoli presenti in `mart_scadenze_isin` (Stato in circolazione), con le ipotesi semplificate dichiarate; gli importi sono in milioni di euro e i tassi in punti percentuali.
- `BOT` ha `cedola_media_pct` e `cedola_ponderata_pct` NULL (zero coupon): nei calcoli il compose usa `coalesce(..., 0)` e il tasso di riferimento 12m (3,31% nello snapshot).
- I tassi usati sono l'ultimo mese disponibile di `mart_tassi_breve` e l'ultimo rendimento IT di `mart_rendimento_10y`; non sono previsioni né scenari.
