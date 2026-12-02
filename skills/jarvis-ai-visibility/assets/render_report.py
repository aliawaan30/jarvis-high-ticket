# Jarvis AI Visibility: premium one page report renderer.
# Plain code, Python 3 standard library only.
#
# Usage:
#   python3 render_report.py report.json report.html
#
# report.json "type" is "snapshot" (for a prospect) or "monthly" (for a Care client).
# The page is one self contained HTML file: no external files, fonts or scripts.
# It fits one A4 page when printed (Print, Save as PDF) and reads well on a phone.
# The script refuses to render if a required field is missing, a text is too long,
# a [bracket] placeholder is left in, or the text has an em or en dash.

import sys, json, html, re

LIMITS = {
    "headline": 90, "title": 40, "proof": 110, "why": 75, "fix": 75, "timeline": 150,
    "prompt": 56, "moved": 330, "did": 95, "next": 95, "kpi_label": 22, "kpi_source": 34,
    "ai_detail": 150, "comp_name": 26, "named": 56, "service": 40, "contact": 90,
}


def fail(msg):
    print("NOT RENDERED: " + msg)
    sys.exit(1)


def check_text(label, value, limit=None, required=True):
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            fail(f"{label} is missing")
        return ""
    value = str(value).strip()
    if "\u2014" in value or "\u2013" in value:
        fail(f"{label} has an em or en dash; use a comma or a full stop")
    if re.search(r"\[[^\]]*\]", value):
        fail(f"{label} still has a [bracket] placeholder: {value}")
    if limit and len(value) > limit:
        fail(f"{label} is {len(value)} characters, the limit is {limit}: {value}")
    return value


def e(s):
    return html.escape(str(s), quote=True)


def safe_url(u):
    u = (u or "").strip()
    return u if re.match(r"^https?://[^\s\"'<>]+$", u) else ""


def domain(u):
    m = re.match(r"^https?://(?:www\.)?([^/]+)", u or "")
    return m.group(1) if m else ""


def brand_colours(hexcol):
    if not re.match(r"^#[0-9a-fA-F]{6}$", hexcol or ""):
        hexcol = "#1D4ED8"
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5))

    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    lum = 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)
    # Text on the brand colour: white if it reads, else near black.
    on = "#FFFFFF" if (1.05 / (lum + 0.05)) >= 4.5 else "#101828"
    # Brand used as text on white must reach 4.5:1; darken until it does.
    dr, dg, db = r, g, b
    for _ in range(20):
        l2 = 0.2126 * lin(dr) + 0.7152 * lin(dg) + 0.0722 * lin(db)
        if 1.05 / (l2 + 0.05) >= 4.5:
            break
        dr, dg, db = dr * 0.88, dg * 0.88, db * 0.88
    text = "#%02X%02X%02X" % (round(dr * 255), round(dg * 255), round(db * 255))
    return hexcol.upper(), on, text


def band(score):
    if score >= 80:
        return "Strong", "good"
    if score >= 60:
        return "Visible but losing", "mid"
    if score >= 40:
        return "Leaking", "warn"
    return "Invisible", "bad"


def ring(score, size=118, stroke=10):
    r = (size - stroke) / 2
    c = 2 * 3.14159265 * r
    off = c * (1 - max(0, min(100, score)) / 100)
    return (f'<svg class="ring" width="{size}" height="{size}" viewBox="0 0 {size} {size}" role="img" '
            f'aria-label="Score {score} out of 100">'
            f'<circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="var(--track)" stroke-width="{stroke}"/>'
            f'<circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="var(--brand)" stroke-width="{stroke}" '
            f'stroke-linecap="round" stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}" '
            f'transform="rotate(-90 {size/2} {size/2})"/>'
            f'<text x="50%" y="50%" text-anchor="middle" dy="0.1em" class="ring-n">{score}</text>'
            f'<text x="50%" y="50%" text-anchor="middle" dy="1.75em" class="ring-d">out of 100</text></svg>')


def header(d, label):
    a = d["agency"]
    name = check_text("agency.name", a.get("name"), 40)
    mark = check_text("agency.logo_text", a.get("logo_text") or "".join(w[0] for w in name.split()[:2]).upper(), 3)
    return (f'<header class="top"><div class="agency"><span class="mark">{e(mark)}</span>'
            f'<span class="aname">{e(name)}</span></div>'
            f'<div class="meta"><span class="kind">{e(label)}</span><span>{e(check_text("date", d.get("date"), 30))}</span></div></header>')


def footer(d, note):
    a = d["agency"]
    contact = check_text("agency.contact", a.get("contact"), LIMITS["contact"])
    return f'<footer><span>{e(contact)}</span><span>{e(note)}</span></footer>'


