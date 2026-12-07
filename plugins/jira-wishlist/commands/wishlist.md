---
description: Legge i task di una wishlist su Jira e trova per ognuno il miglior prezzo e come comprarlo
argument-hint: "[PROGETTO | JQL] [paese, es. IT]"
---

Esegui la skill `jira-wishlist` su questi argomenti: $ARGUMENTS

- Se l'argomento è una chiave di progetto (es. `REGALI`), usa la JQL
  `project = <CHIAVE> AND statusCategory != Done ORDER BY rank ASC`.
- Se contiene `=` o `ORDER BY`, trattalo come JQL completa.
- Se è vuoto, usa la variabile `WISHLIST_JIRA_PROJECT`; se manca anche quella, chiedi quale progetto leggere.
- Il paese di acquisto è il secondo argomento, altrimenti `WISHLIST_COUNTRY`, altrimenti `IT` (prezzi in EUR).

Segui il flusso della skill dall'inizio alla fine: lettura da Jira, smistamento dei task,
ricerca in parallelo con i subagenti, report finale. Non comprare nulla e non modificare Jira
senza una conferma esplicita.
