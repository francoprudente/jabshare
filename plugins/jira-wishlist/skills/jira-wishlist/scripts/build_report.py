#!/usr/bin/env python3
"""Merge the product-researcher results into one self-contained HTML report (plus a merged JSON).
Standard library only."""
import argparse
import html
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

CSS = """
:root{--bg:#f7f6f3;--card:#fff;--ink:#1d1d1f;--muted:#6b6b70;--line:#e4e2dd;--accent:#b4232a;
--ok:#1f7a4d;--okbg:#e6f4ec;--warn:#8a5a00;--warnbg:#fff4d6;--chip:#efede8}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#151517;--card:#1f1f22;--ink:#f2f2f2;
--muted:#a1a1a8;--line:#33333a;--accent:#ff6b6b;--ok:#6fd39b;--okbg:#173126;--warn:#f2c45c;--warnbg:#3a2f12;--chip:#2a2a2f}}
:root[data-theme="dark"]{--bg:#151517;--card:#1f1f22;--ink:#f2f2f2;--muted:#a1a1a8;--line:#33333a;--accent:#ff6b6b;
--ok:#6fd39b;--okbg:#173126;--warn:#f2c45c;--warnbg:#3a2f12;--chip:#2a2a2f}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:920px;margin:0 auto;padding:32px 16px 64px}
h1{font-size:1.9rem;margin:0 0 4px}h2{font-size:1.15rem;margin:0}
.sub{color:var(--muted);margin:0 0 24px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:28px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px}
.stat b{display:block;font-size:1.5rem}.stat span{color:var(--muted);font-size:.85rem}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin-bottom:16px}
.head{display:flex;gap:8px;justify-content:space-between;align-items:flex-start;flex-wrap:wrap}
.key{color:var(--muted);font-size:.85rem;text-decoration:none}.key:hover{text-decoration:underline}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}
.chip{background:var(--chip);border-radius:99px;padding:2px 10px;font-size:.78rem}
.best{background:var(--okbg);border-radius:10px;padding:12px 14px;margin:12px 0}
.best .price{font-size:1.4rem;font-weight:700;color:var(--ok)}
.warn{background:var(--warnbg);color:var(--warn);border-radius:10px;padding:8px 12px;margin:8px 0;font-size:.9rem}
.tablewrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:.88rem;margin-top:8px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
td.num,th.num{text-align:right}a{color:var(--accent)}
details summary{cursor:pointer;color:var(--muted);font-size:.9rem;margin-top:6px}
.muted{color:var(--muted)}section h3{margin:32px 0 12px;font-size:1rem;color:var(--muted);text-transform:uppercase;letter-spacing:.05em}
"""


def esc(v):
    return html.escape("" if v is None else str(v))


def link(url, label):
    if isinstance(url, str) and url.startswith(("http://", "https://")):
        return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>'
    return esc(label)


def money(v, cur):
    if v is None:
        return "—"
    return f"{v:,.2f} {cur or ''}".replace(",", "X").replace(".", ",").replace("X", ".").strip()


def total(o):
    if o.get("total") is not None:
        return o["total"]
    if o.get("price") is not None and o.get("shipping") is not None:
        return o["price"] + o["shipping"]
    return None  # shipping unknown: never present the bare price as a total


def amount(o):
    """Total when known, otherwise the item price (shipping still to add)."""
    t = total(o)
    return t if t is not None else o.get("price")


def best(r):
    offers = r.get("offers") or []
    i = r.get("best_offer_index")
    if isinstance(i, int) and 0 <= i < len(offers):
        return offers[i]
    return None