def snapshot(d):
    b = d["business"]
    bname = check_text("business.name", b.get("name"), 40)
    city = check_text("business.city", b.get("city"), 30)
    service = check_text("business.service", b.get("service"), LIMITS["service"])
    score = int(d.get("score", -1))
    checked = int(d.get("checked", -1))
    if not 0 <= score <= 100 or not 1 <= checked <= 100:
        fail("score must be 0 to 100 and checked 1 to 100")
    bl, bc = band(score)
    headline = check_text("headline", d.get("headline"), LIMITS["headline"])

    cats = d.get("categories") or []
    if len(cats) != 6:
        fail("categories must list all 6 groups (use null score for not checked)")
    cat_rows = ""
    for c in cats:
        nm = check_text("category name", c.get("name"), 24)
        mx = int(c.get("max", 0))
        sc = c.get("score")
        if sc is None:
            cat_rows += f'<div class="cat"><span>{e(nm)}</span><span class="bar"><i style="width:0"></i></span><span class="nc">not checked</span></div>'
        else:
            sc = int(sc)
            pct = 0 if mx == 0 else round(100 * sc / mx)
            cat_rows += (f'<div class="cat"><span>{e(nm)}</span><span class="bar"><i style="width:{pct}%"></i></span>'
                         f'<span class="num">{sc}/{mx}</span></div>')

    ai = d.get("ai_answers") or []
    if not 1 <= len(ai) <= 3:
        fail("ai_answers must have 1 to 3 real runs")
    ai_html = ""
    for x in ai:
        eng = check_text("ai engine", x.get("engine"), 22)
        pr = check_text("ai prompt", x.get("prompt"), LIMITS["prompt"])
        named = bool(x.get("named"))
        pos = x.get("position")
        others = check_text("ai named_list", ", ".join(x.get("named_list") or []), LIMITS["named"], required=False)
        pill = (f'<span class="pill ok">Named{(" #" + str(int(pos))) if pos else ""}</span>' if named
                else '<span class="pill no">Not named</span>')
        ai_html += (f'<div class="ai"><div class="ai-top"><span class="eng">{e(eng)}</span>{pill}</div>'
                    f'<p class="q">"{e(pr)}"</p>'
                    + (f'<p class="who">Named: {e(others)}</p>' if others else "") + '</div>')

    comps = d.get("competitors") or []
    if not 2 <= len(comps) <= 4 or sum(1 for c in comps if c.get("you")) != 1:
        fail("competitors must have 2 to 4 rows with exactly one marked you: true")
    rows = ""
    for c in comps:
        cn = check_text("competitor name", c.get("name"), LIMITS["comp_name"])
        rating = c.get("rating")
        rows += (f'<tr class="{"you" if c.get("you") else ""}"><td>{e(cn)}{" <em>you</em>" if c.get("you") else ""}</td>'
                 f'<td>{e(rating) if rating is not None else "n/a"}</td><td>{e(c.get("reviews", "n/a"))}</td>'
                 f'<td>{e(c.get("last30", "n/a"))}</td></tr>')

    gaps = d.get("gaps") or []
    if len(gaps) != 3:
        fail("gaps must have exactly 3 items")
    gaps_html = ""
    for i, g in enumerate(gaps, 1):
        t = check_text("gap title", g.get("title"), LIMITS["title"])
        p = check_text("gap proof", g.get("proof"), LIMITS["proof"])
        w = check_text("gap why", g.get("why"), LIMITS["why"])
        u = safe_url(g.get("source_url"))
        src = f' <a href="{e(u)}">{e(domain(u))}</a>' if u else ""
        gaps_html += (f'<div class="gap"><span class="gn">{i}</span><div><h4>{e(t)}</h4>'
                      f'<p>{e(p)}{src}</p><p class="why">Why it matters: {e(w)}</p></div></div>')

    fixes = d.get("fixes") or []
    if len(fixes) != 3:
        fail("fixes must have exactly 3 items")
    fixes_html = "".join(f"<li>{e(check_text('fix', f, LIMITS['fix']))}</li>" for f in fixes)
    timeline = check_text("timeline", d.get("timeline"), LIMITS["timeline"])

    body = f'''
{header(d, "AI Visibility Snapshot")}
<h1>How {e(bname)} shows up when {e(city)} searches</h1>
<p class="lead">{e(headline)} <span class="muted">Checked for "{e(service)} in {e(city)}".</span></p>
<section class="scorebox">
  <div class="score">{ring(score)}<div><p class="band {bc}">{e(bl)}</p><p class="small">Checked {checked} of 100 points. The rest needs access to your accounts.</p></div></div>
  <div class="cats">{cat_rows}</div>
</section>
<section class="two">
  <div><h3>What AI assistants answer</h3>{ai_html}</div>
  <div><h3>You and the top of the map</h3>
    <table class="comp"><thead><tr><th>Business</th><th>Rating</th><th>Reviews</th><th>New, 30 days</th></tr></thead><tbody>{rows}</tbody></table>
  </div>
</section>
<section><h3>The 3 biggest gaps</h3><div class="gaps">{gaps_html}</div></section>
<section class="two last">
  <div><h3>The first 3 fixes</h3><ol class="fixes">{fixes_html}</ol></div>
  <div class="note"><h3>Honest timeline</h3><p>{e(timeline)}</p></div>
</section>
{footer(d, "Every point has a source. Ask us for any of them.")}'''
    return f"{bname}: AI Visibility Snapshot", body


