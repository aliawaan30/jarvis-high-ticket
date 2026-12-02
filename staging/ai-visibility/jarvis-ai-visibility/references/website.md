# The website

In Whitespark's 2026 survey, "a dedicated page for each service" is the number 1 factor for local organic results and number 2 for AI visibility. AI tools cite business websites heavily: in one 2026 study of 34,742 home services answers, business websites were cited in 88 to 93 percent of AI Mode, Perplexity and Gemini answers, and in 44 percent of ChatGPT answers. The homepage was ChatGPT's most cited page, then service pages, then service plus city pages. Google's own guidance: unique, first hand, "non-commodity" content beats generic text.

So the website's job is simple: one clear, true, specific page for every service and place the business really serves, written from knowledge only this business has.

## Owner interview

The source of everything that makes the pages better than competitors'. 20 minutes per batch of pages, by call, voice note or chat. Save answers in the client notes. Ask:

1. For each top service: what do customers usually call it, and what problem made them call?
2. What do you do differently from the cheaper competitor? What do you refuse to do?
3. What does it cost, or what makes the price go up or down? A real range you are happy to publish?
4. How long does it take? What happens step by step from the first call?
5. What are the 5 questions customers ask most on the phone? (If the AI receptionist is live, pull these from its call summaries. Real questions beat invented FAQs.)
6. A recent job you are proud of: where (suburb only), what went wrong, what you did, what it cost the customer to wait. Photos?
7. Mistakes you see homeowners or other businesses make.
8. Licences, insurance, certifications, manufacturer approvals, years trading, number of jobs a year.
9. Which suburbs or towns do you really work in most? Anything specific about working there (housing age, soil, council permits, water hardness, climate)?
10. What should we never say about you?

Never invent answers. If the owner does not know, leave it out.

## Service pages

One page per real service. Never put all services on one page.

1. **URL:** short, plain: /ac-repair, /drain-cleaning.
2. **Title (about 50 to 60 characters):** "[Service] in [City] | [Business name]".
3. **Description (about 140 to 160 characters):** what, where, the one reason to choose them, the call to action.
4. **H1:** "[Service] in [City]" or the customer's own words for it.
5. **First 100 words:** who does it, where, the main proof, how to book. AI answers and skimmers both use the opening.
6. **Sections, in the order buyers ask:**
   1. The problem and signs you need this (from the interview).
   2. What we do, step by step.
   3. Price: the real range or the factors that change it, as the owner approved.
   4. How long it takes, and what happens on the day.
   5. Proof: a real recent job (suburb, problem, fix, photo), reviews that mention this service (quote real reviews only, with first name and initial as shown publicly).
   6. Areas served for this service.
   7. The real customer questions, answered plainly.
   8. The call to action: phone, booking, quote form.
7. **Real photos** of this service, with descriptive alt text.
8. **Link** to related services and the relevant area pages.

Length is whatever the content needs. There is no ideal word count (Google says so). A 400 word page full of specifics beats a 2,000 word page of padding.

## Area pages (city or suburb pages)

These are where most local SEO goes wrong. Google's spam policies name doorway pages and scaled content abuse, and in 2026 Google confirmed those policies apply to AI Overviews and AI Mode too. Pages that swap the city name into the same text are doorway pages.

Build an area page only when all of these are true:

1. The business really works there often, and the owner confirms it.
2. You have at least three things unique to that area: jobs done there with photos, reviews from customers there, local specifics (housing, permits, climate, travel time, local landmarks they work around), area specific prices or response times.
3. The page would still be useful to a person who lands on it.

Start with the 3 to 5 most important areas, not 40. After building, run visibility_check.py: the near duplicate warning must be empty. If two area pages share 60 percent or more of their wording, rewrite or merge them.

For service area businesses, one strong "Areas we serve" page listing every real area, linked to the few full area pages, is often better than many thin pages.

## Other pages that win AI answers

1. **Cost pages:** "How much does [service] cost in [City]?" with the owner's real ranges and what changes them. AI assistants are asked price questions constantly and cite pages that answer them with specifics.
2. **Comparison pages:** "Repair or replace your AC?" written from the owner's experience. Not competitor bashing.
3. **About page:** the owner by name, the story, licences, insurance, years, team photos. It helps people and AI tools confirm who the business is.
4. **Contact page:** NAP exactly as the master record, hours, map, service area.

## Technical checklist

