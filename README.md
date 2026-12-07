# jabshare — marketplace di plugin Claude

Marketplace di plugin e skill per Claude Code.

## Plugin

| Plugin | Cosa fa |
|---|---|
| `jira-tasks` | Legge i task da Jira con JQL tramite il connettore Atlassian, in sola lettura |
| `jira-wishlist` | Trasforma un progetto Jira usato come lista dei desideri (un task per regalo) in un piano d'acquisto: miglior prezzo e come comprarlo, con ricerca affidata a subagenti Haiku/Sonnet/Opus |

## Installazione

```bash
/plugin marketplace add francoprudente/jabshare
/plugin install jira-tasks@jabshare
/plugin install jira-wishlist@jabshare
```

## Uso di jira-wishlist

```bash
/jira-wishlist:wishlist REGALI        # progetto Jira, solo task non completati
/jira-wishlist:wishlist REGALI IT     # paese di acquisto (default IT, prezzi in EUR)
```

Oppure in linguaggio naturale: "trova il miglior prezzo per i regali nel progetto REGALI".

Come funziona:

1. **Lettura** dei task da Jira tramite il connettore Atlassian.
2. **Smistamento**: i task che non sono da comprare (es. un disegno) vengono messi da parte; per gli altri l'orchestratore sceglie il modello — **Haiku** se c'è un codice prodotto esatto, **Sonnet** per i casi normali, **Opus** per articoli vaghi, rari o da collezione.
3. **Ricerca in parallelo**: un subagente `product-researcher` per task cerca il prodotto esatto, confronta le offerte (prezzo + spedizione), verifica le pagine e scrive un JSON.
4. **Report**: `build_report.py` unisce i risultati in una pagina HTML (pubblicata come artifact quando possibile) con il totale, la miglior offerta per ogni regalo, come acquistarla e gli avvisi.

Il plugin non compra nulla e non modifica Jira; può commentare i task con la miglior offerta solo dopo conferma.

Variabili opzionali: `WISHLIST_JIRA_PROJECT` (progetto di default), `WISHLIST_COUNTRY` (paese, default `IT`).

## Requisito: connettore Atlassian

Entrambi i plugin leggono Jira tramite il **connettore Atlassian** (claude.ai → Impostazioni → Connettori), con il tuo accesso: nessun token o variabile d'ambiente da configurare.

Il connettore può anche creare, modificare, cambiare stato e commentare i task (sempre con conferma); non può eliminarli, quella resta un'operazione da fare in Jira.

Poi chiedi a Claude, per esempio: "quali sono i miei task aperti su Jira?"

## Principio del marketplace

I plugin contengono solo ciò che strumenti e connettori standard non fanno già (orchestrazione, istruzioni, report). Tutto ciò che fa un connettore si fa con il connettore.

## Aggiungere un nuovo plugin

1. Crea `plugins/<nome>/.claude-plugin/plugin.json`
2. Aggiungi skill in `plugins/<nome>/skills/<skill>/SKILL.md`
3. Registra il plugin in `.claude-plugin/marketplace.json`
