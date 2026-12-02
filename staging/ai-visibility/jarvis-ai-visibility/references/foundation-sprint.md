# Foundation Sprint: 30 days

The one off set-up. At the end the client has a complete, correct presence everywhere that matters for their niche and city, a working review system, measurement in place, and a baseline to report against.

Create each week's tasks in HQ at the start of the week. For every task the member or client must do, give the exact click path and the exact text to paste. Check each one is live before marking it done.

## Week 0: kickoff (2 to 3 days)

HQ: Client stage Kickoff. Send the welcome and access email the day they sign (client-comms.md).

### Access checklist (send this to the member to forward to the client)

1. **Google Business Profile:** add the member's Google account as a Manager. Owner path: open the profile in Google Search (search the business name while signed in) or at business.google.com, open the three dot menu, Business Profile settings, People and access (older screens say Managers), Add, enter the member's email, choose Manager, not Owner. Menus move; if the path differs, search Google's help for "add managers to Business Profile".
2. **Google Search Console:** add the member as a Full user (Settings, Users and permissions, Add user). If the site has no Search Console yet, the member sets it up in week 1 with the client as owner.
3. **Bing Webmaster Tools:** add the member as a user, or set it up in week 1 by importing from Search Console.
4. **Website:** for a Base44 site the member already has it. For other platforms, a user login with editor rights, created by the client. Never the client's own login.
5. **Yelp for Business, Apple Business Connect, Bing Places, niche directories:** the client logs in on a call with the member, or adds the member as a user where the platform allows it. Never send passwords by email or chat.
6. **Reviews:** who sends review requests today, from what system (CRM, invoicing, booking tool), and whether customer phone numbers and emails are available for a request.

Start no listing work until item 1 is done. Everything else can start in parallel.

### Also in week 0

1. Full audit (SKILL.md, mode 2) and the baseline prompt set.
2. **NAP master record:** exact business name, address (or service area), main phone, website, hours, primary and secondary categories, the top services, and the **brand facts**: 2 to 3 plain sentences saying who they are, what they do, for whom, where, and what makes them different, with one checkable fact (years trading, licence, number of jobs). Example: "Northline Climate is a family owned HVAC company in Austin, Texas, founded in 2009. We repair, service and install air conditioning and heating for homes across Austin, Round Rock and Pflugerville. Licensed TACLA contractor, upfront prices, and a 2 year warranty on every repair." The client approves it in writing. It goes everywhere, word for word.
3. **Owner interview, part 1** (20 minutes, can be a voice note): references/website.md, "Owner interview", run with the kickoff agenda in client-comms.md. Ask permission before recording. When the member sends the transcript, pull every answer into the client notes and list what is still missing; never fill a gap with a guess.

## Week 1: foundations

HQ: Client stage Build (weeks 1 to 3). Every Friday, draft the weekly update email (client-comms.md).

1. **Google Business Profile complete** (gbp.md, the full checklist). Category first. Do not change name, address and category in the same session; spread big edits over a few days so the profile is not sent for re-verification.
2. **Website foundations** (website.md, "Technical checklist"):
   1. On Base44: the Base44 SEO switch on the SEO & GEO page is on. Own domain connected, https working.
   2. Crawlable: no noindex, robots.txt allows the crawlers in visibility_check.py.
   3. Every page has a unique title and description.
   4. LocalBusiness structured data from schema.md, matching the NAP master exactly.
   5. NAP in the footer, matching the listing.
   6. About page (owner, story, licences, insurance, years) and Contact page (NAP, hours, map, service area).
3. **Search Console:** on Base44 sites, connect it from the SEO & GEO page (Base44 verifies the site and submits the sitemap). Otherwise verify the domain and submit the sitemap. Then check the site is included in Search generative AI features (Google says this setting must be on to appear in AI Overviews and AI Mode).
4. **Bing Webmaster Tools:** import from Search Console, submit the sitemap. Bing's index feeds Copilot and is a source for ChatGPT search.
5. **Bing Places** (import from Google) and **Apple Business Connect** claimed and matching the NAP master (gbp.md).
6. Rerun visibility_check.py. W1, W2, W5, W6, W7 and W8 should all pass.

## Week 2: service pages

Every new page, and every price, licence or claim on it, is approved by the client in writing before it goes live (client-comms.md, "Approval request"). Record who approved what and when in the client notes.

1. One page for each of the top 3 to 5 money services (website.md, "Service pages"). Each built from the owner interview, with real photos, real prices or price factors, real process, real questions customers ask.
2. Link each from the homepage and main menu. Link the Google listing's website button to the homepage, or to the main service page if the business is one service.
3. Add the services to the Google listing's Services section with short descriptions matching the pages.
4. Rerun visibility_check.py. Confirm W3 and check the near duplicate warning is empty.

## Week 3: listings and reviews

1. **Source map** (listings.md): find the sites that actually appear for this niche and city in Google and in AI answers. List the client on the top ones first, then the country core list. Copy the NAP master and brand facts exactly. Record every listing in the Listing table.
2. **Clean up:** find and fix duplicates and old addresses or phone numbers (listings.md, "Clean up").
3. **Review system live** (reviews.md): the same request to every customer after every job, the direct review link, reply templates, and a niche platform for the second review source. If the client runs on Base44 or has a CRM, automate the request; that build is a natural upsell.

## Week 4: mentions, measurement, handover

HQ: Client stage Test, then Handover when the report is sent, then Live when Care starts (set up the schedule in monthly-care.md).

1. **Mentions plan:** the 5 best mention targets from mentions.md (curated lists that show up in AI answers, associations, manufacturer locator, local news angle, sponsorship). Start the first 2.
2. **Prompt tracking run 2**, same prompts and engines as the baseline.
3. **Handover report:** what was done (with links), the score before and after, the listings table, the review system, what happens next. Use the Full audit template's structure with a "Before and after" section.
4. **Monthly Care proposal** (offer.md). Be honest: most ranking and AI mention gains show in months 2 to 6, as reviews, content and mentions build. The Sprint makes them possible; Care makes them happen.

## Definition of done

1. Score rerun and saved, with every check evidenced.
2. Google listing, Bing Places, Apple Business Connect: correct and matching the NAP master.
3. Top services each have a page; visibility_check.py shows no fails in W1, W2, W5, W6, W7 and W8, and no near duplicate warning.
4. Source map listings done for the top sites, duplicates cleaned.
5. Review requests going out to every customer.
6. Search Console and Bing Webmaster Tools live with sitemaps.
7. Baseline and run 2 prompt results saved in PromptCheck.
8. Client has the handover report.
