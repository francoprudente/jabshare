# Report design system — "cartellino prezzo"

The report produced by `scripts/build_report.py` follows this small design system. It is
built mobile-first (390 px) and works in light and dark mode. Change the tokens in the
script's `CSS` block, not inline.

## Idea

A toy-shop shelf: a red shelf band at the top, yellow price tags, one card per gift.
The first screen answers "how much in total, and what is ready to buy".

## Tokens

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#ffffff` | `#121011` | page ground |
| `--ink` | `#141414` | `#f3f1f0` | text |
| `--muted` | `#5c5c5c` | `#a8a3a0` | secondary text |
| `--line` / `--panel` | `#e6e6e6` / `#f6f5f4` | `#2d2a29` / `#1c1918` | borders, bar tracks |
| `--red` | `#d7192b` | `#a3111d` | header band (white text on it) |
| `--tag` / `--tagink` | `#ffd23f` / `#141414` | same | price tags, total |
| `--link` | `#c0141f` | `#ff8a80` | shop links |
| `--ok` / `--okbg` | `#0f7b45` / `#e3f5ea` | `#6fd39b` / `#13301f` | "Pronto da comprare" |
| `--warn` / `--warnbg` | `#8a5300` / `#fff1cc` | `#f5c451` / `#352a0f` | "Da verificare", warnings |
| `--bad` / `--badbg` | `#b3261e` / `#fde7e5` | `#ff8a80` / `#3a1614` | "Nessuna offerta" |

## Type

- Display: **Archivo** (width 80%, weight 800–900) for titles, prices and the total.
- Text: **Inter** 16 px, labels 13–14 px. Nothing below 13 px.
- Fallbacks: `"Arial Narrow"` / `system-ui`.

## Components

- **Header band** — red, full bleed, title + one line of context; the yellow total tag on the right (below on phones).
- **Price board** — one row per gift: name, bar sized to the best price, value; bar colour = status. On phones the bar moves under the name.
- **Gift card** — status chip + Jira key, title, product line, yellow price tag ("+ spedizione" when shipping is unknown), shop line, "Come acquistarlo", first 3 warnings, then folded sections: other warnings, all offers (table that stacks into label/value rows under 600 px), product details.
- **Status** — `ok` verified price with shipping and confidence not low; `check` a price exists but something is unverified; `none` no usable price.

## Rules

- Never show a price without shipping as a total: the tag says "+ spedizione".
- Every value from the research is escaped; only `http(s)` links are rendered.
- No horizontal page scroll at 360 px; tables scroll or stack inside their card.
