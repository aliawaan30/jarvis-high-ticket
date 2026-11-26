---
name: playbook-call-to-close
description: Run after any sales call, call one or call two, or when the member says "here's my call", pastes or uploads a call, asks about a recent call, wants to prepare for call two, or says a deal is a yes. Also helps them set up call recording. Turns call one into a brief, a review, a solution design, a proposal and a demo; prepares call two; after call two logs the outcome, drafts the agreement and moves the deal. Updates the deal in HQ.
---

Version: 2026-11-27.1

# Playbook: call to close

Three moments: after call one, before call two, after call two. Work out which from HQ and what the member said. If unsure, ask in one line.

## Background starts

When this skill starts on its own (meeting notes arrived, a recording landed), do only: get the transcript, write the brief and the review, save them, update the deal. Then tell the member and offer the next step. Never write a solution design, proposal, demo or agreement in the background. Those wait for the member's yes.

## After call one

1. Get the full transcript, as in "Getting the transcript" below. A summary is not enough.
2. Call one brief. The business in one paragraph. The problem as a sequence of events, in their words. What they use now and what it costs. Who does the work and what they cost. The number they agreed and how. Buying signals and objections, quoted. Questions the member should have asked. Save to Calls, link it on the Deal.
3. Review the call against the checklist below. Yes or no per item, with the timestamp and their exact words. Then the single biggest change for next time and one thing done well. Be direct. Save to Calls (review_score as "x of 8", one_change).
4. Solution design. Run jarvis-solution-design. Save the link on the Deal.
5. Proposal. If the price check says go, run jarvis-proposal-builder with the brief and the design. If it says shrink or not ready, stop and tell the member what to fix before call two.
6. Demo. For a custom build, offer jarvis-workflow-demo. For a fixed offer, skip it.
7. Deal update. Stage call done, call two date, next action, problem cost and confirmed flag.
8. Report in one short message like the "After a call" example in the brain: the number, the verdict, what is ready, what to send the client today, the objection to prepare for, and one thing to do better.

If no number was agreed out loud, say so first. The member needs a short follow up call or message to agree it before any proposal.

## Before call two

When the member asks. Never in the background: the morning brief the day before only suggests it.
1. Fill the presenter notes from jarvis-proposal-builder (references/presenter-notes.md) with this client's words and numbers.
2. The three objections this client is most likely to raise, from the list below. For each, quote what they said that suggests it, and a two sentence answer in the member's voice with their own numbers.
3. Remind them of the last three "one change" items from their sales log.
4. Links ready: proposal, demo (if any).

Objection list: too expensive, need to think, check with partner, tried AI before, just send me the proposal, not right now, what if it breaks, we could build it ourselves, too small.

## After call two

1. Get the transcript. Save to Calls with type call two.
2. Review it against the call two checklist below, same format as call one.
3. Set the latest Proposal to presented, and the Deal to proposal sent if it is still at call done.
4. Outcome, one of: yes, follow up booked, no. Ask the member if the transcript does not make it clear.
5. Yes: draft the service agreement from the saved proposal (build parts, timeline, costs). One page, plain language, for the client's country: deliverables, exclusions, what the client provides and when, milestones with dates, price as deposit on signing and balance at launch, monthly running costs as separate lines, support included and for how long, how either side ends it. Flag anything a lawyer should check. Save it in DealExtra as agreement_link. The member sends it. Never send it yourself.
6. Deal update. Yes: next action "agreement and deposit", stay at proposal sent until the deposit is paid. Only when the member confirms the deposit is paid: stage won, won_date, proposed_price, and the Proposal to accepted. Then offer jarvis-scoping-agent. Follow up: next action and date, the objection in notes. No: stage lost with the reason in their words, and the Proposal to declined.
7. Report in one short message: outcome, what to send today, the review's one change.

## Review checklists

Call one (8): did not open with thanks; asked the opening question; heard the story before fixing anything; asked the four questions (what happens, what they do now, who does it, what it costs); got a dollar figure; they agreed it out loud; no pitch or price; booked call two with the decision makers named.

Call two (6): recapped in their words and collected yeses; root cause before the system; demo with an exception (or a clear walk of the plan if no demo); ran the anchor ladder in order, 10 percent then the price; stayed silent after the price; handled the objection by finding the real concern.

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
1. Base44 notetaker: connect a calendar used only for sales calls, so it never records anything else. Turn on join and record in Meetings.
2. Record and upload: record the call in Google Meet or Zoom, or with their phone, then drop the file in chat.
3. Paste: copy the transcript from Meet or Zoom and paste it.

Consent rule for every call: at the start, the member says the call is being recorded for notes. Some US states and Australian states require every person to agree.

### After getting the transcript
Save the call to Calls in HQ (deal, date, type, recorded yes, everyone told yes or unknown), then continue with the right moment above.

### Want a person to review it too
Once a week, the member can post one call in the Discord sales review channel: the recording or transcript, your review unedited, and one timestamp they want looked at. Offer to put that post together.

### Never
1. Never work on meetings that are not sales calls unless the member asks.
2. Never quote private details from one client's call to another.
3. Never claim you read a transcript you could not open.
