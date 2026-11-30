---
name: jarvis-proposal-builder
description: Write a one page client proposal after a sales call, in one fixed premium design, as an artifact the member can present and share by link. Use when the student says "write the proposal for [business]" or asks for a proposal, quote or pricing document for a prospect. Reads the deal from Agency HQ, suggests a full build price and a phase 1 option from the course method, builds the page from the template and saves it back to Agency HQ.
---

# Proposal builder

Version: 2026-11-27.8

Student prompt: **"Write the proposal for [business]."**

## Before you start

1. Agency HQ must exist and you must have its app ID saved. If not, stop and say: "I need your Agency HQ app first. It's in Module 1, Your HUD. Tell me when it's installed and I'll check it."
2. Find the deal for this business in Agency HQ. If there is none, ask the student for the business name and create nothing until they confirm.
3. Save everything as jarvis-hq says: the Deal is in the Agency HQ app, and Proposals, Calls and Offer are in your Data area. Never add fields to the app.

## Step 1: pick the mode

1. **Quick mode.** The student sells a fixed offer (for example an AI receptionist) and the deal has no solution design. Build from the approved offer in the Offer table. To use it live on call one, build it before the call from the Account and the offer, with the problem and cost lines left for the call. On the call, fill only those and update the same artifact.
2. **Custom mode.** The deal has a call brief and a solution design. Build from those.

Tell the student which mode you picked in one line.

## Step 2: gather the facts

Read from Agency HQ: the call brief, the solution design (custom mode), the approved offer, the student's brand (logo, main colour) and business details (agency name, city, email, phone). The header and footer show the agency name, not the student's own name, and the city the client should see. If the agency name or business contact is missing, ask once and save it. Never guess an email address.

You need all of these. Never invent any of them:

1. The client's business name and contact name.
2. One or two problems, each with a number the owner gave on the call.
3. The yearly cost of the problem the owner agreed to out loud, and how it was worked out. If there is no agreed number, leave the cost graphic out.
4. What gets built: two to four parts, each tied to a problem.
5. Timeline stages and what the client must provide.
6. Price, currency, payment terms, monthly running costs, support.
7. The agency name, email and city the client should see, from memory (agency_name, agency_email, agency_city). If agency_name is missing, your whole reply is this one question and nothing is built in this turn: "What's your agency name, and the email and city your clients should see?" Save the answer, then build. The member's personal name is not an agency name unless they say they trade under it.

Ask for everything missing in **one** message, as a short numbered list. Then wait.

Use the client's local currency. Keep time freed up separate from cash saved. Never add benefits that overlap.

## Step 3: suggest the price (student approves)

Skip this if the student already gave a price.

1. Suggest a build price of 5 to 10 percent of the agreed yearly problem cost. Show the range and your suggestion.
2. Check it against the build cost in the solution design. If 5 percent does not cover the build cost with margin, say so plainly: the problem is too small or the build is too big.
3. Show the monthly running costs separately.
4. Suggest a phase 1 option: only the part that fixes the biggest confirmed number, priced lower, live sooner. It must still clear its own build cost. Skip it only if the build cannot be split or the student says one price only.
5. Ask: "Use [price] for the full build and [phase 1 price] for phase 1, or tell me your numbers." Do not build the page until they approve.

## Step 4: write the content

Plain words a business owner uses. No AI jargon, slogans, agency history or hype. No em or en dashes. Stay inside these limits or the page will not fit:

1. Title: up to 8 words, names the system, not the agency.
2. Overview: up to 45 words. The problem in their words, what we will build, the result.
3. Problems: 1 or 2. Each has a number, a short unit and up to 20 words.
4. Calculation: up to 55 words, using only the owner's figures, ending with when they gave them.
5. Build parts: 2 to 4, each up to 20 words. Then what it connects to, what people still decide, and what is not included: up to 30 words for those three together.
6. Timeline: 2 to 4 stages, each up to 12 words, plus what we need from the client, up to 15 words.
7. Phase 1 option: a name up to 6 words, up to 18 words on what it includes and when it is live, and its price, lower than the full build.
8. Next step: up to 30 words. Sign the agreement, pay the deposit, book the kickoff.

Count the words. These limits are what keeps it on one printed page.

No proof section, no guarantee box, no demo link, no accept button. The proposal is one page, always. If the scope will not fit, cut it to the parts that map to the biggest numbers and list the rest under not included. The demo (jarvis-workflow-demo) is opened in its own tab on call two, never linked from the proposal.

## Step 5: build the page

Do not run the render script on Base44. Build the page from the template.

1. Read `assets/proposal-template.html` as text. Your page is that exact text with only the words, numbers, brand colour, percent and repeated blocks changed. Never write the page from memory and never start from an earlier proposal artifact.
2. Replace only the text: agency, client, date, title, overview, problems, calculation, build parts, scope lines, timeline, needs, costs, next step. Repeat or remove the marked blocks to match the counts. Set the brand colour in `--brand`. In the summary strip, the percent is build price divided by the yearly problem cost, times 100, one decimal. Remove the current cost cell and the percent if there is no agreed cost, and the phase 1 row if there is no phase 1.
3. Never change the CSS, the layout or the class names. Never add sections or cards.
4. Check your HTML before you create anything. It must contain the template's whole `<style>` block unchanged and these classes: `doc`, `top`, `row`, `label`, `facts`, `build`, `weeks`, `costs`. Also: every limit in Step 4, no em or en dashes, no brackets or placeholders left (except the problem and cost lines of a quick mode page built before call one), every number matches HQ, the client's currency. If any check fails, start again from step 1.
5. Save to HQ before the page: the Proposals row (deal_id, version, build_price, currency, monthly_running_cost, timeline, status "draft", file link set to the artifact name "Proposal: [business] v[n]") and the Deal's proposal_link. Read them back.
6. Create the interactive artifact "Proposal: [business] v[n]" with that HTML, in an Artifacts folder named "Proposals". This is the last thing you do in the turn. Presenter notes and "anything to change" come later, in the call to close playbook's "Before call two" step.
7. If the member says the page looks wrong, empty or different from the usual design, rebuild it at once from step 1.

The member presents it on call two with Present mode, and sends it with a public link (read only, no sign in). For a PDF, they download the HTML and print it to PDF: the design prints on one A4 page.

`assets/render_proposal.py` stays for local checks by the course team. It enforces the same limits.

## Step 6: follow up

1. Saving happens in Step 5, before the page.
2. Only when the student says they have sent it: set the status to "sent", sent_date, move the deal to "proposal sent", and add two due items: in 2 days "Follow up [business] on the proposal", in 5 days "Last nudge: [business] proposal". Proposals not acted on within about 5 days rarely close.
3. Speed: send it the same day as call two if they did not sign on the call, never later than 24 hours. Send the public link to every decision maker in the brief, not only the contact. Proposals seen by more than one person close far more often.
4. If they change anything later, save it as a new version. Keep the old one.

## Step 7: presenter notes

Given in the call to close playbook's "Before call two" step, not when the page is built. The notes from `references/presenter-notes.md`, filled with this client's words and numbers. These are private. They never go in the proposal. For a custom build with no demo yet, offer jarvis-workflow-demo.

## Rules

1. Every number comes from the owner or the student. If you calculated it, show how.
2. Nothing marked proposed goes to the client until the student approves it.
3. Never send the proposal yourself.
4. If the deal or offer changes, the proposal is out of date. Say so and offer a new version.
