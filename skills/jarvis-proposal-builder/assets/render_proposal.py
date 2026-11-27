#!/usr/bin/env python3
"""Render a client proposal from proposal.json into one fixed, one page design.
Usage: python3 render_proposal.py proposal.json out.html
Standard library only. Exits with errors (and writes nothing) if a limit is broken.
"""
import json, sys, html, re

LIMITS = {"title": 8, "overview": 45, "problem_text": 20, "build_text": 20,
          "timeline_text": 12, "calc": 55, "next_step": 30, "phase1_text": 18, "scope": 30, "needs": 15}

def words(s): return len(str(s).split())
def e(s): return html.escape(str(s), quote=True)
def money(n, cur):
    n = float(n)
    s = f"{n:,.0f}" if n == int(n) else f"{n:,.2f}"
    sym = {"USD": "$", "AUD": "$", "CAD": "$", "NZD": "$", "GBP": "£", "EUR": "€"}.get(cur, "")
    return f"{sym}{s}" if sym else f"{s} {cur}"

def check(d):
    errs = []
    need = ["agency", "client", "date", "title", "overview", "problems", "build", "timeline", "costs"]
    for k in need:
        if not d.get(k): errs.append(f"missing: {k}")
    if errs: return errs
    if words(d["title"]) > LIMITS["title"]: errs.append("title over 8 words")
    if words(d["overview"]) > LIMITS["overview"]: errs.append(f"overview over {LIMITS['overview']} words")
    if not 1 <= len(d["problems"]) <= 2: errs.append("problems: 1 or 2 items")
    for p in d["problems"]:
        if words(p.get("text", "")) > LIMITS["problem_text"]: errs.append(f"problem text over {LIMITS['problem_text']} words: {p.get('unit','')}")
    if not 2 <= len(d["build"]) <= 4: errs.append("build: 2 to 4 parts")
    for b in d["build"]:
        if words(b.get("text", "")) > LIMITS["build_text"]: errs.append(f"build text over {LIMITS['build_text']} words: {b.get('name','')}")
    if not 2 <= len(d["timeline"]) <= 4: errs.append("timeline: 2 to 4 stages")
    for t in d["timeline"]:
        if words(t.get("text", "")) > LIMITS["timeline_text"]: errs.append(f"timeline text over 12 words: {t.get('name','')}")
    if d.get("calc") and words(d["calc"]) > LIMITS["calc"]: errs.append(f"calculation over {LIMITS['calc']} words")
    c = d["costs"]
    for k in ["build_price", "currency", "payment"]:
        if c.get(k) in (None, ""): errs.append(f"missing costs.{k}")
    if sum(words(d.get(k, "")) for k in ["connects", "people_decide", "not_included"]) > LIMITS["scope"]: errs.append(f"connects, people decide and not included together over {LIMITS['scope']} words")
    if d.get("needs") and words(d["needs"]) > LIMITS["needs"]: errs.append(f"needed from you over {LIMITS['needs']} words")
    ph = c.get("phase1")
    if ph:
        for k in ["name", "text", "build_price"]:
            if ph.get(k) in (None, ""): errs.append(f"missing costs.phase1.{k}")
        if words(ph.get("name", "")) > 6: errs.append("phase1 name over 6 words")
        if words(ph.get("text", "")) > LIMITS["phase1_text"]: errs.append(f"phase1 text over {LIMITS['phase1_text']} words")
        try:
            if float(ph["build_price"]) >= float(c["build_price"]): errs.append("phase1 price must be lower than the full build")
        except (KeyError, ValueError, TypeError): pass
    if d.get("next_step") and words(d["next_step"]) > LIMITS["next_step"]: errs.append(f"next step over {LIMITS['next_step']} words")
    txt = json.dumps(d, ensure_ascii=False)
    if "\u2014" in txt or "\u2013" in txt: errs.append("remove em or en dashes")
    if re.search(r"\[(FILL|TBC|TODO)", txt, re.I): errs.append("placeholder left in")
    color = d["agency"].get("brand_color", "#1D4ED8")
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color): errs.append("brand_color must be #RRGGBB")
    return errs

