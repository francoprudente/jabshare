#!/usr/bin/env python3
"""Merge the product-researcher results into one self-contained, mobile-first HTML report
(plus a merged JSON). Standard library only. Design tokens: references/report-design.md."""
import argparse
import html
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

FONTS = ("https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..100,600..900"
         "&family=Inter:wght@400;500;600&display=swap")

CSS = """
/* VOICE everyday buying plan, read on a phone in a shop or on the sofa
   IDEA a toy-shop price tag: red shelf band, yellow tags, one card per gift
   PICTURE the price board: one bar per gift, sized by best price, coloured by status
   COLOUR white ground, shelf red band, tag yellow, status green/amber/red
   TYPE Archivo condensed 800 for titles and prices + Inter for text
   LAYOUT red band with title and total; price board; grid of gift cards (1 col on phone) */
:root{color-scheme:light dark;
--bg:light-dark(#ffffff,#121011);--ink:light-dark(#141414,#f3f1f0);--muted:light-dark(#5c5c5c,#a8a3a0);
--line:light-dark(#e6e6e6,#2d2a29);--panel:light-dark(#f6f5f4,#1c1918);
--red:light-dark(#d7192b,#a3111d);--onred:#ffffff;--tag:#ffd23f;--tagink:#141414;
--link:light-dark(#c0141f,#ff8a80);
--ok:light-dark(#0f7b45,#6fd39b);--okbg:light-dark(#e3f5ea,#13301f);
--warn:light-dark(#8a5300,#f5c451);--warnbg:light-dark(#fff1cc,#352a0f);
--bad:light-dark(#b3261e,#ff8a80);--badbg:light-dark(#fde7e5,#3a1614)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,-apple-system,"Segoe UI",sans-serif;overflow-x:clip}
.band{padding-block:clamp(24px,4vw,48px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1180px;margin:0 auto}
.top{background:var(--red);color:var(--onred);margin-top:calc(-1*env(safe-area-inset-top,0px));padding-top:calc(env(safe-area-inset-top,0px) + clamp(28px,5vw,56px))}
.top .wrap{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:24px;align-items:end}
h1,h2,h3,.big,.tag b{font-family:Archivo,"Arial Narrow",system-ui,sans-serif;font-stretch:80%;letter-spacing:-.02em;line-height:1.05;margin:0}
h1{font-size:clamp(34px,6vw,56px);font-weight:800}
.top p{margin:10px 0 0;opacity:.9;max-width:56ch}
.sum{background:var(--tag);color:var(--tagink);border-radius:14px;padding:16px 18px 16px 30px;clip-path:polygon(14px 0,100% 0,100% 100%,14px 100%,0 50%)}
.sum .big{font-size:clamp(40px,7vw,64px);font-weight:900;white-space:nowrap}
.sum small{display:block;font-size:14px;font-weight:500}
.kpis{display:flex;flex-wrap:wrap;gap:8px 18px;margin-top:10px;font-size:14px;font-weight:600}
h2{font-size:clamp(24px,3vw,32px);font-weight:800;margin-bottom:14px}
.board{display:grid;gap:10px}
.row{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr) max-content;gap:12px;align-items:center}
.row a{color:inherit;text-decoration:none;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.track{height:26px;background:var(--panel);border-radius:6px;overflow:hidden}
.fill{height:100%;border-radius:6px}
.v{font-variant-numeric:tabular-nums;font-weight:700;white-space:nowrap}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;margin-top:12px;font-size:13px;color:var(--muted)}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:16px;align-items:start}
.card{border:1px solid var(--line);border-radius:16px;padding:18px;background:var(--bg)}
.meta{display:flex;justify-content:space-between;gap:10px;align-items:center;font-size:13px}
.meta a{color:var(--muted)}
.chip{border-radius:99px;padding:3px 10px;font-weight:600;font-size:13px;white-space:nowrap}
.ok{background:var(--okbg);color:var(--ok)}.warn{background:var(--warnbg);color:var(--warn)}.bad{background:var(--badbg);color:var(--bad)}
.card h3{font-size:24px;font-weight:800;margin:10px 0 4px}
.prod{color:var(--muted);font-size:14px;margin:0}
.tag{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;background:var(--tag);color:var(--tagink);margin:14px 0 10px;padding:10px 14px 10px 26px;border-radius:10px;clip-path:polygon(12px 0,100% 0,100% 100%,12px 100%,0 50%)}
.tag b{font-size:34px;font-weight:900;white-space:nowrap}
.tag span{font-size:14px;font-weight:600}
.notag{margin:14px 0 10px;padding:12px 14px;border-radius:10px;background:var(--panel);color:var(--muted);font-weight:600}
.shop{font-size:15px;margin:0 0 10px}
.shop a{color:var(--link);font-weight:600}
.how{margin:0 0 10px}
.how b{display:block;font-size:13px;color:var(--muted);font-weight:600}
ul.w{list-style:none;padding:0;margin:0 0 6px;display:grid;gap:6px}
ul.w li{background:var(--warnbg);color:var(--warn);border-radius:8px;padding:6px 10px;font-size:14px}
details{border-top:1px solid var(--line);margin-top:8px}
summary{cursor:pointer;padding:10px 0;font-weight:600;font-size:14px;min-height:44px;display:flex;align-items:center}
details p{font-size:14px;color:var(--muted);margin:0 0 10px}
.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:14px;margin-bottom:10px}
th,td{text-align:left;padding:7px 6px;border-bottom:1px solid var(--line);vertical-align:top}
td.n,th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
td a{color:var(--link)}
.other{display:grid;gap:8px;padding:0;margin:0;list-style:none}
.other li{background:var(--panel);border-radius:10px;padding:10px 14px;font-size:15px}
.other a{color:var(--muted);font-size:13px;margin-left:6px}
footer{color:var(--muted);font-size:13px;border-top:1px solid var(--line)}
@media(max-width:760px){.top .wrap{grid-template-columns:minmax(0,1fr)}.row{grid-template-columns:minmax(0,1fr) max-content}.row .track{grid-column:1/-1;grid-row:2;height:18px}}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:8px;border-bottom:1px solid var(--line)}.stack td{display:flex;justify-content:space-between;gap:12px;border:0;padding:2px 0;text-align:right}.stack td::before{content:attr(data-l);color:var(--muted);text-align:left}}
"""