def card(task, r):
    key = task.get("key") or r.get("key")
    title = esc(task.get("summary") or r.get("summary"))
    jira = link(task.get("url"), key) if task.get("url") else esc(key)
    if r is None:
        return (f'<article class="card"><div class="head"><h2>{title}</h2><span class="key">{jira}</span></div>'
                f'<div class="warn">Ricerca non disponibile per questo task.</div></article>')
    p = r.get("product") or {}
    chips = [f"modello: {r.get('model_used') or '—'}", f"affidabilità: {r.get('confidence') or '—'}"]
    if p.get("code"):
        chips.append(f"codice {p['code']}")
    out = [f'<article class="card"><div class="head"><h2>{title}</h2><span class="key">{jira}</span></div>',
           '<div class="chips">' + "".join(f'<span class="chip">{esc(c)}</span>' for c in chips) + "</div>"]
    if p.get("name"):
        out.append(f'<div class="muted">{esc(p["name"])}{" — " + esc(p["match_notes"]) if p.get("match_notes") else ""}</div>')
    b = best(r)
    if b:
        ver = "" if b.get("verified") else " · prezzo non verificato sulla pagina"
        out.append(f'<div class="best"><div class="price">{money(amount(b), b.get("currency"))}{"" if total(b) is not None or amount(b) is None else " + spedizione"}</div>'
                   f'<div>{link(b.get("url"), b.get("shop") or "Negozio")} · {esc(b.get("channel"))} · '
                   f'{esc(b.get("condition"))} · {esc(b.get("availability"))}{esc(ver)}</div>'
                   f'<div class="muted">{esc(b.get("delivery") or "")}</div></div>')
    else:
        out.append('<div class="warn">Nessuna offerta utilizzabile trovata.</div>')
    if r.get("how_to_buy"):
        out.append(f"<p><b>Come acquistarlo:</b> {esc(r['how_to_buy'])}</p>")
    for w in (r.get("warnings") or []) + [f"Da confermare: {u}" for u in p.get("unconfirmed") or []]:
        out.append(f'<div class="warn">{esc(w)}</div>')
    offers = sorted(r.get("offers") or [], key=lambda o: (amount(o) is None, amount(o) or 0))
    if offers:
        rows = "".join(
            f"<tr><td>{link(o.get('url'), o.get('shop') or '—')}</td><td>{esc(o.get('seller') or '')}</td>"
            f"<td class='num'>{money(o.get('price'), o.get('currency'))}</td>"
            f"<td class='num'>{money(o.get('shipping'), o.get('currency'))}</td>"
            f"<td class='num'><b>{money(total(o), o.get('currency'))}</b></td>"
            f"<td>{esc(o.get('availability'))}</td><td>{'sì' if o.get('verified') else 'no'}</td></tr>"
            for o in offers)
        out.append(f"<details><summary>Tutte le offerte ({len(offers)})</summary><div class='tablewrap'><table>"
                   "<tr><th>Negozio</th><th>Venditore</th><th class='num'>Prezzo</th><th class='num'>Spedizione</th>"
                   f"<th class='num'>Totale</th><th>Disponibilità</th><th>Verificato</th></tr>{rows}</table></div></details>")
    if r.get("alternatives"):
        out.append("<p class='muted'>Alternative: " + esc("; ".join(r["alternatives"])) + "</p>")
    out.append("</article>")
    return "".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tasks", required=True, help="tasks.json from fetch_tasks.py or MCP")
    ap.add_argument("--results", required=True, help="directory with one <KEY>.json per task")
    ap.add_argument("--out", required=True, help="output .html path")
    ap.add_argument("--title", default="Lista dei desideri — piano d'acquisto")
    a = ap.parse_args()

    tasks = json.loads(Path(a.tasks).read_text(encoding="utf-8"))
    results, bad = {}, []
    for f in sorted(Path(a.results).glob("*.json")):
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
            results[r.get("key") or f.stem] = r
        except (json.JSONDecodeError, OSError) as e:
            bad.append(f"{f.name}: {e}")
    keys = [t["key"] for t in tasks] + [k for k in results if k not in {t["key"] for t in tasks}]
    by_key = {t["key"]: t for t in tasks}

    buy, other = [], []
    totals, verified, no_ship = defaultdict(float), 0, 0
    for k in keys:
        t, r = by_key.get(k, {"key": k}), results.get(k)
        if r and r.get("category") == "non_acquistabile":
            other.append((t, r))
            continue
        buy.append((t, r))
        b = best(r) if r else None
        if b and amount(b) is not None:
            totals[b.get("currency") or ""] += amount(b)
            verified += bool(b.get("verified"))
            no_ship += total(b) is None
    found = sum(1 for _, r in buy if r and best(r))
    tot = " + ".join(money(v, c) for c, v in totals.items()) or "—"

    parts = [f"<main><h1>{esc(a.title)}</h1><p class='sub'>Aggiornato al {date.today():%d/%m/%Y} · "
             "prezzi da ricontrollare al momento dell'acquisto</p><div class='stats'>",
             f"<div class='stat'><b>{tot}</b><span>totale migliori offerte{f" ({no_ship} senza spedizione)" if no_ship else ""}</span></div>",
             f"<div class='stat'><b>{found}/{len(buy)}</b><span>regali con un'offerta</span></div>",
             f"<div class='stat'><b>{verified}</b><span>prezzi verificati sulla pagina</span></div>",
             f"<div class='stat'><b>{len(other)}</b><span>voci senza acquisto</span></div></div>"]
    parts += [card(t, r) for t, r in buy]
    if other:
        parts.append("<section><h3>Non da acquistare</h3>")
        parts += [f'<article class="card"><div class="head"><h2>{esc(t.get("summary") or r.get("summary"))}</h2>'
                  f'<span class="key">{link(t.get("url"), t["key"]) if t.get("url") else esc(t["key"])}</span></div>'
                  f'<p class="muted">{esc(r.get("how_to_buy") or "")}</p></article>' for t, r in other]
        parts.append("</section>")
    parts.append("</main>")

    page = (f'<!doctype html><html lang="it"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(a.title)}</title>'
            f"<style>{CSS}</style></head><body>{''.join(parts)}</body></html>")
    out = Path(a.out)
    out.write_text(page, encoding="utf-8")
    out.with_suffix(".json").write_text(
        json.dumps([{"task": by_key.get(k, {"key": k}), "result": results.get(k)} for k in keys],
                   indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Report: {out}  ({found}/{len(buy)} con offerta, totale {tot})")
    for b in bad:
        print(f"WARNING invalid result {b}", file=sys.stderr)


if __name__ == "__main__":
    main()
