# jabshare — marketplace di plugin Claude

Marketplace di plugin e skill per Claude Code.

## Plugin

| Plugin | Cosa fa |
|---|---|
| `jira-tasks` | Legge i task da Jira (Cloud o Data Center) con JQL, in sola lettura |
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

1. **Lettura** dei task da Jira: tramite il connettore Atlassian se disponibile, altrimenti con lo script incluso (stesse variabili d'ambiente di `jira-tasks`).
2. **Smistamento**: i task che non sono da comprare (es. un disegno) vengono messi da parte; per gli altri l'orchestratore sceglie il modello — **Haiku** se c'è un codice prodotto esatto, **Sonnet** per i casi normali, **Opus** per articoli vaghi, rari o da collezione.
3. **Ricerca in parallelo**: un subagente `product-researcher` per task cerca il prodotto esatto, confronta le offerte (prezzo + spedizione), verifica le pagine e scrive un JSON.
4. **Report**: `build_report.py` unisce i risultati in una pagina HTML (pubblicata come artifact quando possibile) con il totale, la miglior offerta per ogni regalo, come acquistarla e gli avvisi.

Il plugin non compra nulla e non modifica Jira; può commentare i task con la miglior offerta solo dopo conferma.

Variabili opzionali: `WISHLIST_JIRA_PROJECT` (progetto di default), `WISHLIST_COUNTRY` (paese, default `IT`).

## Configurazione di jira-tasks

Imposta le variabili d'ambiente (shell oppure `~/.claude/settings.json` sotto `"env"`):

- `JIRA_BASE_URL`, es. `https://azienda.atlassian.net`
- Cloud: `JIRA_EMAIL` e `JIRA_API_TOKEN` (token da https://id.atlassian.com/manage-profile/security/api-tokens)
- Data Center: `JIRA_PAT`

Poi chiedi a Claude, per esempio: "quali sono i miei task aperti su Jira?"

## Aggiungere un nuovo plugin

1. Crea `plugins/<nome>/.claude-plugin/plugin.json`
2. Aggiungi skill in `plugins/<nome>/skills/<skill>/SKILL.md`
3. Registra il plugin in `.claude-plugin/marketplace.json`