def monthly(d):
    b = d["business"]
    bname = check_text("business.name", b.get("name"), 40)
    month = check_text("month", d.get("month"), 24)
    headline = check_text("headline", d.get("headline"), LIMITS["headline"])
    score = int(d.get("score", -1))
    if not 0 <= score <= 100:
        fail("score must be 0 to 100")
    delta = int(d.get("score_delta", 0))
    bl, bc = band(score)

    kpis = d.get("kpis") or []
    if not 3 <= len(kpis) <= 4:
        fail("kpis must have 3 or 4 items")
    k_html = ""
    for k in kpis:
        lab = check_text("kpi label", k.get("label"), LIMITS["kpi_label"])
        val = check_text("kpi value", k.get("value"), 10)
        dl = check_text("kpi delta", k.get("delta"), 12, required=False)
        src = check_text("kpi source", k.get("source"), LIMITS["kpi_source"])
        cls = "up" if k.get("good") is True else ("down" if k.get("good") is False else "flat")
        k_html += (f'<div class="kpi"><p class="kl">{e(lab)}</p><p class="kv">{e(val)}</p>'
                   + (f'<p class="kd {cls}">{e(dl)} vs last month</p>' if dl else "")
                   + f'<p class="ks">{e(src)}</p></div>')

    trend = d.get("ai_trend") or []
    if not 1 <= len(trend) <= 6:
        fail("ai_trend must have 1 to 6 months")
    top = max(10, max(max(0, min(100, int(t.get("rate", 0)))) for t in trend))
    cols = ""
    for i, t in enumerate(trend):
        lab = check_text("trend month", t.get("month"), 4)
        rate = max(0, min(100, int(t.get("rate", 0))))
        h = max(3, round(100 * rate / top))
        cols += (f'<div class="col"><span class="bv">{rate}%</span><span class="bt"><i class="{"cur" if i == len(trend) - 1 else "old"}" '
                 f'style="height:{h}%"></i></span><span class="bl">{e(lab)}</span></div>')
    chart = f'<div class="trend" role="img" aria-label="Share of AI answers that named you, by month">{cols}</div>'
    ai_detail = check_text("ai_detail", d.get("ai_detail"), LIMITS["ai_detail"])

    did = d.get("did") or []
    if not 2 <= len(did) <= 5:
        fail("did must have 2 to 5 items")
    did_html = ""
    for x in did:
        t = check_text("did", x.get("text"), LIMITS["did"])
        u = safe_url(x.get("url"))
        did_html += f'<li>{e(t)}' + (f' <a href="{e(u)}">{e(domain(u))}</a>' if u else "") + '</li>'
    moved = check_text("moved", d.get("moved"), LIMITS["moved"])
    nxt = d.get("next") or []
    if len(nxt) != 3:
        fail("next must have exactly 3 items")
    next_html = "".join(f"<li>{e(check_text('next', n, LIMITS['next']))}</li>" for n in nxt)
    sign = "+" if delta > 0 else ""

    body = f'''
{header(d, "Monthly visibility report")}
<h1>{e(bname)}: {e(month)}</h1>
<p class="lead">{e(headline)}</p>
<section class="kpis">{k_html}</section>
<section class="two">
  <div><h3>How often AI assistants name you</h3>{chart}<p class="small">{e(ai_detail)}</p></div>
  <div class="score mini">{ring(score, 104, 9)}<div><p class="band {bc}">{e(bl)}</p><p class="small">Visibility Score {sign}{delta} since last month.</p></div></div>
</section>
<section class="two">
  <div><h3>What we did</h3><ul class="did">{did_html}</ul></div>
  <div><h3>What moved and why</h3><p>{e(moved)}</p></div>
</section>
<section class="last"><h3>Next month</h3><ol class="fixes">{next_html}</ol></section>
{footer(d, "Numbers come from the sources shown. Ask us for any of them.")}'''
    return f"{bname}: {month} visibility report", body