STATUS = {  # key: (chip class, label, bar colour)
    "ok": ("ok", "Pronto da comprare", "var(--ok)"),
    "check": ("warn", "Da verificare", "var(--tag)"),
    "none": ("bad", "Nessuna offerta", "var(--bad)"),
}


def esc(v):
    return html.escape("" if v is None else str(v))


def link(url, label):
    if isinstance(url, str) and url.startswith(("http://", "https://")):
        return f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>'
    return esc(label)


def money(v, cur):
    if v is None:
        return "—"
    s = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return {"EUR": f"{s} €", "USD": f"{s} $"}.get(cur or "", f"{s} {cur or ''}".strip())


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
    offers = (r or {}).get("offers") or []
    i = (r or {}).get("best_offer_index")
    if isinstance(i, int) and 0 <= i < len(offers) and amount(offers[i]) is not None:
        return offers[i]
    return None


def status(r):
    b = best(r)
    if not b:
        return "none"
    return "ok" if b.get("verified") and total(b) is not None and r.get("confidence") != "bassa" else "check"


def offers_table(offers):
    rows = "".join(
        f"<tr><td data-l='Negozio'>{link(o.get('url'), o.get('shop') or '—')}</td>"
        f"<td class='n' data-l='Prezzo'>{money(o.get('price'), o.get('currency'))}</td>"
        f"<td class='n' data-l='Spedizione'>{money(o.get('shipping'), o.get('currency'))}</td>"
        f"<td class='n' data-l='Totale'><b>{money(total(o), o.get('currency'))}</b></td>"
        f"<td data-l='Disponibilità'>{esc(o.get('availability') or '—')}</td>"
        f"<td data-l='Verificato'>{'sì' if o.get('verified') else 'no'}</td></tr>"
        for o in sorted(offers, key=lambda o: (amount(o) is None, amount(o) or 0)))
    return ("<div class='scroll'><table class='stack'><thead><tr><th>Negozio</th><th class='n'>Prezzo</th>"
            "<th class='n'>Sped.</th><th class='n'>Totale</th><th>Disponibilità</th><th>Verif.</th></tr></thead>"
            f"<tbody>{rows}</tbody></table></div>")


