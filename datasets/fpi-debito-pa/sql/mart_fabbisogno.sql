-- mart_fabbisogno.sql: Fabbisogno AP per strumenti
--
-- TCCE0125: fabbisogno mensile per strumento (sottosettore).
-- Usato da reconcile caso 5 (fabbisogno vs variazione stock).
--
-- `controparte` esposta come nel clean: la stessa voce esiste in più versioni
-- (totale AP e sottoinsiemi). Restano 31 casi di fonte con la stessa chiave
-- (data, tavola, codice, controparte) e valori diversi a fine anno: la chiave
-- del mart include anche `valore_mln_eur`.

SELECT
    data,
    tavola,
    tavola_nome,
    codice,
    controparte,
    descrizione,
    valore_mln_eur
FROM clean_input
WHERE tavola = 'TCCE0125'
ORDER BY data, codice
