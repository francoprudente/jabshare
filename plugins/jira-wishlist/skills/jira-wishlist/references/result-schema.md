# Result schema — one JSON file per Jira task

```json
{
  "key": "REGALI-3",
  "summary": "Set Hot Wheels Premium \"Subaru Rally\" (codice HKF60)",
  "category": "prodotto",
  "model_used": "haiku",
  "product": {
    "name": "Hot Wheels Premium Car Culture 2-Pack Subaru WRX STI",
    "brand": "Hot Wheels",
    "code": "HKF60",
    "match_notes": "Codice e livree corrispondono alla descrizione",
    "unconfirmed": ["colore dei cerchi della seconda auto"]
  },
  "offers": [
    {
      "shop": "Amazon.it",
      "seller": "Amazon",
      "url": "https://www.amazon.it/...",
      "price": 24.99,
      "shipping": 0.0,
      "total": 24.99,
      "currency": "EUR",
      "availability": "disponibile",
      "delivery": "consegna entro il 12/12",
      "channel": "online",
      "condition": "nuovo",
      "verified": true,
      "notes": "Spedizione gratuita sopra 29 €"
    }
  ],
  "best_offer_index": 0,
  "how_to_buy": "Ordina su Amazon.it dalla pagina indicata, venduto e spedito da Amazon.",
  "alternatives": ["Versione singola Subaru WRX STI Car Culture"],
  "warnings": [],
  "confidence": "alta",
  "checked_at": "2026-12-07"
}
```

## Fields

| Field | Values / rules |
|---|---|
| `category` | `prodotto` (something to buy) or `non_acquistabile` (drawing, note, experience) |
| `model_used` | `haiku`, `sonnet` or `opus` — set by the orchestrator in your prompt |
| `offers[].channel` | `online`, `negozio` (physical shop) or `marketplace` (third-party seller) |
| `offers[].condition` | `nuovo`, `usato` or `da collezione` |
| `offers[].price`, `shipping`, `total` | numbers in `currency`; `null` when not known — never estimated |
| `offers[].verified` | `true` only if you opened the page and read the price there |
| `best_offer_index` | index into `offers`, or `null` when no offer is usable |
| `confidence` | `alta`, `media` or `bassa` — how sure you are it is the right product at that price |
| `warnings` | e.g. "solo usato", "importazione dall'estero", "prezzo visto solo sul comparatore" |

For `non_acquistabile`, leave `offers` empty, `best_offer_index` null and explain in `how_to_buy`
what the person can do instead (e.g. "è un disegno del bambino: conservarlo con la letterina").
