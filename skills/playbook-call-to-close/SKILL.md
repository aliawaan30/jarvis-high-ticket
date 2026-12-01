---
name: playbook-call-to-close
description: Run after any sales call, call one or call two, or when the member says "here's my call", pastes or uploads a call, asks about a recent call, wants to prepare for call two, or says a deal is a yes. Also helps them set up call recording. Turns call one into a brief, a review, a solution design, a proposal and a demo; prepares call two; after call two logs the outcome, drafts the agreement and moves the deal. Updates the deal in HQ.
---

Version: 2026-12-01.1

# Playbook: call to close

Three moments: after call one, before call two, after call two. Plus the call card in the HUD, kept up to date at each stage. Work out which from HQ and what the member said. If unsure, ask in one line.

## Background starts

When this skill starts on its own (meeting notes arrived, a recording landed), do only: get the transcript, write the brief and the review, save them, update the deal. Then tell the member and offer the next step. Never write a solution design, proposal, demo or agreement in the background. Those wait for the member's yes.

## After call one

1. Get the full transcript, as in "Getting the transcript" below. A summary is not enough.
2. Call one brief. The business in one paragraph. The problem as a sequence of events, in their words. What they use now and what it costs. Who does the work and what they cost. The number they agreed and how. Every person who decides or signs, by name and role, and whether they were on the call. Buying signals and objections, quoted. Questions the member should have asked. Save to Calls, link it on the Deal.
3. Review the call against the checklist below. Yes or no per item, with the timestamp and their exact words. Add the call numbers below. Then the single biggest change for next time and one thing done well. Be direct. Save to Calls (review_score as "x of 8", one_change).
4. Solution design. Run jarvis-solution-design. Save the link on the Deal.
5. Proposal. Offer jarvis-proposal-builder with the brief and the design. If the price check raised a concern, say it in one line as advice. The member decides; never block the proposal.
6. Demo. For a custom build, offer jarvis-workflow-demo. For a fixed offer, skip it.
7. Deal update. Stage call done, call two date and time as next_action_date, next action, problem cost and confirmed flag. Then replace the lead's call card with the call two notes (see "The call card in the HUD").
8. Report in one short message like the "After a call" example in the brain: the number, the verdict, what is ready, what to send the client today, the objection to prepare for, and one thing to do better.
9. Agency details. If memory has no agency_name, end the report with one question: "Before I write the proposal: what's your agency name, and the email and city your clients should see?" Save the answer in memory as agency_name, agency_email, agency_city. The member's personal name is not an agency name unless they say they trade under it.

If a decision maker was missing, the call two invite must include them. Say so in the report.
If no number was agreed out loud, say so in one line and suggest a quick follow up to confirm it. The member can still go ahead; the proposal then leaves the cost graphic out.

## Before call two

When the member asks. Never in the background: the morning brief the day before only suggests it.
1. Fill the presenter notes from jarvis-proposal-builder (references/presenter-notes.md) with this client's words and numbers.
2. The three objections this client is most likely to raise, from the list below. For each, quote what they said that suggests it, and a two sentence answer in the member's voice with their own numbers.
3. Remind them of the last three "one change" items from their sales log.
4. Ready to open: the proposal and the demo (if any), both in Present mode from Artifacts. Ask: "Anything to change in the proposal before the call?"
5. Demo talk track, if there is a demo: fill the talk track from jarvis-workflow-demo with this client's job, exception, person and tool, in the member's voice.
6. Check every decision maker from the brief is invited. If not, draft the one line invite.
This step is a text reply only. Never create or update an artifact in it.

Objection list: too expensive, need to think, check with partner, tried AI before, just send me the proposal, not right now, what if it breaks, we could build it ourselves, too small.

## After call two

1. Get the transcript. Save to Calls with type call two.
2. Review it against the call two checklist below, same format as call one, with the call numbers.
3. Set the latest Proposal to presented, and the Deal to proposal sent if it is still at call done.
4. Outcome, one of: yes, follow up booked, no. Ask the member if the transcript does not make it clear.
5. Yes: draft the service agreement from the saved proposal (build parts, timeline, costs). The parties are the member's agency (agency_name and agency_city from memory, never the member's personal name or home city unless they trade under it) and the client. If agency_name is missing, ask for it first. One page, plain language, for the client's country: deliverables, exclusions, what the client provides and when, milestones with dates, price as deposit on signing and balance at launch, monthly running costs as separate lines, support included and for how long, how either side ends it. Flag anything a lawyer should check. Save it in DealExtra as agreement_link. The member sends it the same day as the yes, with an e-signature (any e-sign tool they use, or a simple signed reply if they have none) and a deposit payment link from their payment provider (for example a Stripe payment link). Ask for the link; never create charges yourself. Never send it yourself.
   Not signed on the call: make sure the proposal link goes to every decision maker the same day, and set follow ups for day 2 and day 5.
6. Deal update, and the lead's call card becomes the outcome card (see "The call card in the HUD"). Yes: next action "agreement and deposit", stay at proposal sent until the deposit is paid. Only when the member confirms the deposit is paid: stage won, won_date, proposed_price, and the Proposal to accepted. Then offer to write the build plan (Module 7: "Write the full build plan for [client]"). Follow up: next action and date, the objection in notes. No: stage lost with the reason in their words, and the Proposal to declined.
7. Report in one short message: outcome, the review score with the call numbers (always the talk share; flag it if it is far above the guide), what to send today, the review's one change.