def card(t, r):
    key = t.get("key")
    title = t.get("summary") or (r or {}).get("summary") or key
    st = status(r) if r else "none"
    cls, label, _ = STATUS[st]
    out = [f'<article class="card" id="{esc(key)}"><div class="meta"><span class="chip {cls}">{label}</span>'
           f'{link(t.get("url"), key) if t.get("url") else esc(key)}</div><h3>{esc(title)}</h3>']
    if not r:
        out.append('<div class="notag">Ricerca non disponibile per questo regalo.</div></article>')
        return "".join(out)
    p = r.get("product") or {}
    bits = [p.get("name"), f"codice {p['code']}" if p.get("code") else None]
    if any(bits):
        out.append(f'<p class="prod">{esc(" · ".join(b for b in bits if b))}</p>')
    b = best(r)
    if b:
        extra = "spedizione inclusa" if total(b) is not None else "+ spedizione"
        out.append(f'<div class="tag"><b>{money(amount(b), b.get("currency"))}</b><span>{extra}</span></div>')
        facts = " · ".join(x for x in (b.get("condition"), b.get("channel"), b.get("availability")) if x)
        out.append(f'<p class="shop">{link(b.get("url"), b.get("shop") or "Negozio")} · {esc(facts)}'
                   f'{"" if b.get("verified") else " · prezzo non letto sulla pagina"}</p>')
    else:
        out.append('<div class="notag">Nessun prezzo verificato</div>')
    if r.get("how_to_buy"):
        out.append(f'<p class="how"><b>Come acquistarlo</b>{esc(r["how_to_buy"])}</p>')
    warns = (r.get("warnings") or []) + [f"Da confermare: {u}" for u in p.get("unconfirmed") or []]
    if warns:
        out.append('<ul class="w">' + "".join(f"<li>{esc(w)}</li>" for w in warns[:3]) + "</ul>")
    if warns[3:]:
        out.append(f"<details><summary>Altri {len(warns) - 3} avvisi</summary><ul class='w'>"
                   + "".join(f"<li>{esc(w)}</li>" for w in warns[3:]) + "</ul></details>")
    if r.get("offers"):
        out.append(f"<details><summary>Tutte le offerte ({len(r['offers'])})</summary>{offers_table(r['offers'])}</details>")
    if p.get("match_notes") or r.get("alternatives"):
        alt = "".join(f"<p>Alternativa: {esc(a)}</p>" for a in r.get("alternatives") or [])
        out.append(f"<details><summary>Dettagli prodotto e alternative</summary>"
                   f"<p>{esc(p.get('match_notes') or '')}</p>{alt}</details>")
    out.append("</article>")
    return "".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tasks", required=True, help="tasks.json written from the Atlassian connector results")
    ap.add_argument("--results", required=True, help="directory with one <KEY>.json per task")
    ap.add_argument("--out", required=True, help="output .html path")
    ap.add_argument("--title", default="Lista dei desideri")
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
    for k in keys:
        t, r = by_key.get(k, {"key": k}), results.get(k)
        (other if r and r.get("category") == "non_acquistabile" else buy).append((t, r))

    totals, no_ship, counts = defaultdict(float), 0, defaultdict(int)
    for _, r in buy:
        counts[status(r) if r else "none"] += 1
        b = best(r)
        if b:
            totals[b.get("currency") or ""] += amount(b)
            no_ship += total(b) is None
    tot = " + ".join(money(v, c) for c, v in totals.items()) or "—"
    found = counts["ok"] + counts["check"]

    peak = max([amount(best(r)) for _, r in buy if best(r)] or [1])
    rows = []
    for t, r in buy:
        st = status(r) if r else "none"
        b = best(r)
        w = round(100 * amount(b) / peak) if b else 0
        val = (money(amount(b), b.get("currency")) + ("" if total(b) is not None else " + sped.")) if b else "—"
        rows.append(f'<div class="row"><a href="#{esc(t["key"])}">{esc(t.get("summary") or t["key"])}</a>'
                    f'<div class="track"><div class="fill" style="width:{max(w, 2) if b else 0}%;'
                    f'background:{STATUS[st][2]}"></div></div><span class="v">{esc(val)}</span></div>')
    legend = "".join(f'<span><i style="background:{c}"></i>{lab} · {counts[k]}</span>'
                     for k, (_, lab, c) in STATUS.items())

    today = f"{date.today():%d/%m/%Y}"
    parts = [
        f'<header class="band top"><div class="wrap"><div><h1>{esc(a.title)}</h1>'
        f'<p>{len(buy)} regali da comprare · prezzi letti il {today} · nessun acquisto effettuato</p></div>'
        f'<div class="sum"><small>Totale migliori offerte</small><div class="big">{esc(tot)}</div>'
        f'<small>{"di cui " + str(no_ship) + " senza spedizione" if no_ship else "spedizioni incluse"}</small>'
        f'<div class="kpis"><span>{found}/{len(buy)} con un prezzo</span><span>{counts["ok"]} pronti</span></div></div>'
        "</div></header>",
        f'<section class="band"><div class="wrap"><h2>Prezzi a confronto</h2><div class="board">{"".join(rows)}</div>'
        f'<div class="legend">{legend}</div></div></section>',
        f'<section class="band" style="padding-top:0"><div class="wrap"><h2>Regalo per regalo</h2>'
        f'<div class="grid">{"".join(card(t, r) for t, r in buy)}</div></div></section>',
    ]
    if other:
        items = "".join(f'<li><b>{esc(t.get("summary") or r.get("summary") or t["key"])}</b>'
                        f'{link(t.get("url"), t["key"]) if t.get("url") else ""}<br>{esc(r.get("how_to_buy") or "")}</li>'
                        for t, r in other)
        parts.append(f'<section class="band" style="padding-top:0"><div class="wrap"><h2>Non da comprare</h2>'
                     f'<ul class="other">{items}</ul></div></section>')
    parts.append(f'<footer class="band"><div class="wrap">Prezzi e disponibilità cambiano: ricontrollali prima di '
                 f'comprare. Report generato il {today} dal plugin jira-wishlist.</div></footer>')

    page = (f'<!doctype html><html lang="it"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<meta name="claude:viewport-fit-sides" content="cover"><title>{esc(a.title)}</title>'
            f'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="{FONTS}">'
            f"<style>{CSS}</style></head><body>{''.join(parts)}</body></html>")
    out = Path(a.out)
    out.write_text(page, encoding="utf-8")
    out.with_suffix(".json").write_text(
        json.dumps([{"task": by_key.get(k, {"key": k}), "result": results.get(k)} for k in keys],
                   indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Report: {out}  ({found}/{len(buy)} con prezzo, totale {tot})")
    for b in bad:
        print(f"WARNING invalid result {b}", file=sys.stderr)


if __name__ == "__main__":
    main()