1. Own domain, https.
2. No noindex on pages that should rank.
3. robots.txt allows Googlebot, Bingbot, OAI-SearchBot (needed for ChatGPT search), ChatGPT-User, PerplexityBot, Claude-SearchBot and Applebot. Blocking training crawlers (GPTBot, ClaudeBot, Google-Extended) is the client's choice and does not remove them from search answers.
4. The page text is in the HTML crawlers receive (W2). Sites that only show content after scripts run may be invisible to AI crawlers.
5. Unique title and description on every page.
6. One H1 per page, headings in order.
7. NAP in the footer exactly as the master record.
8. LocalBusiness structured data (schema.md) on the homepage and Contact page.
9. Fast on a phone. Compress images. No autoplay video on phones.
10. Sitemap submitted in Search Console and Bing Webmaster Tools.
11. In Search Console, the site is included in Search generative AI features.
12. llms.txt: harmless and optional. Google says it does not use it. Turn it on if the platform offers a switch, but never sell it as a ranking factor.

## Base44 sites

As found on 1 December 2026 in Base44's docs. Check docs.base44.com if anything looks different.

Base44 already handles:

1. A prerendered copy of every page for crawlers, so search engines and AI crawlers read real content without running scripts. It refreshes in the background after each publish, not instantly.
2. sitemap.xml and robots.txt, on by default. robots.txt allows AI crawlers.
3. Canonical tags, social sharing tags, and breadcrumb structured data.

Where: the app's Dashboard, Marketing, **SEO & GEO**. It has:

Path: the app editor, Dashboard, then SEO & GEO under Marketing. Base44's guide: https://docs.base44.com/Performance-and-SEO/checking-your-seo-and-geo (checked 2 December 2026).

1. **Top numbers (last 28 days):** visits from Google and Bing, visits from AI answers, searches the site ranks for (and how many on page 1), pages open to search. Once Search Console is connected, its data replaces these. Use them in the monthly report.
2. **Search Console connection:** from this page, Base44 verifies the site and submits the sitemap for you, so no DNS verification step. Rolling out gradually; if it is not offered yet, set Search Console up the normal way.
3. **Scan (free):** a score out of 100. Publish first, then scan, and scan again after changes. Fixes come two ways:
   1. One-click buttons on single checks (for example "Improve description", "Regenerate unique titles", "Auto-generate page SEO text") apply at once and Base44 rescans.
   2. "Fix with AI" sends one prompt covering all AI-fixable issues to the app's AI chat. The member must send it. It changes the app through the builder, so check the site still looks right, then publish and scan again.
   Score caps: an unpublished app, a login wall, no live homepage, or **no custom domain** each cap the score whatever else is fixed. So "90 or more" is only possible on the client's own domain; on base44.app, aim for no urgent items.
4. **What the scan checks:** app name (10 to 60 characters) and app description (50 to 160 characters, mentions the name, not vague); page titles and descriptions (missing or duplicate); publishing, access, https, domain, robots and sitemap (the biggest effect on the score); search labels (website, brand, breadcrumbs for apps with more than 3 pages); AI search (llms.txt, AI tools allowed, trust pages: About, Contact, Team, Privacy, Terms, Help, citable content, pages hidden from search); pages and content (one main heading, image alt text, generic page names, URL issues).
5. **Pages table:** per page "In search" switch, title (up to 60 characters), description (up to 160), social image (PNG, JPG or WebP up to 5MB). You write titles and descriptions (see "Service pages"); the member pastes and saves them. Warnings:
   1. **The home page title is the app name.** Changing it renames the app and changes its public URL. Never tell the member to change it casually; agree the app name once, with the business name and main service, at the start.
   2. Switching "In search" off adds noindex and removes the page from the sitemap and llms.txt, and hides child pages too.
