# jabshare — marketplace di plugin Claude

Marketplace di plugin e skill per Claude Code.

## Plugin

| Plugin | Cosa fa |
|---|---|
| `jira-tasks` | Legge i task da Jira (Cloud o Data Center) con JQL, in sola lettura |

## Installazione

```bash
/plugin marketplace add francoprudente/jabshare
/plugin install jira-tasks@jabshare
```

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
