# The review system

Reviews are about 20 percent of the weight in local rankings and a major input for AI answers (Whitespark 2026: rating, count, recency, and diversity of review sites all score). AI answers also quote what reviews say, so the words matter. The system must be compliant first. Review manipulation now gets profiles restricted by Google and fined by regulators.

## The rules (all countries)

Google's policy (updated February 2026) does not allow a business to:

1. Offer incentives for reviews: payment, discounts, free goods or services, entry into a draw, or anything for changing or removing a review.
2. Selectively ask for reviews only from happy customers, or discourage negative reviews. Filtering customers before sending them to Google ("review gating") breaks this.
3. Require or pressure customers to review while on the premises.
4. Ask for specific content in the review (keywords, the city, staff names, "mention our AC repair").
5. Post reviews from the owner, staff, family, or for competitors. Create unusual bursts of reviews.

Google can respond by blocking new reviews, removing reviews, and showing a warning on the profile.

Laws on top of that:

1. **United States:** the FTC rule on consumer reviews (in force since October 2024) bans fake reviews, buying positive or negative reviews, undisclosed insider reviews, and suppressing negative reviews by threats or false claims. Civil penalties apply per violation.
2. **Australia:** the Australian Consumer Law bans misleading reviews. The ACCC says incentivised reviews must be clearly disclosed and must not depend on being positive, and businesses must not remove or hide genuine negative reviews. Google bans incentives anyway, so never use them.
3. **United Kingdom:** the DMCC Act 2024 bans fake reviews and concealed incentivised reviews (in force since April 2025).
4. **Yelp:** Yelp asks businesses not to ask for Yelp reviews at all and filters solicited ones. For Yelp, only tell customers the business is on Yelp ("Find us on Yelp"), never ask.

## The compliant system

1. **Who:** every customer after every completed job or visit. No filtering by happiness.
2. **When:** within 24 hours of the job being done and paid.
3. **How, and the messaging rules:**
   1. The client sends the requests, from their own systems, to their own customers, as the named sender. The member sets it up; the member never messages the client's customers from their own accounts.
   2. Text only customers who gave their mobile for job updates and agreed to receive messages. Everyone else gets email. In the US, texting without consent can cost 500 to 1,500 USD per message, and automated business texting needs sender registration (10DLC or toll free verification) through the texting provider. In Australia, commercial messages need consent and an unsubscribe under the Spam Act. Our SMS skill (jarvis-sms) has the same rules.
   3. Every text says who it is from and ends with "Reply STOP to opt out." Every email has an unsubscribe line. Opt outs are honoured at once, everywhere.
   4. Texts only between 8am and 9pm in the customer's local time.
   5. One reminder after 3 days, then stop.
4. **The link:** the Google review link from the profile ("Ask for reviews" or "Get more reviews" in the profile gives a short link). Test it on a phone.
5. **The message,** same for everyone (edit the name and job):

   Text: "Hi [first name], thanks for choosing [business] today. If you have a minute, an honest review helps other locals find us: [link]. [Owner first name], [business]. Reply STOP to opt out."

   Email subject: "How did we do, [first name]?"
   Email body: "Thanks for having us out for [job]. We'd really value an honest review of your experience, good or bad. It takes a minute: [link]. If anything wasn't right, reply to this email and I'll fix it personally. [Owner name], [business]"

   Offering to fix problems is fine. Sending only unhappy customers to a private form and only happy ones to Google is not.
6. **Second platform:** pick the niche platform that showed up most in the source map (for example Angi, hipages, Checkatrade, Healthgrades) and rotate: some customers get the Google link, some the niche platform link, by alternating weeks. The split is by date only, never by how happy the customer seems. Never Yelp requests.
7. **Automate it** where possible: the client's job system, invoicing tool, or a Base44 automation in the client's app (trigger on job marked done). Build is a Module 7 job and a natural upsell. Never automate sending to people who did not become customers.
8. **Volume:** a steady flow beats bursts. Aim to match or beat the top 3 competitors' monthly pace.

## Replies

Reply to every review within 2 business days, as the owner, in plain words. Never paste the same reply twice. Never confirm private details (health, legal, financial) in a public reply, even if the reviewer did.

**Positive (example):** "Thanks Maria, glad the new system is keeping the upstairs cool. Dave and the team enjoyed the job. See you at the spring service."

**Mixed:** thank them, address the specific point, say what changed.

**Negative:**
1. Do not reply angry. Wait a few hours.
2. Reply short: acknowledge, no excuses, take it offline with a name and direct number. "Hi Tom, I'm sorry the first visit didn't fix it. That's not the standard we aim for. I'd like to make it right; please call me directly on [number]. [Owner name]"
3. Fix the problem. If the customer chooses to update their review afterwards, fine. Never ask for removal in exchange for anything.
4. Report only reviews that break Google's policy (fake, not a customer, conflict of interest, offensive). A bad but genuine review stays.

## Quoting reviews on the website

1. Only real reviews, word for word, with the name as it appears publicly (first name and initial).
2. Link to the source or name the platform.
3. Do not add review star markup for reviews about the business itself (Google ignores self-serving review markup).