CSS = """
:root{--brand:%(brand)s;--on-brand:%(on)s;--brand-text:%(btext)s;--ink:#14213D;--ink-2:#4B5568;--ink-3:#7A8599;
--line:#E3E7ED;--sunk:#F5F7FA;--track:#E8ECF2;--paper:#fff;--page:#EEF1F5;--good:#0F7B4F;--bad:#B42318;--warn:#B54708}
*{box-sizing:border-box}html,body{margin:0}
body{background:var(--page);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;color:var(--ink);padding:28px 14px}
.doc{max-width:880px;margin:0 auto;background:var(--paper);border-radius:14px;padding:40px 46px 30px;box-shadow:0 1px 2px rgba(20,33,61,.06),0 12px 40px rgba(20,33,61,.08)}
.top{display:flex;justify-content:space-between;align-items:center;gap:16px;padding-bottom:14px;border-bottom:1px solid var(--line)}
.agency{display:flex;align-items:center;gap:10px;font-weight:600}
.mark{display:inline-grid;place-items:center;width:34px;height:34px;border-radius:8px;background:var(--brand);color:var(--on-brand);font-size:13px;letter-spacing:.04em}
.meta{display:flex;flex-direction:column;align-items:flex-end;font-size:12px;color:var(--ink-3)}
.kind{color:var(--brand-text);font-weight:600;text-transform:uppercase;letter-spacing:.08em;font-size:11px}
h1{font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;font-weight:600;font-size:31px;line-height:1.15;letter-spacing:-.01em;margin:22px 0 8px}
.lead{font-size:16px;color:var(--ink-2);margin:0 0 18px}.muted{color:var(--ink-3);font-size:13px}
h3{font-size:11px;text-transform:uppercase;letter-spacing:.09em;color:var(--ink-3);margin:0 0 10px;font-weight:600}
h4{margin:0 0 3px;font-size:14.5px}
section{margin-top:20px}
.scorebox{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:28px;align-items:center;background:var(--sunk);border-radius:12px;padding:18px 22px}
.score{display:flex;align-items:center;gap:16px}.score.mini{justify-content:center}
.ring-n{font:700 30px/1 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;fill:var(--ink)}
.ring-d{font-size:10px;fill:var(--ink-3)}
.band{font-weight:700;font-size:17px;margin:0 0 4px}.band.good{color:var(--good)}.band.mid{color:var(--brand-text)}.band.warn{color:var(--warn)}.band.bad{color:var(--bad)}
.small{font-size:12px;color:var(--ink-3);margin:0}
.cat{display:grid;grid-template-columns:118px 1fr 82px;align-items:center;gap:10px;font-size:12.5px;padding:3px 0}
.bar{height:7px;background:var(--track);border-radius:4px;overflow:hidden}.bar i{display:block;height:100%%;background:var(--brand);border-radius:4px}
.num{text-align:right;font-variant-numeric:tabular-nums;color:var(--ink-2)}.nc{text-align:right;color:var(--ink-3);font-size:11px;white-space:nowrap}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:26px}
.ai{border:1px solid var(--line);border-radius:10px;padding:9px 12px;margin-bottom:8px}
.ai-top{display:flex;justify-content:space-between;align-items:center}
.eng{font-weight:600;font-size:13px}.q{margin:4px 0 2px;font-size:13px;color:var(--ink-2)}.who{margin:0;font-size:12px;color:var(--ink-3)}
.pill{font-size:11px;font-weight:600;border-radius:99px;padding:2px 9px}.pill.no{background:#FEECEB;color:var(--bad)}.pill.ok{background:#E3F4EC;color:var(--good)}
table.comp{width:100%%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}
.comp th{font-size:11px;font-weight:600;color:var(--ink-3);text-align:right;padding:0 0 6px 10px;border-bottom:1px solid var(--line);white-space:nowrap}
.comp th:first-child,.comp td:first-child{text-align:left}
.comp td{padding:8px 0 8px 10px;border-bottom:1px solid var(--line);text-align:right;color:var(--ink-2)}.comp td:first-child{padding-left:0}
.comp tr.you td{color:var(--ink);font-weight:600;background:linear-gradient(var(--sunk),var(--sunk))}
.comp em{font-style:normal;font-size:10px;font-weight:600;color:var(--on-brand);background:var(--brand);border-radius:4px;padding:1px 5px;margin-left:6px;vertical-align:1px}
.gaps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.gap{display:flex;gap:10px;border-top:3px solid var(--brand);padding-top:10px}
.gap p{margin:0 0 4px;font-size:12.5px;color:var(--ink-2)}.gap .why{color:var(--ink)}
.gn{font:600 22px/1 "Iowan Old Style",Georgia,serif;color:var(--brand-text)}
a{color:var(--brand-text);text-decoration:none;font-weight:600}
.fixes,.did{margin:0;padding-left:18px}.fixes li,.did li{margin-bottom:5px;color:var(--ink-2)}
.note{background:var(--sunk);border-radius:12px;padding:14px 16px}.note p{margin:0;color:var(--ink-2);font-size:13px}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.kpi{background:var(--sunk);border-radius:12px;padding:12px 14px}
.kl{margin:0;font-size:11.5px;color:var(--ink-3);font-weight:600}.kv{margin:2px 0;font-size:26px;font-weight:700;font-variant-numeric:tabular-nums}
.kd{margin:0;font-size:12px;font-weight:600}.kd.up{color:var(--good)}.kd.down{color:var(--bad)}.kd.flat{color:var(--ink-3)}
.ks{margin:4px 0 0;font-size:10.5px;color:var(--ink-3)}
.trend{display:flex;align-items:stretch;gap:14px;height:150px;margin-bottom:8px}
.col{flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;min-width:0}
.bt{flex:1;width:100%%;max-width:56px;display:flex;align-items:flex-end;border-bottom:1px solid var(--line)}
.bt i{display:block;width:100%%;border-radius:5px 5px 0 0}.bt i.old{background:var(--track)}.bt i.cur{background:var(--brand)}
.bv{font-size:12px;font-weight:600;color:var(--ink-2);font-variant-numeric:tabular-nums}.bl{font-size:11.5px;color:var(--ink-3)}
footer{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:22px;padding-top:12px;border-top:1px solid var(--line);font-size:11.5px;color:var(--ink-3)}
@media (max-width:720px){.doc{padding:26px 20px}.top{align-items:flex-start}.kind{font-size:10px;white-space:nowrap}h1{font-size:25px}.scorebox,.two{grid-template-columns:1fr}.gaps{grid-template-columns:1fr}.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.cat{grid-template-columns:100px 1fr 58px}}
@media print{
 @page{size:A4;margin:0}
 body{padding:0;background:#fff;font-size:12.5px}
 .doc{max-width:none;width:210mm;height:296mm;overflow:hidden;border-radius:0;box-shadow:none;padding:11mm 14mm 7mm}
 body{font-size:11.5px}h1{font-size:23px;margin:10px 0 4px}.ring{width:96px;height:96px}
 .ai .q{font-size:12px}.who{font-size:11px}h3{margin-bottom:7px}.cat{font-size:11.5px}.lead{font-size:13.5px;margin-bottom:10px}
 section{margin-top:11px}.scorebox{padding:10px 16px;gap:22px}.cat{padding:2px 0}.ai{padding:6px 10px;margin-bottom:5px}
 .q{margin:2px 0 1px}.comp td{padding:4px 0}.gap p{font-size:11px;margin-bottom:2px}h4{font-size:13px}.gaps{gap:12px}
 .fixes li,.did li{margin-bottom:3px}.note{padding:10px 14px}.note p{font-size:12px}
 .kv{font-size:22px}.trend{height:118px}footer{margin-top:10px;padding-top:8px}
 *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
}
"""


def main():
    if len(sys.argv) != 3:
        fail("usage: python3 render_report.py report.json report.html")
    try:
        d = json.load(open(sys.argv[1], encoding="utf-8"))
    except Exception as ex:
        fail(f"could not read the JSON: {ex}")
    for key in ("agency", "business"):
        if not isinstance(d.get(key), dict):
            fail(f"{key} is missing")
    brand, on, btext = brand_colours(d["agency"].get("color"))
    kind = d.get("type")
    if kind == "snapshot":
        title, body = snapshot(d)
    elif kind == "monthly":
        title, body = monthly(d)
    else:
        fail('type must be "snapshot" or "monthly"')
    page = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)}</title><meta name="robots" content="noindex">'
            f'<style>{CSS % {"brand": brand, "on": on, "btext": btext}}</style></head>'
            f'<body><main class="doc">{body}</main></body></html>')
    open(sys.argv[2], "w", encoding="utf-8").write(page)
    print(f"RENDERED: {sys.argv[2]} ({len(page)} bytes)")


if __name__ == "__main__":
    main()
