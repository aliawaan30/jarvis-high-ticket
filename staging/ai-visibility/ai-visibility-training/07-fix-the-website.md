# Lesson 7: Fix the Website

In the best known 2026 survey of local search experts (Whitespark), "a dedicated page for each service" came out number one for normal Google results and number two for AI answers. AI tools also quote business websites constantly. So the website work is simple: one clear, true, specific page for every service, written from knowledge only this business has.

## Step 1. The technical basics

If you built the client's site on Base44, most of the technical work is already done. Base44 gives search engines and AI crawlers a ready-made copy of every page, and makes the sitemap and robots file for you.

Even better: Jarvis can make the SEO changes on a Base44 site itself. It shows you each batch of changes first, waits for your yes, makes them, and keeps a log so anything can be undone. You just approve and publish. (Being tested on Base44 now; until it passes, Jarvis may hand you the text to paste instead.)

Your job:

1. **Connect the client's own domain.** Sites on a base44.app address are treated as test sites. This is the biggest single fix.
2. **Open the SEO & GEO page:** app editor, Dashboard, then SEO & GEO under Marketing. First check the **Base44 SEO** switch at the top right is on. In our own test, some apps had it off, which means no sitemap, no robots file and no AI visibility test. Then publish and click Run scan. It's free.
3. **Fix what it finds.** Small fixes have one-click buttons that apply straight away. "Fix with AI" sends one prompt to your app's AI chat; send it, check the site still looks right, publish, then scan again. Aim for no urgent items. A score of 90 or more is only possible on the client's own domain, because Base44 caps the score on base44.app addresses.
4. **Write a title (up to 60 characters) and description (up to 160) for every page** in the Pages table. Base44 doesn't write descriptions for you. Careful: the home page title is the app name. Changing it renames the app and changes its web address, so agree the app name once at the start and leave it.

Send this to Jarvis:

```text
Use the AI visibility skill. Write the title and description for every page of [client name]'s website, and the LocalBusiness structured data from the NAP master record. Tell me exactly where to paste each one on Base44.
```

You should see: a table of titles and descriptions, and a block of structured data with the exact steps to add it.

5. **Connect Google Search Console** from the SEO & GEO page if you see the option (Base44 verifies the site and submits the sitemap for you). If not, Jarvis walks you through the normal way. Then set up Bing Webmaster Tools by importing from Search Console.

Then check your work:

```text
Use the AI visibility skill. Rerun the website checker on [client website]. Tell me anything that isn't a pass.
```

## Step 2. One page per service

From the owner interview, Jarvis writes one page for each of the top 3 to 5 services. Each one has: the problem, what they do step by step, the real price or what changes it, how long it takes, a real recent job with photos, real reviews about that service, the questions customers really ask, and a clear way to call or book.

Send this to Jarvis:

```text
Use the AI visibility skill. Using the owner interview, write the service page for [service]. Only use facts from the interview or the client. Mark anything you need me to confirm in [brackets].
```

Review it. Replace every bracket with a real answer from the client, or delete it. Then build it into the site with your website skill.

There's no ideal word count. A 400 word page full of real detail beats 2,000 words of padding.

## Step 3. Area pages: the trap

This is where most SEO goes wrong. Pages that copy the same text and swap the city name are what Google calls doorway pages. They break Google's spam rules, and those rules now cover AI answers too.

Only build a page for an area when:

1. The business really works there often.
2. You have at least three real things unique to that area: jobs done there with photos, reviews from customers there, local details (permits, housing, climate).
3. A person landing on it would find it useful.

Start with 3 to 5 areas, not 40. Then run the checker again. If it warns about near duplicate pages, rewrite or merge them.

## Check yourself

1. What's the biggest single fix for a site on a base44.app address?
2. Your client serves 30 suburbs. How many area pages do you build first?
3. Jarvis writes a service page with "[average price?]" in it. What do you do?

Answers: 1. Connect their own domain. 2. Three to five, only where they have real proof, plus one "Areas we serve" page listing all 30. 3. Get the real range from the client, or delete the line. Never guess a price.