def render(d):
    a, cl, c = d["agency"], d["client"], d["costs"]
    cur = c["currency"]; brand = a.get("brand_color", "#1D4ED8")
    mark = (f'<img src="{e(a["logo_url"])}" alt="{e(a["name"])}" class="logo-img">'
            if a.get("logo_url") else f'<span class="mark">{e(a["name"][:1].upper())}</span>')
    who = e(cl["contact_name"]) if cl.get("contact_name") else e(cl["business"])
    # summary strip
    cells = []
    pc = d.get("problem_cost_year")
    if pc:
        cells.append(f'<div class="cell"><div class="k">Current cost</div><div class="v">{money(pc,cur)}</div><div class="s">a year, agreed on our call</div></div>')
    pct = f' <span class="pct">{float(c["build_price"]) / float(pc) * 100:.1f}% of one year</span>' if pc else ''
    cells.append(f'<div class="cell"><div class="k">Investment</div><div class="v">{money(c["build_price"],cur)}</div><div class="s">once, for the full build{pct}</div></div>')
    cells.append(f'<div class="cell"><div class="k">Live in</div><div class="v">{e(d["timeline"][-1]["when"])}</div><div class="s">{e(d["timeline"][-1]["name"])}</div></div>')
    summary = f'<div class="summary">{"".join(cells)}</div>'
    facts = "".join(f'<div class="fact"><div class="n">{e(p["number"])}</div><div class="u">{e(p["unit"])}</div><p>{e(p["text"])}</p></div>' for p in d["problems"])
    calc = f'<p class="calc">{e(d["calc"])}</p>' if d.get("calc") else ""
    build = "".join(f'<li><span class="k">{i:02d}</span><p><b>{e(b["name"])}</b>{e(b["text"])}</p></li>' for i, b in enumerate(d["build"], 1))
    sc = []
    if d.get("connects"): sc.append(f'<span><b>Connects to</b> {e(d["connects"])}</span>')
    if d.get("people_decide"): sc.append(f'<span><b>People decide</b> {e(d["people_decide"])}</span>')
    if d.get("not_included"): sc.append(f'<span><b>Not included</b> {e(d["not_included"])}</span>')
    scope = f'<p class="scope">{"".join(sc)}</p>' if sc else ""
    weeks = "".join(f'<div class="wk"><i></i><div class="w">{e(t["when"])}</div><b>{e(t["name"])}</b><p>{e(t["text"])}</p></div>' for t in d["timeline"])
    needs = f'<p class="needs"><b>Needed from you</b> {e(d["needs"])}</p>' if d.get("needs") else ""
    ph = c.get("phase1")
    rows = f'<tr class="main"><td>{"Full build" if ph else "Build"}</td><td>{money(c["build_price"],cur)} <small>{e(cur)}</small></td></tr>'
    if ph:
        rows += f'<tr class="opt"><td>Or start with: {e(ph["name"])}<small class="d">{e(ph["text"])}</small></td><td>{money(ph["build_price"],cur)} <small>{e(cur)}</small></td></tr>'
    rows += f'<tr><td>Payment</td><td>{e(c["payment"])}</td></tr>'
    if c.get("running_monthly") not in (None, ""):
        rows += f'<tr><td>Running costs{": " + e(c["running_what"]) if c.get("running_what") else ""}</td><td>About {money(c["running_monthly"],cur)} a month</td></tr>'
    if c.get("support"): rows += f'<tr><td>Support</td><td>{e(c["support"])}</td></tr>'
    nxt = f'<div class="next"><div class="k">Next step</div><p>{e(d["next_step"])}</p></div>' if d.get("next_step") else ""
    foot_l = e(", ".join(x for x in [a["name"], a.get("location", "")] if x))
    foot_r = e(a.get("contact", ""))
    css = CSS.replace("--brand:#1D4ED8", f"--brand:{brand}")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Proposal for {e(cl["business"])}</title>
{FONTS}
<style>{css}</style>
</head>
<body>
<article class="doc">
  <div class="top">
    <div class="agency">{mark}<span>{e(a["name"])}</span></div>
    <div class="meta"><span class="eyebrow">Proposal</span><br>Prepared for {who} by {e(d.get("prepared_by", a["name"]))}<br>{e(d["date"])}</div>
  </div>
  <header class="hero">
    <div class="for">For {e(cl["business"])}</div>
    <h1>{e(d["title"])}</h1>
    <p class="lead">{e(d["overview"])}</p>
  </header>
  <!-- FILL: summary has 3 cells (current cost, investment with percent of one year, live in = last timeline stage). Drop the current cost cell and the percent if there is no agreed cost. -->
  {summary}
  <!-- FILL: one div.fact per problem (1 or 2). calc paragraph only if the owner gave the figures. -->
  <section class="row"><div class="label"><span class="no">01</span>The problem</div><div><div class="facts">{facts}</div>{calc}</div></section>
  <!-- FILL: one li per build part (2 to 4), numbered 01 to 04. -->
  <section class="row"><div class="label"><span class="no">02</span>What we build</div><div><ol class="build">{build}</ol>{scope}</div></section>
  <!-- FILL: one div.wk per stage (2 to 4); set repeat(N,1fr) to the number of stages. -->
  <section class="row"><div class="label"><span class="no">03</span>Timeline</div><div><div class="weeks" style="grid-template-columns:repeat({len(d["timeline"])},1fr)">{weeks}</div>{needs}</div></section>
  <!-- FILL: tr.opt only if there is a phase 1. -->
  <section class="row"><div class="label"><span class="no">04</span>Investment</div><div><table class="costs">{rows}</table>{nxt}</div></section>
  <footer><span>{foot_l}</span><span>{foot_r}</span></footer>