6. **Site files:** sitemap.xml and robots.txt on by default, llms.txt off by default (turn it on; harmless). A custom edited sitemap stops updating automatically; prefer Base44's version.
7. **Automatic tags:** meta tags, structured data and breadcrumbs, all on by default. Preview the structured data. If you add your own LocalBusiness structured data, keep Base44's on unless it duplicates a type you added, and make sure the brand details it shows match the NAP master. Turn a tag type off only if you set those tags yourself in code.
8. **Base44 SEO switch:** the docs say on by default, but in our first test (2 December 2026) two published apps had it off: robots.txt and sitemap.xml returned 404 and the AI visibility test was hidden. Check it first on every client app and turn it on. Never turn it off; it also stops the crawler copies, and while it is off the In search switches do not hide pages.
9. **AI visibility (Pro plan or higher, uses workspace AI credits, limited number of tests):**
   1. Shows the last 30 days of AI crawler activity (ChatGPT, Perplexity, Claude, Gemini) and how often AI assistants read the pages.
   2. The test asks ChatGPT, Gemini and Claude the business's customer questions and checks whether each answer names the business. Perplexity is no longer tested. It takes a few minutes; the page says when the next test is allowed.
   3. The first test writes the questions. Replace them with the client's prompt set (ai-tracking.md) under Edit questions, then Save and test. Keep the same questions every month.
   4. Results: which assistant names the business, questions where none do, the site picked instead, competitors by citation, the sources AI reads most, and how each assistant describes the brand.
   5. Labels: "Fix with AI" means AI relied on regular websites, so a page on the site could win it. "Get listed where AI looks" means AI relied on review sites, social networks, forums or Google Maps, so site changes will not help; that is listings, reviews and mentions work.
   6. Base44 warns AI answers may be wrong. Treat results as a guide.
10. **Research in the app's AI chat (uses credits per lookup, web apps only):** it can research keywords, competitor rankings, Google results, AI assistant answers, and sites linking to competitors. "Ask the agent" suggests questions. Use it for the source map and competitor gaps when the client's site is on Base44, for example: "Which searches does [competitor] rank for that we don't, and what page should we build for each?" Record the answers with the date. Not yet tested by us.

Known limits on Base44:

1. A site on a base44.app address is treated as a test site and caps the score. Connect the client's own domain first. Once connected, Base44 tells search engines not to index the base44.app address.
2. Pages behind a login are invisible to search.
3. Apps made since October 2026 (TanStack Start format) have no index.html, so add structured data through the SEO & GEO page or by asking the app's builder: "Add this JSON-LD structured data to every public page's head exactly as written. Do not change anything else." Then publish and confirm with visibility_check.py that the crawler view contains it.
4. Never put a proxy or "optimisation network" from another SEO service in front of a Base44 domain. Base44 says it may not refresh crawler copies on proxied domains.

### Jarvis edits the Base44 site directly (not yet tested by us)

When the client's website is a Base44 app you can reach (cross-app access, the member owns or manages it), make the SEO changes yourself instead of handing the member copy to paste. You can edit existing apps; you cannot create new ones.

1. **Find the right app.** Confirm the app name and ID with the member once, save it in the client notes as "website app", and only ever edit that app.
2. **Scope: SEO only.** Titles, descriptions, headings, page copy the client approved, new service and area pages, structured data, image alt text, internal links, About and Contact details. Never change design, layout, forms, booking, payments, logins or anything else unless the member asks.
3. **One batch at a time, with a yes.** Show the member the batch first: what changes, on which page, and the new text. Wait for "yes". Pages with prices or claims also need the client's approval (foundation-sprint.md, week 2).
4. **Make it, then check the preview.** Confirm the change shows and nothing else moved.
5. **Publish.** Ask the member to publish, unless they have told you to publish SEO batches yourself. Then run the SEO & GEO scan and visibility_check.py and record both.
6. **Change log.** Write every change (date, page, before, after) in the client notes, so any change can be undone.
7. If an edit fails or breaks the page, stop, tell the member, and restore the previous version from the change log or the builder's history.

### Optional: the Base44 SEO API (not yet tested by us)

Base44 has a beta API for the same settings: GET and PUT `https://app.base44.com/api/apps/{app_id}/seo/settings`, POST `/api/apps/{app_id}/seo/scan` (add `?include_ai_visibility=true` for the AI section), and endpoints to read the last scan, apply a fix, and preview llms.txt and JSON-LD. It needs a personal access token with full access, sent as `Authorization: Bearer <token>`. Settings include per page title, description, og_image and noindex, custom_json_ld, llms_txt_enabled, ai_crawlers_enabled, and organization_schema.

Use it only if the member has saved a token with the secure secret card as BASE44_API_TOKEN. Then:

1. First call GET settings and show the member what is there. If you get 401 or 403, stop and use the dashboard instead.
2. Never PUT without showing the member the exact change and getting a yes. Settings are partial updates; send only the keys you change.
3. After any change: publish, run the scan, run visibility_check.py, and record the result.
4. Report back to the member whether the API worked, so the course team can mark it tested.

## Non-Base44 sites (WordPress, Wix, Squarespace and others)

The checks are the same. The member either gets an editor login and makes the changes, or briefs the client's web person with an exact list. If the site fails W1 to W3 badly and the client is open to it, a rebuild with the member's website offer is often cheaper than patching. Say so with the evidence, once, without pressure.