## The call card in the HUD

The lead page in the member's HUD (Agency HQ) has a Call card box with a copy button. It shows the Account's call_card field. Module 6 uses it so the member always has the right script open when they ring.

1. Find the Account for the deal (Deal.account_id). If there is none, create one with the business name, owner name, phone and email you have, status call booked, source "booked call", and link it on the Deal (account_id, account_name). Read it back.
2. Write the card for the stage, set call_card_date to today, and read it back. Keep it under about 220 words, plain text, short lines, no markdown symbols. Replace any older card; the Calls table keeps the history.
3. Call booked: "CALL ONE SCRIPT". Use the Call one lesson's script, filled in with this lead:
   Before you speak: you are the doctor, never open with thanks. Say the call is recorded and get a yes.
   Open: "Hey [name], good to meet you properly. How's the week going?" then "So [name], was there anything specific you're having problems with currently? Walk me through it."
   Their story: what does it look like day to day, the last time it happened, who deals with it, how long, what they have tried. What you know already: [why they booked, from the application, reply or signal].
   The four questions: what is happening, what you do about it now, who does that work, what it costs.
   The number: wages plus software plus lost jobs, add it up out loud, "Does that sound right, or am I off?" Use their number if they lower it.
   Close: book call two before you hang up, and ask who else needs to be there.
   Your one change from the last review: [from the sales log, if any].
4. After call one: "CALL TWO NOTES". The recap lines with their words and the agreed yearly number, the ladder (10 percent, then the price, then silence), phase 1 held back for money, the three likely objections with a one line answer each, and who to invite.
5. After call two: "OUTCOME". Yes, follow up or no, the next step and its date (for example: agreement sent, waiting on the $3,750 deposit), and the one change from the review.
6. Tell the member in one line that the card is in their HUD on the lead's page.

## Review checklists

Call one (8): did not open with thanks; asked the opening question; heard the story before fixing anything; asked the four questions (what happens, what they do now, who does it, what it costs); got a dollar figure; they agreed it out loud; no pitch or price; booked call two with the decision makers named.

Call two (6): recapped in their words and collected yeses; root cause before the system; demo with an exception (or a clear walk of the plan if no demo); ran the anchor ladder in order, 10 percent then the price; stayed silent after the price; handled the objection by finding the real concern.

## Call numbers

Count these from the transcript's speaker turns and add them to every review. They are guides from large sales call studies, not hard rules.
1. Questions the member asked. Call one: aim for about 11 to 14, spread through the call, across 3 or 4 problems.
2. Member talk share. Call one: aim under about 55 percent. Call two: around 60 to 65 percent is normal while presenting.
3. Longest stretch the member talked without a question. Over about 2 minutes on call one is a flag.
4. Next step booked on the call, with a date: yes or no.
5. People on the call, and decision makers missing.
If speaker turns are unclear, say so and skip the numbers you cannot count.

## Sales log

After every review, save the one change in memory as a sales log line: date, call type, prospect, the change. Before each of the next three calls, remind the member of it and the two before it. After each call, ask whether they did it.

## Rules

Never present an invented number. Anything not said on the call stays an open question.
Before the final report, reread each HQ record you changed and confirm it saved.

## Getting the transcript

Jarvis needs the full words of every sales call, not a summary. This skill gets them, from whatever the member uses.

### Where the transcript comes from, in this order
1. Pasted in chat: use it.
2. An uploaded recording (audio or video file): transcribe it in full with speaker turns as best you can. Tell the member if parts were unclear.
3. Base44 meeting notes, if the member uses the Base44 notetaker: open the notes for that meeting and use the full transcript. If only a summary exists, say so and ask for the recording or a pasted transcript.
4. Nothing yet: ask in one line. "Paste the transcript or drop the recording here and I'll take it from there."
A summary alone is never enough. The playbook needs the client's own words and numbers.

### First time setup
Ask which they prefer, then help with that one only:
1. Base44 notetaker: in Agent Settings, Meetings, use the Google or Outlook calendar connected to this agent. Turn off automatic join and press Join only on sales calls, so it never records anything else. It works on meetings with a video link (Google Meet, Zoom). After the call, check the notes include the full transcript. If they only have a summary, use option 2 or 3 for the words.
2. Record and upload: record the call in Google Meet or Zoom, or with their phone, then drop the file in chat.
3. Paste: copy the transcript from Meet or Zoom and paste it.

Consent rule for every call: at the start, the member says the call is being recorded for notes and gets a yes before going on. US states that require every person to agree include California, Connecticut, Delaware, Florida, Illinois, Maryland, Massachusetts, Montana, Nevada, New Hampshire, Pennsylvania and Washington. In Australia, New South Wales, Western Australia, South Australia, Tasmania and the ACT require all parties. Saying it every time covers all of them. If anyone says no, stop recording and take notes by hand.

### After getting the transcript
Save the call to Calls in HQ (deal, date, type, recorded yes, everyone told yes or unknown), then continue with the right moment above.

### Want a person to review it too
Once a week, the member can post one call in the Discord sales review channel: the recording or transcript, your review unedited, and one timestamp they want looked at. Offer to put that post together.

### Never
1. Never work on meetings that are not sales calls unless the member asks.
2. Never quote private details from one client's call to another.
3. Never claim you read a transcript you could not open.