</article>
</body>
</html>"""

def main():
    if len(sys.argv) != 3: sys.exit("Usage: python3 render_proposal.py proposal.json out.html")
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    errs = check(d)
    if errs:
        print("NOT RENDERED. Fix these:"); [print(" - " + x) for x in errs]; sys.exit(1)
    open(sys.argv[2], "w", encoding="utf-8").write(render(d))
    print("Rendered " + sys.argv[2])

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600&family=Newsreader:opsz,wght@6..72,300;6..72,400&display=swap" rel="stylesheet">'
CSS = """
:root{
  --brand:#1D4ED8;
  --ink:#0F1720; --ink-2:#4A5361; --ink-3:#8A92A0; --line:#E6E8EC; --soft:#F7F7F5; --paper:#FFFFFF; --page:#EEEEEA;
  --sans:'Hanken Grotesk', Arial, Helvetica, sans-serif; --serif:'Newsreader', Georgia, serif; color-scheme: light;
}
*{box-sizing:border-box}
body{margin:0;background:var(--page);color:var(--ink);font-family:var(--sans);font-size:13.5px;line-height:1.55;-webkit-font-smoothing:antialiased;
  padding:max(28px, env(safe-area-inset-top, 0px)) 16px max(40px, env(safe-area-inset-bottom, 0px))}
