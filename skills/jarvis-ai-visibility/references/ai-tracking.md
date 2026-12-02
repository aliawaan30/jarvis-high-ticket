# AI answer tracking and measurement

## Engines, and how to reach them

AI answers change between runs, users, locations and days. One run proves nothing; a consistent monthly set shows a trend. Base44's test is the default for every client whose site is on Base44. Use the others to add coverage or as fallbacks, and always record which one you used:

1. **Base44 AI visibility test** (in the website app's SEO & GEO page, Pro plan or higher, uses workspace AI credits, limited number of tests). Runs the client's questions on ChatGPT, Gemini and Claude (not Perplexity) and shows mentions, competitors and cited sources. The default for clients on Base44, and for prospects through a demo site app. Load the client's prompt set under Edit questions. The member runs it and sends you the results or screenshots. Details: website.md, "Base44 sites".
2. **Google AI Mode and AI Overviews:** search the prompt in Google in your browser and read the AI answer and its sources. Note that results are localised; record the location you searched from.
3. **Perplexity:** public, usually works without login in the browser.
4. **ChatGPT and Gemini, by the member (fallback when the Base44 test was not run):** in a fresh chat with memory off or a temporary chat, on their phone or computer. They paste the answer text or a screenshot. Ask them to say which city they were in, because ChatGPT estimates location from the connection and that changes the answer. Better still: for a client in another city, add the city to every prompt.
5. **Copilot:** via Bing Webmaster Tools' AI Performance report (citations of the client's pages, no clicks).

If you could not reach an engine this run, record "not checked". Never fill an answer from your own knowledge.

Found in the first Base44 test (2 December 2026): from Jarvis's own browser, ChatGPT, Copilot and Perplexity asked for a login, and Google showed a CAPTCHA for non-branded searches. Bing's AI answer and Google's AI Overview for branded searches did work. Jarvis's browser also searched from an address outside the client's country, so local results can differ. So for prospects, the Base44 test through a demo site or the member's own searches are more reliable than Jarvis's browser alone. Always record where the search came from.

## The prompt set

10 to 15 prompts per client, fixed for at least 6 months so the trend means something. Build from the client facts. Mix:

1. **Best:** "Who is the best [service] in [city]?" and "Top rated [service] companies in [city]".
2. **Urgent:** "I need an emergency [service] in [suburb] tonight, who should I call?"
3. **Specific service:** "Who does [specific money service] in [city]?" for each top service.
4. **Attribute:** the client's real differentiator, for example "family owned [service] in [city]", "[service] in [city] with upfront pricing", "[service] in [city] that speaks Spanish".
5. **Price:** "How much does [service] cost in [city]?" (does the answer cite the client's cost page?)
6. **Comparison:** "[Client] or [Competitor], which is better for [service]?"
7. **Branded accuracy:** "What do people say about [client] in [city]?", "What are [client]'s hours and phone number?", "What services does [client] offer?"

The Snapshot uses 4: one best, one urgent, one specific service, and the branded "What do people say about [business] in [city]?".

Write prompts the way customers ask: plain, with the city. Do not stack the prompt with the client's name in non-branded prompts.

## Recording (PromptCheck table)

One row per prompt, per engine, per run: month, engine, location used, exact prompt, run date, named (yes or no), position in the list if named, competitors named, sources cited (URLs), answer accurate (for branded prompts), notes. Save a screenshot or the answer text in notes.

Run each non-branded prompt twice per engine per month if credits and time allow; record both runs. Mention rate = runs where the client is named / total runs.

## Reading the results

1. **Not named, competitors named:** look at the cited sources. Every source that cites competitors and not the client is a task: get listed (listings.md), get mentioned (mentions.md), or build the page that answers the question (website.md).
2. **Named but wrong facts** (old phone, closed, wrong services, confused with another business): find which source the error comes from (the cited link, an old directory, a duplicate listing) and fix it at the source. Then recheck next month.
3. **Base44 labels:** the Base44 test marks each missed question "Fix with AI" (a page on the site could win it) or "Get listed where AI looks" (third party sources needed). Use these as hints, then confirm with the source map.
4. **Variance:** a single drop in one engine for one month is noise. Report trends over 3 months.

## Measure what the owner cares about

Rankings and mentions are leading signals. Enquiries are the result. Track monthly:

1. **Base44 top numbers** (for Base44 sites, SEO & GEO page, last 28 days): visits from Google and Bing, visits from AI answers, searches ranked for, and AI crawler activity (Pro). Quick and free.
2. **Enquiries:** calls, forms, bookings. Ask the client for the count, or read it from the AI receptionist's call log and the site's enquiry table. If the receptionist is live, have it ask "How did you hear about us?" and log the answer; it is the most honest attribution there is.
3. **Google listing insights:** calls, website clicks, direction requests, searches (Performance in the profile).
4. **Google Search Console:** clicks and impressions for the site, and the Search Generative AI performance report (impressions in AI Overviews and AI Mode; it shows impressions, not clicks).
5. **Bing Webmaster Tools:** the AI Performance report (citations in Copilot and partners, the grounding queries, and the cited pages).
6. **Website analytics:** visits from chatgpt.com, perplexity.ai, gemini.google.com, copilot.microsoft.com and other AI referrers. ChatGPT adds utm_source=chatgpt.com to many links. Many AI visits arrive with no referrer, so this undercounts.
7. **Reviews:** new reviews this month, average rating, reply rate.
8. **Visibility Score:** rerun every month on the same checks.
