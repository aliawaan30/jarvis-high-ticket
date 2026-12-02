# Report templates

Plain words, short sentences, no jargon (say "Google listing", not "GBP"; "other websites that mention you", not "citations"). Every number has a source. Every claim about a competitor is something the owner can check in 10 seconds. No em dashes.

## The premium report (default for every Snapshot and monthly report)

Owners get a designed one page report in the member's brand, not chat text. It is built by plain code, so it always looks the same and fits one A4 page.

1. **Brand, once.** Read the member's agency name, short logo letters (2 or 3), main colour (hex) and contact line from HQ (Profile) or memory. If missing, ask once in one message, then save. If they have no colour, use #1D4ED8.
2. **Fill the JSON.** Copy assets/example-snapshot.json or assets/example-monthly.json from this skill and replace every value with real, sourced facts. Keep every [bracket] out. Rules:
   1. Snapshot: all 6 categories (score null for a group you did not check), 1 to 3 AI answers that were actually run, 2 to 4 rows in the map table with exactly one "you": true, exactly 3 gaps (each with a source_url where one exists), exactly 3 fixes, the honest timeline.
   2. Monthly: 3 or 4 numbers, each with its source; the AI trend by month from PromptCheck (1 to 6 months); 2 to 5 things done; what moved and why, including what did not; exactly 3 next steps.
   3. No em or en dashes. Short sentences. Text limits are enforced; if the script says a text is too long, shorten the words, never the facts.
3. **Render.** Copy assets/render_report.py to your working folder and run: `python3 render_report.py report.json report.html`. It prints RENDERED or NOT RENDERED with the reason. Fix and rerun until it says RENDERED.
4. **Save before you show it.** Save the JSON and the text version to HQ (VisibilityAudit report_text, or the Client notes for monthly) and give the member the short summary first. Creating an interactive artifact usually ends your turn, so do it last.
5. **Show it.** Create an artifact from report.html, titled "[Business]: AI Visibility Snapshot" or "[Business]: [Month] visibility report". The member can share the read only link, present it on the call, or print it to PDF (one A4 page).
6. Never send it to the client yourself. The member reviews it and sends it (client-comms.md).

The text templates below are the content source and the fallback if the artifact cannot be created.

## Snapshot (for a prospect, one page)

**[Business name]: how you show up when customers search**
Checked on [date] for "[main service] in [city]".

**Your Visibility Score: [score] out of 100 ([band])**
Checked: [X] of 100 points. The rest needs access to your accounts.

**What customers see**

1. When we asked [engine] "[prompt]", it named [Competitor A], [Competitor B] and [Competitor C]. You were [not named / named third].
2. On Google Maps for "[main service] [city]", the top 3 are [A], [B], [C]. You are [not in the top 3 / at position N].
3. [Competitor A] has [N] Google reviews at [rating], with [N] in the last 30 days. You have [N] at [rating], newest [date].

**The 3 biggest gaps**

1. [Gap]: [proof, with link]. Why it matters: [one plain line].
2. [Gap]: [proof]. Why it matters: [line].
3. [Gap]: [proof]. Why it matters: [line].

**The first 3 fixes**

1. [Fix and what it changes].
2. [Fix].
3. [Fix].

**Honest timeline:** the set-up takes about 30 days. Most businesses see more calls from Google and more mentions in AI answers within 2 to 6 months, as reviews and listings build. Nobody can guarantee a position on Google or in AI answers, and anyone who does is not being straight with you.

[Member name], [business], [phone]

## Full audit (signed client)

1. **Summary:** score and band, the 3 biggest gaps, the plan in one paragraph.
2. **Score table:** each category, points, and every check with status and evidence.
3. **Competitors:** the top 3 side by side (rating, reviews, reviews per month, categories, pages, sources they are on).
4. **AI answers baseline:** each prompt, each engine, who was named, sources cited.
5. **Source map:** sites that matter for this niche and city, and the client's status on each.
6. **NAP master record and brand facts** (for approval).
7. **Measurement baseline:** enquiries, listing insights, Search Console, Bing.
8. **The 30 day plan:** week by week, with who does what.

## Monthly report (one page)

**[Business name]: [month] visibility report**

**Headline:** [one sentence: the most important result, good or bad].

**Results**

1. Enquiries: [N] ([+/- N] vs last month). Source: [receptionist log / client count].
2. Google listing: [N] calls, [N] website clicks, [N] direction requests.
3. AI answers: named in [N] of [N] runs ([percent]), vs [percent] last month. Engines checked: [list].
4. Reviews: [N] new, rating [x], replied to [percent].
5. Visibility Score: [score] ([+/- N]).

**What we did**

1. [Work item with link].
2. [Work item].
3. [Work item].

**What moved and why:** [two or three plain sentences, including anything that did not move and the honest reason].

**Next month:** [the 3 main actions].