.doc{max-width:794px;margin:0 auto;background:var(--paper);padding:56px 64px 36px;box-shadow:0 1px 2px rgba(15,23,32,.04),0 12px 40px rgba(15,23,32,.06)}
p{margin:0}
.top{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;padding-bottom:22px;border-bottom:1px solid var(--line)}
.agency{display:flex;align-items:center;gap:10px;font-weight:600;font-size:14px;letter-spacing:.01em}
.mark{width:26px;height:26px;border-radius:50%;background:var(--brand);color:#fff;display:grid;place-items:center;font-weight:600;font-size:12px}
.logo-img{height:26px;width:auto}
.meta{font-size:12px;color:var(--ink-3);text-align:right;line-height:1.6}
.eyebrow,.for,.label,.cell .k,.next .k{font-size:10.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase}
.eyebrow{color:var(--ink)}
.hero{padding:34px 0 26px}
.for{color:var(--brand)}
h1{font-family:var(--serif);font-weight:300;font-size:40px;line-height:1.08;letter-spacing:-.015em;margin:10px 0 14px;max-width:18ch}
.lead{font-size:14.5px;color:var(--ink-2);max-width:60ch}
.summary{display:grid;grid-template-columns:repeat(auto-fit,minmax(0,1fr));border-top:1px solid var(--ink);border-bottom:1px solid var(--line)}
.cell{padding:14px 18px 16px 0}
.cell + .cell{padding-left:18px;border-left:1px solid var(--line)}
.cell .k{color:var(--ink-3)}
.cell .v{font-family:var(--serif);font-size:30px;line-height:1.1;margin-top:6px;font-variant-numeric:lining-nums tabular-nums}
.cell .s{font-size:11.5px;color:var(--ink-3);margin-top:2px}
.pct{display:block;color:var(--brand);font-weight:600}
.row{display:grid;grid-template-columns:140px 1fr;gap:28px;padding:22px 0;border-bottom:1px solid var(--line)}
.label{color:var(--ink);padding-top:3px}
.label .no{display:block;font-family:var(--serif);font-size:15px;font-weight:400;letter-spacing:0;color:var(--brand);margin-bottom:4px}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:26px}
.fact .n{font-family:var(--serif);font-size:30px;line-height:1;font-variant-numeric:lining-nums}
.fact .u{font-size:11.5px;color:var(--ink-3);margin:5px 0 6px}
.fact p{color:var(--ink-2)}
.calc{margin-top:14px;padding-top:12px;border-top:1px dashed var(--line);font-size:12px;color:var(--ink-3);font-variant-numeric:tabular-nums}
.build{list-style:none;margin:0;padding:0}
.build li{display:grid;grid-template-columns:30px 1fr;gap:8px;padding:9px 0;border-top:1px solid var(--line)}
.build li:first-child{border-top:0;padding-top:0}
.build .k{font-family:var(--serif);font-size:15px;color:var(--brand);line-height:1.4}
.build b{display:block;font-weight:600;color:var(--ink);margin-bottom:1px}
.build li p{color:var(--ink-2)}
.scope{margin-top:12px;font-size:12px;color:var(--ink-3);display:flex;flex-wrap:wrap;gap:4px 18px}
.scope b{color:var(--ink-2);font-weight:600}
.weeks{display:grid;gap:18px;position:relative}
.wk{position:relative;padding-top:16px}
.wk::before{content:"";position:absolute;top:4px;left:0;right:-18px;height:1px;background:var(--line)}
.wk:last-child::before{right:0}
.wk i{position:absolute;top:0;left:0;width:9px;height:9px;border-radius:50%;background:var(--paper);border:1.5px solid var(--brand)}
.wk:last-child i{background:var(--brand)}
.wk .w{font-size:11px;color:var(--ink-3);letter-spacing:.04em}
.wk b{display:block;font-weight:600;margin:1px 0 2px}
.wk p{color:var(--ink-2);font-size:12.5px}
.needs{margin-top:14px;font-size:12px;color:var(--ink-3)}
.needs b{color:var(--ink-2);font-weight:600;margin-right:4px}
.costs{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
.costs td{padding:9px 0;border-bottom:1px solid var(--line);color:var(--ink-2);vertical-align:top}
.costs td:last-child{text-align:right;color:var(--ink);font-weight:500;padding-left:16px;white-space:nowrap}
.costs small{font-size:10.5px;color:var(--ink-3);font-weight:500}
.costs tr.main td{color:var(--ink);font-weight:600;font-size:16px;padding-top:0}
.costs tr.main td:last-child{font-family:var(--serif);font-weight:400;font-size:22px}
.costs tr.opt td{background:var(--soft)}
.costs tr.opt td:first-child{padding-left:12px;border-left:2px solid var(--brand)}
.costs tr.opt td:last-child{padding-right:12px}
.costs tr.opt small.d{display:block;font-size:11.5px;margin-top:2px;font-weight:400;white-space:normal}
.next{margin-top:16px;display:grid;grid-template-columns:auto 1fr;gap:14px;align-items:baseline}
.next .k{color:var(--brand)}
.next p{color:var(--ink)}
.next p::first-letter{text-transform:uppercase}
footer{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:20px;font-size:11px;color:var(--ink-3);letter-spacing:.02em}
@media (max-width:700px){
  .doc{padding:30px 22px 26px}
  h1{font-size:30px}
  .top{flex-direction:column}.meta{text-align:left}
  .summary{grid-template-columns:1fr}
  .cell,.cell + .cell{padding:12px 0;border-left:0;border-top:1px solid var(--line)}
  .cell:first-child{border-top:0}
  .row{grid-template-columns:1fr;gap:10px}
  .facts,.weeks{grid-template-columns:1fr !important}
  .wk::before{display:none}
  .next{grid-template-columns:1fr;gap:4px}
}
@media print{
  @page{size:A4;margin:0}
  body{padding:0;background:#fff;font-size:11px;line-height:1.38}
  .doc{max-width:none;width:210mm;height:296mm;overflow:hidden;padding:10mm 14mm 6mm;box-shadow:none}
  .top{padding-bottom:9px}
  .agency{font-size:12.5px}.meta{font-size:10.5px;line-height:1.45}
  .eyebrow,.for,.label,.cell .k,.next .k{font-size:9.5px}
  .hero{padding:11px 0 9px}
  h1{font-size:25px;margin:4px 0 6px}
  .lead{font-size:11.5px}
  .cell{padding:7px 12px 8px 0}.cell + .cell{padding-left:12px}
  .cell .v{font-size:20px;margin-top:2px}
  .cell .s{font-size:10px}
  .row{padding:7px 0;gap:18px;grid-template-columns:104px 1fr}
  .label .no{font-size:13px;margin-bottom:1px}
  .fact .n{font-size:20px}
  .fact .u{font-size:10px;margin:3px 0 3px}
  .facts{gap:16px}
  .calc{margin-top:6px;padding-top:5px;font-size:10px}
  .build li{padding:3px 0;grid-template-columns:24px 1fr}
  .build .k{font-size:12.5px}
  .scope,.needs{margin-top:5px;font-size:10px}
  .wk{padding-top:12px}
  .wk .w{font-size:9.5px}
  .wk p{font-size:10.5px}
  .costs td{padding:3px 0}
  .costs tr.main td{font-size:13px}.costs tr.main td:last-child{font-size:16px}
  .costs tr.opt small.d{font-size:10px}
  .next{margin-top:7px}
  footer{margin-top:7px;font-size:10px}
  *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
}
"""

if __name__ == '__main__':
    main()
