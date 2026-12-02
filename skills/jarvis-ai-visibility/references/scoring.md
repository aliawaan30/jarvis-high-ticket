# The Visibility Score

A score out of 100 that shows, in one number, how findable and recommendable the business is on Google, Maps and AI assistants, with every point backed by evidence.

## Be honest about what it is

1. It is our model, not Google's or OpenAI's formula. Nobody publishes one. The weights follow the best public evidence: Whitespark's 2026 Local Search Ranking Factors (47 local search experts, with AI search visibility scored for the first time), BrightLocal's 2026 AI citation studies, and Google's own guidance. See evidence.md.
2. Score only what you checked. A check you could not run is "not checked", never a fail. Count only the part you verified: in a Snapshot, whether a Bing, Apple or Yelp listing is claimed needs the owner's login, so L1 to L3 score "exists and correct" only (up to 2 of 3 each) and the claim point is not checked. A1 needs at least 3 non-branded runs to count; with fewer, mark it not checked and say how many ran. Rescale: score = points earned / points checked x 100, and show "Checked: X of 100 points". A Snapshot usually checks 70 to 90 points.
3. Every check gets a status (pass, partial, fail, not checked), points and one line of evidence with a link or tool result.
4. Use the same checks every month so the trend is real.

## Bands

1. 80 to 100: **Strong.** Usually named. Protect and extend.
2. 60 to 79: **Visible but losing.** Shows up, but competitors win most answers.
3. 40 to 59: **Leaking.** Customers who search find competitors first.
4. Under 40: **Invisible.** Most searchers and AI answers never see them.

## A. Google Business Profile (25)

| ID | Check | Points | Pass | Partial |
|---|---|---|---|---|
| G1 | Listing exists, claimed and verified | 5 | Claimed, no "Own this business?" | No partial. Unclaimed or missing: 0, flag as urgent |
| G2 | Primary category is the main money service, and matches what the top 3 competitors use for that service | 5 | Exact | Related but broader: 2 |
| G3 | Business name is the real world name, no added keywords or cities | 2 | Clean | Stuffed: 0, flag as suspension risk |
| G4 | Hours complete, including holiday hours when relevant | 2 | All set | Main hours only: 1 |
| G5 | Services listed, and a description that states the brand facts | 3 | Both | One of them: 1 |
| G6 | Real photos: 20 or more, at least one in the last 90 days | 3 | Both | 10 or more: 1 |
| G7 | Website link goes to the right page, listing phone matches the site | 2 | Both | One: 1 |
| G8 | Active: a post, new photo or update in the last 30 days | 3 | Yes | In the last 90 days: 1 |

## B. Reviews (20)

| ID | Check | Points | Pass | Partial |
|---|---|---|---|---|
| R1 | Google rating | 4 | 4.5 or more | 4.0 to 4.4: 2 |
| R2 | Google review count against the median of the top 3 map competitors | 5 | At or above median | 50 percent of median or more: 2 |
| R3 | Recency: Google reviews in the last 30 days | 4 | 2 or more (4 or more if competitors average that) | 1, or last review within 90 days: 2 |
| R4 | Owner reply rate on the last 20 reviews | 3 | 80 percent or more | 40 percent or more: 1 |
| R5 | Reviews on at least 2 other platforms that show up for the niche (Yelp, niche directories) | 4 | 2 platforms with 10 or more reviews in total | 1 platform with reviews: 2 |

## C. Website (20)

Run scripts/visibility_check.py. It scores W1, W2 and W4 to W8 and lists candidate pages for W3.

| ID | Check | Points | Pass |
|---|---|---|---|
| W1 | Own domain, https, indexable, not blocking Googlebot, Bingbot, OAI-SearchBot, PerplexityBot, Claude-SearchBot, Applebot | 4 | All true. Free subdomain or minor block: 2. Noindex, or Google, Bing or OAI-SearchBot blocked: 0 |
| W2 | Content readable without running scripts (the crawler view has the text) | 2 | 400 or more characters of text in the crawler view. If the checker reports a bot firewall blocked its test request, W2 is not checked, never a fail |
| W3 | A dedicated page for each of the top 3 money services | 5 | All 3. Two: 3. One: 1. You confirm this, not the script |
| W4 | City or area named in titles, headings and content | 2 | In homepage title or H1 and in 2 or more pages |
| W5 | Phone on the site matches the Google listing | 2 | Exact match |
| W6 | LocalBusiness structured data with name, address and phone matching the listing | 2 | Present and matching. Present with gaps: 1 |
| W7 | Unique, descriptive titles and descriptions | 1 | No gaps or repeats on the pages read |
| W8 | About page (owner, licence, years) and Contact page | 2 | Both. One: 1 |

## D. Listings (15)

| ID | Check | Points | Pass |
|---|---|---|---|
| L1 | Bing Places claimed and matching the NAP master | 3 | Claimed and correct. Exists but wrong or unclaimed: 1 |
| L2 | Apple Maps (Apple Business Connect) present and correct | 3 | Same rule |
| L3 | Yelp listing claimed and correct (US, UK, Canada; in Australia only if Yelp shows in the source map) | 3 | Same rule. If Yelp does not show up anywhere in the source map, move these 3 points to L4 |
| L4 | Present and correct on the top sites in the source map (niche and country) | 4 | 70 percent or more of them. 40 percent or more: 2 |
| L5 | No duplicate listings or conflicting phone numbers or addresses found | 2 | None found. One minor: 1 |

## E. Third party mentions (10)

| ID | Check | Points | Pass |
|---|---|---|---|
| M1 | On at least one curated "best of" list that shows up in Google or AI answers for the niche and city | 4 | Yes. On a list that does not show up anywhere: 1 |
| M2 | Quality unstructured mentions: local news, trade association, chamber, manufacturer or supplier "certified installer" page, sponsorship page | 4 | 2 or more. One: 2 |
| M3 | Searching the business name shows correct facts (knowledge panel, top results) | 2 | Correct. Minor errors: 1 |

## F. AI answers (10)

From the prompt set in ai-tracking.md, on the engines you actually ran.

| ID | Check | Points | Pass |
|---|---|---|---|
| A1 | Mention rate in non-branded prompts (runs where the business is named / total runs) | 6 | 50 percent or more: 6. 20 to 49 percent: 3. Above 0: 1 |
| A2 | Branded prompts ("What do people say about [business]?", "What does [business] charge?") describe the business correctly | 4 | No errors: 4. Minor errors: 2. Wrong phone, wrong services, closed or confused with another business: 0 |

## Turning the score into priorities

Rank fixes by points lost x ease, then lead with what the owner can feel:

1. Anything that can lose the listing or bring a penalty (G3 stuffed name, review gating, duplicate listings, doorway pages) is fixed first, whatever its points.
2. Then fast big wins: G2 category, G1 claim, W1 blocked crawlers or noindex, W3 service pages, R3 review flow.
3. Then compounding work: listings, mentions, more content.

Always write the top 3 gaps as: what is wrong, the proof, what it costs them in plain words, the fix.
